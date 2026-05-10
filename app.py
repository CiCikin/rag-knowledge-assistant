import os
import time

import streamlit as st
from langchain_community.embeddings import DashScopeEmbeddings

import config_data as config
from knowledge_base import KnowledgeBaseService
from rag import RagService
from vector_stores import VectorStoreService


st.set_page_config(
    page_title="RAG知识库问答系统",
    page_icon="RAG",
    layout="wide",
)


def check_password():
    """可选访问密码：部署到公网时设置 RAG_APP_PASSWORD 环境变量即可开启。"""
    password = os.getenv("RAG_APP_PASSWORD")
    if not password:
        return True

    if st.session_state.get("authenticated"):
        return True

    st.title("RAG知识库问答系统")
    input_password = st.text_input("访问密码", type="password")
    if st.button("进入系统"):
        if input_password == password:
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("密码错误")

    return False


def get_kb_service():
    if "kb_service" not in st.session_state:
        st.session_state["kb_service"] = KnowledgeBaseService()
    return st.session_state["kb_service"]


def get_rag_service(top_k: int):
    if (
        "rag_service" not in st.session_state
        or st.session_state.get("rag_top_k") != top_k
    ):
        st.session_state["rag_service"] = RagService(top_k=top_k)
        st.session_state["rag_top_k"] = top_k
    return st.session_state["rag_service"]


def get_vector_service():
    if "vector_service" not in st.session_state:
        st.session_state["vector_service"] = VectorStoreService(
            embedding=DashScopeEmbeddings(model=config.embedding_model_name)
        )
    return st.session_state["vector_service"]


def render_source_docs(docs):
    if not docs:
        st.info("本次没有检索到参考资料。")
        return

    for index, doc in enumerate(docs, start=1):
        metadata = doc.metadata or {}
        title = metadata.get("title") or metadata.get("source") or f"资料片段 {index}"
        source = metadata.get("url") or metadata.get("source") or "unknown"
        with st.expander(f"参考资料 {index}: {title}"):
            st.caption(source)
            st.write(doc.page_content[:800])
            st.json(metadata)


if not check_password():
    st.stop()


st.title("RAG知识库问答系统")
st.caption("支持 TXT 和网页 URL 入库，基于 Chroma 向量检索和通义千问生成回答。")

with st.sidebar:
    st.subheader("检索设置")
    top_k = st.slider("召回片段数 top_k", 1, 5, int(config.similarity_threshold))
    show_sources = st.checkbox("回答后展示检索来源", value=True)
    st.divider()
    st.caption("公开部署时建议设置 RAG_APP_PASSWORD，避免无节制消耗模型 Token。")


tab_chat, tab_ingest, tab_manage, tab_about = st.tabs(
    ["智能问答", "知识入库", "知识库管理", "项目说明"]
)


with tab_chat:
    if "messages" not in st.session_state:
        st.session_state["messages"] = [
            {
                "role": "assistant",
                "content": "你好，我会优先根据已入库的资料回答问题。",
            }
        ]

    for message in st.session_state["messages"]:
        st.chat_message(message["role"]).write(message["content"])

    prompt = st.chat_input("请输入你的问题")
    if prompt:
        st.chat_message("user").write(prompt)
        st.session_state["messages"].append({"role": "user", "content": prompt})

        ai_res_list = []
        rag_service = get_rag_service(top_k)
        with st.spinner("正在检索知识库并生成回答..."):
            try:
                res_stream = rag_service.chain.stream(
                    {"input": prompt},
                    config.session_config,
                )

                def capture(generator, cache_list):
                    for chunk in generator:
                        cache_list.append(chunk)
                        yield chunk

                st.chat_message("assistant").write_stream(
                    capture(res_stream, ai_res_list)
                )
                answer = "".join(ai_res_list)
                st.session_state["messages"].append(
                    {"role": "assistant", "content": answer}
                )
            except Exception as e:
                st.error(f"问答失败：{e}")

        if show_sources:
            try:
                docs = rag_service.retrieve_documents(prompt, k=top_k)
                render_source_docs(docs)
            except Exception as e:
                st.warning(f"参考来源展示失败：{e}")


with tab_ingest:
    st.subheader("知识入库")
    ingest_file_tab, ingest_web_tab = st.tabs(["TXT文件", "网页URL"])

    with ingest_file_tab:
        uploader_file = st.file_uploader(
            "上传TXT文件",
            type=["txt"],
            accept_multiple_files=False,
        )

        if uploader_file is not None:
            file_name = uploader_file.name
            file_type = uploader_file.type
            file_size = uploader_file.size / 1024

            st.write(f"文件名：{file_name}")
            st.write(f"格式：{file_type} | 大小：{file_size:.2f} KB")

            if st.button("载入TXT知识库"):
                text = uploader_file.getvalue().decode("utf-8")
                with st.spinner("正在向量化并写入知识库..."):
                    time.sleep(0.5)
                    result = get_kb_service().upload_by_str(text, file_name)
                    st.write(result)

    with ingest_web_tab:
        with st.form("url_ingest_form"):
            url = st.text_input(
                "网页URL",
                placeholder="https://python.langchain.com/docs/tutorials/rag/",
            )
            submitted = st.form_submit_button("抓取网页并载入知识库")

        if submitted:
            if not url.strip():
                st.warning("请先输入完整的 http 或 https 网页地址。")
            else:
                with st.spinner("正在抓取网页、清洗文本并写入向量库..."):
                    result = get_kb_service().upload_by_url(url)
                    st.write(result)

        st.info("普通网页和文档页更容易抓取；需要登录、反爬严格或纯动态渲染的页面可能抓不到正文。")


with tab_manage:
    st.subheader("知识库管理")
    vector_service = get_vector_service()

    try:
        summary = vector_service.get_source_summary()
        if summary:
            st.write("已入库资料来源")
            st.dataframe(summary, use_container_width=True)
        else:
            st.info("当前知识库还没有资料。")

        st.divider()
        preview_limit = st.slider("预览片段数量", 5, 50, 10)
        data = vector_service.list_documents(limit=preview_limit)
        documents = data.get("documents") or []
        metadatas = data.get("metadatas") or []

        for index, document in enumerate(documents, start=1):
            metadata = metadatas[index - 1] if index - 1 < len(metadatas) else {}
            with st.expander(f"知识片段 {index}: {metadata.get('source', 'unknown')}"):
                st.write(document[:1000])
                st.json(metadata or {})
    except Exception as e:
        st.error(f"读取知识库失败：{e}")


with tab_about:
    st.subheader("项目说明")
    st.write(
        "这是一个面向企业知识库和智能客服场景的 RAG 应用 Demo。"
        "系统先将 TXT 或网页资料入库，再根据用户问题检索相关片段，最后调用大模型生成回答。"
    )

    st.code(
        """
TXT / 网页 URL
  -> 文本读取与清洗
  -> MD5 去重
  -> 递归文本切分
  -> DashScope Embedding 向量化
  -> ChromaDB 本地持久化
  -> 用户问题向量检索
  -> Prompt 拼接
  -> 通义千问生成回答
        """.strip(),
        language="text",
    )

    st.write("适合在简历中突出：")
    st.markdown(
        """
- 完整实现 RAG 知识库问答链路，包括资料采集、文本切分、向量化、向量检索和大模型生成。
- 支持网页 URL 资料入库，并保留 source、url、title 等元数据用于来源追踪。
- 使用 Streamlit 构建可交互页面，支持问答、入库、知识库预览和检索参数配置。
- 增加可选访问密码，便于公网部署时控制访问和 Token 消耗。
        """.strip()
    )

# 基于网页资料的 RAG 知识库问答系统

这是一个基于 LangChain、ChromaDB、DashScope 和 Streamlit 实现的 RAG 知识库问答项目。系统支持将 TXT 文件和网页 URL 作为知识来源，经过文本清洗、MD5 去重、递归切分、Embedding 向量化后写入 ChromaDB；用户提问时，系统会先检索相关知识片段，再调用通义千问生成回答。

## 功能特点

- 支持 TXT 文件上传入库。
- 支持网页 URL 抓取入库，保留 `source_type`、`url`、`title` 等元数据。
- 使用 MD5 对原始文本去重，避免重复写入知识库。
- 使用 `RecursiveCharacterTextSplitter` 对长文本进行切分。
- 使用 DashScope Embedding 将文本转换成向量。
- 使用 ChromaDB 本地持久化保存知识库。
- 使用 LangChain 构建检索增强生成链路。
- 使用 Streamlit 提供可视化页面，包含问答、入库、知识库管理和项目说明。
- 支持 `top_k` 检索参数调节。
- 支持可选访问密码，便于公网部署时控制 Token 消耗。

## 系统流程

```text
TXT / 网页 URL
  -> 文本读取与清洗
  -> MD5 去重
  -> 文本切分
  -> Embedding 向量化
  -> ChromaDB 持久化
  -> 用户提问
  -> 向量检索相关片段
  -> Prompt 拼接
  -> 大模型生成回答
```

## 启动方式

先进入项目目录：

```powershell
cd rag-knowledge-assistant
```

设置 DashScope API Key：

```powershell
$env:DASHSCOPE_API_KEY="你的API Key"
```

启动统一入口：

```powershell
streamlit run app.py
```

如果要限制别人访问，可以设置访问密码：

```powershell
$env:RAG_APP_PASSWORD="你的访问密码"
streamlit run app.py
```

## 模块说明

- `app.py`：统一的 Streamlit 页面入口，包含问答、入库、知识库管理和项目说明。
- `knowledge_base.py`：知识库入库服务，负责文本去重、切分、网页抓取和向量写入。
- `vector_stores.py`：ChromaDB 向量库封装，提供检索器、相似度检索和来源统计。
- `rag.py`：RAG 问答链路，负责检索参考资料、拼接 Prompt 并调用聊天模型。
- `file_history_store.py`：基于本地文件保存对话历史。
- `config_data.py`：模型名称、向量库目录、切分参数和检索参数配置。

## 注意事项

- 本项目不是实时网页搜索系统，而是“网页资料入库后的知识库问答系统”。
- 普通文档页、博客页、帮助中心页面更适合入库；需要登录、反爬严格或纯动态渲染的网页可能无法抓取正文。
- 公开部署时不要把 API Key 写进代码，应使用环境变量。
- 如果把服务开放给其他人使用，建议设置访问密码、限制输入长度和调用次数，避免 Token 被大量消耗。

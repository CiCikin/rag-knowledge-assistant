# 基于网页资料的 RAG 知识库问答系统

这是一个面向 AI 应用开发实习展示的 RAG 项目。系统支持将 TXT 文件和网页 URL 作为知识来源，经过文本清洗、MD5 去重、递归切分、Embedding 向量化后写入 ChromaDB；用户提问时，系统会先检索相关知识片段，再调用通义千问生成回答。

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
cd "E:\CODE\AI大模型RAG与智能体开发\DAY05 RAG项目"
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

## 简历写法参考

项目名称：基于 LangChain + ChromaDB + 通义千问的网页知识库 RAG 问答系统

项目描述：

- 实现支持 TXT 与网页 URL 的知识库构建流程，完成网页内容抓取、文本清洗、MD5 去重、递归文本切分、Embedding 向量化和 ChromaDB 本地持久化。
- 基于 LangChain 构建 RAG 问答链路，将用户问题转为向量后检索相关知识片段，并结合 Prompt 模板调用通义千问生成回答。
- 设计 Streamlit 可视化页面，支持智能问答、网页资料入库、知识库预览、检索参数配置和参考来源展示。
- 增加访问密码和异常提示，降低公开部署时的 Token 滥用风险，提升项目工程可用性。

## 注意事项

- 本项目不是实时网页搜索系统，而是“网页资料入库后的知识库问答系统”。
- 普通文档页、博客页、帮助中心页面更适合入库；需要登录、反爬严格或纯动态渲染的网页可能无法抓取正文。
- 公开部署时不要把 API Key 写进代码，应使用环境变量。
- 如果把服务开放给其他人使用，建议设置访问密码、限制输入长度和调用次数，避免 Token 被大量消耗。

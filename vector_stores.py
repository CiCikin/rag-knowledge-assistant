from langchain_chroma import Chroma
import config_data as config


class VectorStoreService(object):
    def __init__(self, embedding):
        """
        :param embedding: 嵌入模型的传入
        """
        self.embedding = embedding

        self.vector_store = Chroma(
            collection_name=config.collection_name,
            embedding_function=self.embedding,
            persist_directory=config.persist_directory,
        )

    def get_retriever(self, k: int | None = None):
        """返回向量检索器，方便加入chain"""
        search_k = k or config.similarity_threshold
        return self.vector_store.as_retriever(search_kwargs={"k": search_k})

    def similarity_search(self, query: str, k: int | None = None):
        """直接执行相似度检索，便于在页面上展示参考来源"""
        search_k = k or config.similarity_threshold
        return self.vector_store.similarity_search(query, k=search_k)

    def list_documents(self, limit: int = 50):
        """返回向量库中的部分文档片段和元数据"""
        return self.vector_store.get(
            include=["documents", "metadatas"],
            limit=limit,
        )

    def get_source_summary(self, limit: int = 200):
        """按source聚合统计已入库的资料来源"""
        data = self.list_documents(limit=limit)
        metadatas = data.get("metadatas") or []
        summary = {}

        for metadata in metadatas:
            metadata = metadata or {}
            source = metadata.get("url") or metadata.get("source") or "unknown"
            if source not in summary:
                summary[source] = {
                    "source": source,
                    "title": metadata.get("title", ""),
                    "source_type": metadata.get("source_type", "txt"),
                    "chunk_count": 0,
                    "create_time": metadata.get("create_time", ""),
                }
            summary[source]["chunk_count"] += 1

        return list(summary.values())


if __name__ == '__main__':
    from langchain_community.embeddings import DashScopeEmbeddings
    retriever = VectorStoreService(DashScopeEmbeddings(model="text-embedding-v4")).get_retriever()

    res = retriever.invoke("我的体重180斤，尺码推荐")
    print(res)


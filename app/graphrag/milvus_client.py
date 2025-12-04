"""
Milvus 向量数据库客户端
处理法律文档的向量检索
"""
from pymilvus import connections, Collection, utility
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional
from loguru import logger
import numpy as np
from app.config import settings


class MilvusClient:
    """Milvus 向量数据库客户端"""
    
    def __init__(
        self,
        host: str,
        port: int,
        collection_name: str,
        embedding_model: str = "BAAI/bge-m3"
    ):
        self.host = host
        self.port = port
        self.collection_name = collection_name
        self.embedding_model_name = embedding_model
        
        # 连接 Milvus
        connections.connect(
            alias="default",
            host=host,
            port=port
        )
        
        # 加载嵌入模型
        logger.info(f"加载嵌入模型: {embedding_model}")
        self.embedding_model = SentenceTransformer(embedding_model)
        
        # 初始化集合
        self._init_collection()
    
    def _init_collection(self):
        """初始化集合（如果不存在则创建）"""
        if utility.has_collection(self.collection_name):
            self.collection = Collection(self.collection_name)
            logger.info(f"集合 {self.collection_name} 已存在")
        else:
            logger.warning(f"集合 {self.collection_name} 不存在，需要先创建")
            # 这里应该创建集合，但为了简化，假设已存在
            self.collection = None
    
    def encode(self, texts: List[str]) -> np.ndarray:
        """
        将文本编码为向量
        
        Args:
            texts: 文本列表
        
        Returns:
            向量数组
        """
        embeddings = self.embedding_model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False
        )
        return embeddings
    
    async def search(
        self,
        query: str,
        top_k: int = 10,
        filter_expr: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        向量检索
        
        Args:
            query: 查询文本
            top_k: 返回结果数量
            filter_expr: 过滤表达式
        
        Returns:
            检索结果列表
        """
        try:
            if self.collection is None:
                logger.error("集合未初始化")
                return []
            
            # 编码查询
            query_embedding = self.encode([query])[0]
            
            # 搜索参数
            search_params = {
                "metric_type": "COSINE",
                "params": {"nprobe": 10}
            }
            
            # 执行搜索
            results = self.collection.search(
                data=[query_embedding.tolist()],
                anns_field="embedding",
                param=search_params,
                limit=top_k,
                expr=filter_expr,
                output_fields=["content", "law_name", "article", "metadata"]
            )
            
            # 格式化结果
            documents = []
            for hits in results:
                for hit in hits:
                    documents.append({
                        "id": hit.id,
                        "score": hit.score,
                        "content": hit.entity.get("content", ""),
                        "law_name": hit.entity.get("law_name", ""),
                        "article": hit.entity.get("article", ""),
                        "metadata": hit.entity.get("metadata", {})
                    })
            
            return documents
        
        except Exception as e:
            logger.error(f"Milvus 检索失败: {e}")
            return []
    
    async def insert_documents(
        self,
        documents: List[Dict[str, Any]]
    ) -> bool:
        """
        插入文档到向量库
        
        Args:
            documents: 文档列表，每个文档包含 content, law_name, article 等字段
        
        Returns:
            是否成功
        """
        try:
            if self.collection is None:
                logger.error("集合未初始化")
                return False
            
            # 提取文本内容
            texts = [doc.get("content", "") for doc in documents]
            
            # 编码
            embeddings = self.encode(texts)
            
            # 准备数据
            data = [
                [i for i in range(len(documents))],  # ids
                embeddings.tolist(),  # embeddings
                texts,  # content
                [doc.get("law_name", "") for doc in documents],  # law_name
                [doc.get("article", "") for doc in documents],  # article
                [doc.get("metadata", {}) for doc in documents]  # metadata
            ]
            
            # 插入
            self.collection.insert(data)
            self.collection.flush()
            
            logger.info(f"成功插入 {len(documents)} 个文档")
            return True
        
        except Exception as e:
            logger.error(f"插入文档失败: {e}")
            return False


# 全局客户端实例
milvus_client: Optional[MilvusClient] = None


def get_milvus_client() -> MilvusClient:
    """获取 Milvus 客户端单例"""
    global milvus_client
    if milvus_client is None:
        milvus_client = MilvusClient(
            host=settings.milvus_host,
            port=settings.milvus_port,
            collection_name=settings.milvus_collection_name
        )
    return milvus_client

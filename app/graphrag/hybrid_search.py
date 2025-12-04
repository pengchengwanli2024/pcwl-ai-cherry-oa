"""
混合检索引擎
结合 Neo4j 图遍历和 Milvus 向量检索，并进行重排序
"""
from typing import List, Dict, Any
from loguru import logger
from app.graphrag.neo4j_client import get_neo4j_client
from app.graphrag.milvus_client import get_milvus_client


class HybridSearchEngine:
    """混合检索引擎"""
    
    def __init__(self):
        self.neo4j_client = get_neo4j_client()
        self.milvus_client = get_milvus_client()
    
    async def search(
        self,
        query: str,
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        执行混合检索
        
        Args:
            query: 查询文本
            top_k: 返回结果数量
        
        Returns:
            混合检索结果，已重排序
        """
        try:
            # 1. 从文本中提取实体
            entities = await self.neo4j_client.extract_entities(query)
            
            # 2. Neo4j 图遍历
            graph_results = []
            for entity in entities[:3]:  # 只处理前3个实体
                related_laws = await self.neo4j_client.find_related_laws(
                    entity_name=entity.get("name", ""),
                    max_depth=2
                )
                for law in related_laws:
                    graph_results.append({
                        "type": "entity",
                        "source": "neo4j",
                        "entity": entity,
                        "law": law,
                        "relevance_score": 1.0 / (law.get("depth", 1) + 1)  # 深度越浅，相关性越高
                    })
            
            # 3. Milvus 向量检索
            vector_results = await self.milvus_client.search(
                query=query,
                top_k=top_k * 2  # 多检索一些，用于重排序
            )
            
            # 4. 混合重排序
            combined_results = self._hybrid_rerank(
                graph_results=graph_results,
                vector_results=vector_results,
                query=query,
                top_k=top_k
            )
            
            logger.info(f"混合检索完成: {len(combined_results)} 个结果")
            return combined_results
        
        except Exception as e:
            logger.error(f"混合检索失败: {e}")
            return []
    
    def _hybrid_rerank(
        self,
        graph_results: List[Dict[str, Any]],
        vector_results: List[Dict[str, Any]],
        query: str,
        top_k: int
    ) -> List[Dict[str, Any]]:
        """
        混合重排序
        
        结合图检索的结构化信息和向量检索的语义相似度
        """
        all_results = []
        
        # 添加图检索结果
        for result in graph_results:
            all_results.append({
                **result,
                "final_score": result.get("relevance_score", 0.0) * 1.2  # 图结果加权
            })
        
        # 添加向量检索结果
        for result in vector_results:
            all_results.append({
                "type": "document",
                "source": "milvus",
                "content": result.get("content", ""),
                "law_name": result.get("law_name", ""),
                "article": result.get("article", ""),
                "metadata": result.get("metadata", {}),
                "final_score": result.get("score", 0.0)
            })
        
        # 按最终得分排序
        all_results.sort(key=lambda x: x.get("final_score", 0.0), reverse=True)
        
        # 去重（基于内容相似度）
        deduplicated = self._deduplicate(all_results)
        
        return deduplicated[:top_k]
    
    def _deduplicate(
        self,
        results: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        去重（简单基于内容哈希）
        """
        seen = set()
        deduplicated = []
        
        for result in results:
            content = result.get("content", "") or result.get("law", {}).get("content", "")
            content_hash = hash(content[:100])  # 只取前100字符
            
            if content_hash not in seen:
                seen.add(content_hash)
                deduplicated.append(result)
        
        return deduplicated

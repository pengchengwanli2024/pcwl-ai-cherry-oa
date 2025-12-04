"""
GraphRAG 检索节点
结合 Neo4j 图遍历和 Milvus 向量检索
"""
from typing import Dict, Any, List
from loguru import logger
from app.orchestration.state import LegalConsultationState
from app.graphrag.hybrid_search import HybridSearchEngine


async def graphrag_search_node(state: LegalConsultationState) -> LegalConsultationState:
    """
    GraphRAG 检索节点
    
    1. 实体提取
    2. Neo4j 图遍历
    3. Milvus 向量检索
    4. 混合重排序
    """
    try:
        user_message = state.get("user_message", "")
        
        # 初始化检索引擎
        search_engine = HybridSearchEngine()
        
        # 执行混合检索
        results = await search_engine.search(
            query=user_message,
            top_k=10
        )
        
        # 分离文档和图实体
        retrieved_documents = []
        graph_entities = []
        
        for result in results:
            if result.get("type") == "document":
                retrieved_documents.append(result)
            elif result.get("type") == "entity":
                graph_entities.append(result)
        
        logger.info(f"检索到 {len(retrieved_documents)} 个文档，{len(graph_entities)} 个图实体")
        
        return {
            **state,
            "retrieved_documents": retrieved_documents,
            "graph_entities": graph_entities,
            "context": {
                **state.get("context", {}),
                "search_results": results
            }
        }
    
    except Exception as e:
        logger.error(f"GraphRAG 检索失败: {e}")
        return {
            **state,
            "retrieved_documents": [],
            "graph_entities": [],
            "error": str(e)
        }

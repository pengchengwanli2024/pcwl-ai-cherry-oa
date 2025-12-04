"""
Neo4j 图数据库客户端
处理法律条文的图关系查询
"""
from neo4j import AsyncGraphDatabase
from typing import List, Dict, Any, Optional
from loguru import logger
from app.config import settings


class Neo4jClient:
    """Neo4j 客户端"""
    
    def __init__(self, uri: str, user: str, password: str):
        self.driver = AsyncGraphDatabase.driver(uri, auth=(user, password))
    
    async def close(self):
        """关闭连接"""
        await self.driver.close()
    
    async def find_related_laws(
        self,
        entity_name: str,
        relationship_type: str = "CITES",
        max_depth: int = 2
    ) -> List[Dict[str, Any]]:
        """
        查找相关法律条文
        
        Args:
            entity_name: 实体名称（如"合同诈骗罪"）
            relationship_type: 关系类型（CITES, APPLIES, REVISES等）
            max_depth: 最大遍历深度
        
        Returns:
            相关法律条文列表
        """
        try:
            async with self.driver.session() as session:
                query = f"""
                MATCH path = (start:Law)-[:{relationship_type}*1..{max_depth}]->(related:Law)
                WHERE start.name CONTAINS $entity_name
                   OR start.article CONTAINS $entity_name
                RETURN DISTINCT related.name as name,
                       related.article as article,
                       related.content as content,
                       length(path) as depth
                ORDER BY depth
                LIMIT 20
                """
                
                result = await session.run(query, entity_name=entity_name)
                records = await result.values()
                
                laws = []
                for record in records:
                    laws.append({
                        "name": record[0],
                        "article": record[1],
                        "content": record[2],
                        "depth": record[3]
                    })
                
                return laws
        except Exception as e:
            logger.error(f"Neo4j 查询失败: {e}")
            return []
    
    async def find_case_applicable_laws(
        self,
        case_type: str
    ) -> List[Dict[str, Any]]:
        """
        查找适用于某类案件的法律条文
        
        Args:
            case_type: 案件类型（如"合同纠纷"、"劳动争议"）
        
        Returns:
            适用的法律条文列表
        """
        try:
            async with self.driver.session() as session:
                query = """
                MATCH (case:CaseType {name: $case_type})-[:APPLIES]->(law:Law)
                RETURN law.name as name,
                       law.article as article,
                       law.content as content
                LIMIT 20
                """
                
                result = await session.run(query, case_type=case_type)
                records = await result.values()
                
                laws = []
                for record in records:
                    laws.append({
                        "name": record[0],
                        "article": record[1],
                        "content": record[2]
                    })
                
                return laws
        except Exception as e:
            logger.error(f"查找适用法律失败: {e}")
            return []
    
    async def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """
        从文本中提取法律实体
        
        Args:
            text: 输入文本
        
        Returns:
            提取的实体列表
        """
        try:
            async with self.driver.session() as session:
                # 使用 Neo4j 的全文搜索或模式匹配
                query = """
                MATCH (e:Entity)
                WHERE e.name CONTAINS $text
                   OR $text CONTAINS e.name
                RETURN e.name as name,
                       e.type as type,
                       e.description as description
                LIMIT 10
                """
                
                result = await session.run(query, text=text)
                records = await result.values()
                
                entities = []
                for record in records:
                    entities.append({
                        "name": record[0],
                        "type": record[1],
                        "description": record[2]
                    })
                
                return entities
        except Exception as e:
            logger.error(f"实体提取失败: {e}")
            return []


# 全局客户端实例
neo4j_client: Optional[Neo4jClient] = None


def get_neo4j_client() -> Neo4jClient:
    """获取 Neo4j 客户端单例"""
    global neo4j_client
    if neo4j_client is None:
        neo4j_client = Neo4jClient(
            uri=settings.neo4j_uri,
            user=settings.neo4j_user,
            password=settings.neo4j_password
        )
    return neo4j_client

"""
短期记忆（Redis）
存储当前会话的上下文信息
"""
try:
    import redis.asyncio as redis
except ImportError:
    import aioredis as redis
from typing import Dict, Any, Optional, List
from loguru import logger
import json
from app.config import settings


class ShortTermMemory:
    """短期记忆（Redis）"""
    
    def __init__(self):
        self.redis_client = redis.from_url(
            f"redis://{settings.redis_host}:{settings.redis_port}/{settings.redis_db}",
            password=settings.redis_password,
            decode_responses=True
        )
    
    async def get_conversation_history(
        self,
        thread_id: str,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        获取会话历史
        
        Args:
            thread_id: 会话线程 ID
            limit: 返回消息数量限制
        
        Returns:
            消息列表
        """
        try:
            key = f"conversation:{thread_id}"
            messages = await self.redis_client.lrange(key, -limit, -1)
            
            history = []
            for msg_json in messages:
                try:
                    history.append(json.loads(msg_json))
                except:
                    pass
            
            return history
        except Exception as e:
            logger.error(f"获取会话历史失败: {e}")
            return []
    
    async def add_message(
        self,
        thread_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        添加消息到会话历史
        
        Args:
            thread_id: 会话线程 ID
            role: 角色（user/assistant）
            content: 消息内容
            metadata: 额外元数据
        """
        try:
            key = f"conversation:{thread_id}"
            message = {
                "role": role,
                "content": content,
                "timestamp": self._get_timestamp(),
                "metadata": metadata or {}
            }
            
            await self.redis_client.rpush(key, json.dumps(message))
            await self.redis_client.expire(key, 86400 * 7)  # 7天过期
            
        except Exception as e:
            logger.error(f"添加消息失败: {e}")
    
    async def get_context(
        self,
        thread_id: str
    ) -> Dict[str, Any]:
        """
        获取会话上下文
        
        Args:
            thread_id: 会话线程 ID
        
        Returns:
            上下文信息
        """
        try:
            key = f"context:{thread_id}"
            context_json = await self.redis_client.get(key)
            
            if context_json:
                return json.loads(context_json)
            return {}
        except Exception as e:
            logger.error(f"获取上下文失败: {e}")
            return {}
    
    async def update_context(
        self,
        thread_id: str,
        context: Dict[str, Any]
    ):
        """
        更新会话上下文
        
        Args:
            thread_id: 会话线程 ID
            context: 上下文信息
        """
        try:
            key = f"context:{thread_id}"
            await self.redis_client.setex(
                key,
                86400 * 7,  # 7天过期
                json.dumps(context)
            )
        except Exception as e:
            logger.error(f"更新上下文失败: {e}")
    
    async def clear_conversation(self, thread_id: str):
        """清空会话历史"""
        try:
            key = f"conversation:{thread_id}"
            await self.redis_client.delete(key)
        except Exception as e:
            logger.error(f"清空会话失败: {e}")
    
    def _get_timestamp(self) -> float:
        """获取当前时间戳"""
        import time
        return time.time()

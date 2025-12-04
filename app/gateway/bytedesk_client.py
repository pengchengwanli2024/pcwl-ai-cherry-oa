"""
Bytedesk API 客户端
处理与 Bytedesk 业务中台的交互
"""
import httpx
from typing import Optional, Dict, Any
from loguru import logger
from app.config import settings


class BytedeskClient:
    """Bytedesk API 客户端"""
    
    def __init__(self, api_url: str, api_key: str):
        self.api_url = api_url.rstrip("/")
        self.api_key = api_key
        self.client = httpx.AsyncClient(
            base_url=self.api_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            },
            timeout=30.0
        )
    
    async def send_message(
        self,
        thread_id: str,
        content: str,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        发送消息到 Bytedesk
        
        Args:
            thread_id: 会话线程 ID
            content: 消息内容
            stream: 是否流式发送
        
        Returns:
            API 响应
        """
        try:
            url = f"/api/v1/messages/send"
            payload = {
                "thread_id": thread_id,
                "content": content,
                "stream": stream
            }
            
            response = await self.client.post(url, json=payload)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            logger.error(f"发送消息失败: {e}")
            raise
    
    async def create_ticket(
        self,
        user_id: str,
        title: str,
        description: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        创建工单
        
        Args:
            user_id: 用户 ID
            title: 工单标题
            description: 工单描述
            metadata: 额外元数据（如当事人、案由、涉案金额等）
        
        Returns:
            创建的工单信息
        """
        try:
            url = f"/api/v1/tickets/create"
            payload = {
                "user_id": user_id,
                "title": title,
                "description": description,
                "metadata": metadata or {}
            }
            
            response = await self.client.post(url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"工单创建成功: {result.get('ticket_id')}")
            return result
        except Exception as e:
            logger.error(f"创建工单失败: {e}")
            raise
    
    async def transfer_to_agent(
        self,
        thread_id: str,
        reason: str = "AI 无法处理"
    ) -> Dict[str, Any]:
        """
        转人工客服
        
        Args:
            thread_id: 会话线程 ID
            reason: 转人工原因
        
        Returns:
            API 响应
        """
        try:
            url = f"/api/v1/thread/{thread_id}/transfer_to_agent"
            payload = {
                "reason": reason
            }
            
            response = await self.client.post(url, json=payload)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            logger.error(f"转人工失败: {e}")
            raise
    
    async def get_thread_history(
        self,
        thread_id: str,
        limit: int = 50
    ) -> Dict[str, Any]:
        """
        获取会话历史
        
        Args:
            thread_id: 会话线程 ID
            limit: 返回消息数量限制
        
        Returns:
            会话历史
        """
        try:
            url = f"/api/v1/thread/{thread_id}/history"
            params = {"limit": limit}
            
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            
            return response.json()
        except Exception as e:
            logger.error(f"获取会话历史失败: {e}")
            raise
    
    async def close(self):
        """关闭客户端"""
        await self.client.aclose()

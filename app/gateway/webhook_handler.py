"""
Webhook 处理器
验证和处理来自 Bytedesk 的 Webhook 请求
"""
import hmac
import hashlib
from typing import Dict, Any
from loguru import logger


class WebhookHandler:
    """Webhook 处理器"""
    
    def __init__(self, secret: str):
        self.secret = secret
    
    def verify_signature(
        self,
        headers: Dict[str, str],
        body: Dict[str, Any]
    ) -> bool:
        """
        验证 Webhook 签名
        
        Args:
            headers: HTTP 请求头
            body: 请求体
        
        Returns:
            签名是否有效
        """
        if not self.secret:
            logger.warning("Webhook secret 未配置，跳过签名验证")
            return True
        
        signature = headers.get("X-Bytedesk-Signature", "")
        if not signature:
            logger.warning("缺少签名头")
            return False
        
        # 计算期望的签名
        import json
        payload = json.dumps(body, sort_keys=True).encode("utf-8")
        expected_signature = hmac.new(
            self.secret.encode("utf-8"),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        # 使用时间安全的比较
        return hmac.compare_digest(signature, expected_signature)
    
    def parse_webhook(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """
        解析 Webhook 数据
        
        Args:
            body: 原始请求体
        
        Returns:
            解析后的数据
        """
        return {
            "thread_id": body.get("thread_id"),
            "user_id": body.get("user_id"),
            "content": body.get("content"),
            "client": body.get("client", "Unknown"),
            "timestamp": body.get("timestamp"),
            "metadata": body.get("metadata", {})
        }

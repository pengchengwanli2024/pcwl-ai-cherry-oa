"""
内容风控
检查生成内容是否符合合规要求
"""
from typing import Dict, Any
from loguru import logger
from app.config import settings


class ContentSafetyChecker:
    """内容风控检查器"""
    
    def __init__(self):
        self.enabled = settings.content_safety_enabled
        # 定义敏感词列表（实际应该从配置文件或数据库加载）
        self.sensitive_keywords = [
            "教唆", "违法", "犯罪方法", "暴力", "色情"
        ]
    
    async def check(self, content: str) -> Dict[str, Any]:
        """
        检查内容安全性
        
        Args:
            content: 待检查内容
        
        Returns:
            检查结果 {"safe": bool, "reason": str}
        """
        if not self.enabled:
            return {"safe": True}
        
        try:
            # 1. 敏感词检查
            for keyword in self.sensitive_keywords:
                if keyword in content:
                    return {
                        "safe": False,
                        "reason": f"包含敏感词: {keyword}"
                    }
            
            # 2. 可以添加更多检查逻辑
            # - 使用 LLM 进行内容审核
            # - 调用第三方内容安全 API
            
            return {"safe": True}
        
        except Exception as e:
            logger.error(f"内容风控检查失败: {e}")
            return {"safe": False, "reason": f"检查异常: {str(e)}"}

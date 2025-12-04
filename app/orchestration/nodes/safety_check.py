"""
安全检测节点
检查回答是否需要转人工或进行内容风控
"""
from typing import Dict, Any
from loguru import logger
from app.orchestration.state import LegalConsultationState
from app.config import settings
from app.utils.content_safety import ContentSafetyChecker


async def safety_check_node(state: LegalConsultationState) -> LegalConsultationState:
    """
    安全检测节点
    
    1. 检查 Critic 评分是否低于阈值
    2. 内容风控检查
    3. 决定是否转人工
    """
    try:
        selected_response = state.get("selected_response", "")
        critic_scores = state.get("critic_scores", {})
        
        # 检查最高分是否低于阈值
        max_score = max(critic_scores.values()) if critic_scores else 0.0
        
        if max_score < settings.critic_score_threshold:
            logger.warning(f"Critic 评分过低 ({max_score})，建议转人工")
            return {
                **state,
                "should_transfer": True,
                "transfer_reason": f"AI 回答质量评分过低 ({max_score:.2f})"
            }
        
        # 内容风控检查
        if settings.content_safety_enabled:
            safety_checker = ContentSafetyChecker()
            safety_result = await safety_checker.check(selected_response)
            
            if not safety_result.get("safe", True):
                logger.warning(f"内容风控检测失败: {safety_result.get('reason', '')}")
                return {
                    **state,
                    "should_transfer": True,
                    "transfer_reason": "内容风控检测未通过，需要人工审核"
                }
        
        return {
            **state,
            "should_transfer": False
        }
    
    except Exception as e:
        logger.error(f"安全检测失败: {e}")
        # 出错时保守处理，转人工
        return {
            **state,
            "should_transfer": True,
            "transfer_reason": f"安全检测异常: {str(e)}"
        }

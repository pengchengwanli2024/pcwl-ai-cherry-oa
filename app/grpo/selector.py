"""
答案选择器
根据 Critic 评分选择最优回答
"""
from typing import List, Dict, Any
from loguru import logger


class ResponseSelector:
    """答案选择器"""
    
    def select_best(
        self,
        candidates: List[Dict[str, Any]],
        scores: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        选择最优回答
        
        Args:
            candidates: 候选回答列表
            scores: 评分字典
        
        Returns:
            最优回答
        """
        if not candidates:
            return {
                "content": "抱歉，无法生成回答。",
                "score": 0.0
            }
        
        # 找到得分最高的候选
        best_candidate = None
        best_score = -1.0
        
        for i, candidate in enumerate(candidates):
            score_key = f"candidate_{i}"
            score = scores.get(score_key, 0.0)
            
            if score > best_score:
                best_score = score
                best_candidate = candidate
        
        if best_candidate is None:
            best_candidate = candidates[0]
            best_score = 0.0
        
        logger.info(f"选择最优回答，得分: {best_score:.2f}, Agent: {best_candidate.get('agent', 'unknown')}")
        
        return {
            **best_candidate,
            "score": best_score
        }

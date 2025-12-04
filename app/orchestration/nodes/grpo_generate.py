"""
GRPO 生成节点
多 Agent 生成候选回答，Critic 评分优选
"""
from typing import Dict, Any, List
from loguru import logger
from app.orchestration.state import LegalConsultationState
from app.grpo.agents import MultiAgentGenerator
from app.grpo.critic import CriticAgent
from app.grpo.selector import ResponseSelector


async def grpo_generate_node(state: LegalConsultationState) -> LegalConsultationState:
    """
    GRPO 生成节点
    
    1. 多个 Agent 生成候选回答
    2. Critic 评分
    3. 选择最优回答
    """
    try:
        user_message = state.get("user_message", "")
        retrieved_docs = state.get("retrieved_documents", [])
        graph_entities = state.get("graph_entities", [])
        
        # 初始化生成器和评分器
        generator = MultiAgentGenerator()
        critic = CriticAgent()
        selector = ResponseSelector()
        
        # 步骤1: 多 Agent 生成候选回答
        candidate_responses = await generator.generate_candidates(
            question=user_message,
            context_docs=retrieved_docs,
            graph_entities=graph_entities,
            num_candidates=3
        )
        
        logger.info(f"生成了 {len(candidate_responses)} 个候选回答")
        
        # 步骤2: Critic 评分
        critic_scores = {}
        for i, candidate in enumerate(candidate_responses):
            score = await critic.score_response(
                question=user_message,
                response=candidate.get("content", ""),
                context_docs=retrieved_docs,
                graph_entities=graph_entities
            )
            critic_scores[f"candidate_{i}"] = score
            candidate["score"] = score
        
        logger.info(f"Critic 评分完成: {critic_scores}")
        
        # 步骤3: 选择最优回答
        selected_response = selector.select_best(
            candidates=candidate_responses,
            scores=critic_scores
        )
        
        logger.info(f"选择最优回答，得分: {selected_response.get('score', 0)}")
        
        return {
            **state,
            "candidate_responses": candidate_responses,
            "selected_response": selected_response.get("content", ""),
            "critic_scores": critic_scores
        }
    
    except Exception as e:
        logger.error(f"GRPO 生成失败: {e}")
        return {
            **state,
            "selected_response": "抱歉，我在处理您的问题时遇到了技术问题，请稍后重试或转人工客服。",
            "error": str(e)
        }

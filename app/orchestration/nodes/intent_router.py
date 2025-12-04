"""
意图识别节点
识别用户意图：咨询、创建工单、文档请求等
"""
from typing import Dict, Any
from loguru import logger
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.config import settings
from app.orchestration.state import LegalConsultationState


# 意图分类 Prompt
INTENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """你是一个法律咨询系统的意图识别专家。
根据用户消息，识别用户的真实意图。

可能的意图类型：
1. consultation - 法律咨询（询问法律问题、寻求建议）
2. case_creation - 创建案件/工单（明确表示要起诉、写律师函、立案等）
3. document_request - 文档请求（要求生成合同、协议等）
4. follow_up - 追问/澄清（对之前回答的进一步询问）
5. greeting - 问候/寒暄

请只返回意图类型，不要返回其他内容。"""),
    ("human", "用户消息：{user_message}\n\n历史对话：{history}")
])


async def intent_router_node(state: LegalConsultationState) -> LegalConsultationState:
    """
    意图识别节点
    
    分析用户消息，识别意图类型
    """
    try:
        user_message = state.get("user_message", "")
        messages = state.get("messages", [])
        
        # 构建历史对话上下文
        history = "\n".join([
            f"{msg.get('role', 'user')}: {msg.get('content', '')}"
            for msg in messages[-5:]  # 只取最近5条
        ])
        
        # 简单的关键词匹配（快速路径）
        intent = _quick_intent_detection(user_message)
        
        if not intent:
            # 使用 LLM 进行深度分析
            llm = ChatOpenAI(
                model=settings.llm_model,
                temperature=0.1,
                base_url=settings.llm_base_url
            )
            
            prompt = INTENT_PROMPT.format_messages(
                user_message=user_message,
                history=history
            )
            
            response = await llm.ainvoke(prompt)
            intent = response.content.strip().lower()
        
        logger.info(f"识别意图: {intent}")
        
        return {
            **state,
            "intent": intent
        }
    
    except Exception as e:
        logger.error(f"意图识别失败: {e}")
        return {
            **state,
            "intent": "consultation",  # 默认意图
            "error": str(e)
        }


def _quick_intent_detection(message: str) -> str | None:
    """
    快速意图检测（基于关键词）
    
    Returns:
        意图类型，如果无法快速识别则返回 None
    """
    message_lower = message.lower()
    
    # 工单创建关键词
    case_keywords = ["起诉", "立案", "律师函", "诉讼", "仲裁", "我要告", "帮我写"]
    if any(keyword in message_lower for keyword in case_keywords):
        return "case_creation"
    
    # 问候关键词
    greeting_keywords = ["你好", "您好", "hello", "hi", "早上好", "晚上好"]
    if any(keyword in message_lower for keyword in greeting_keywords):
        return "greeting"
    
    # 文档请求关键词
    doc_keywords = ["合同", "协议", "模板", "生成", "写一份"]
    if any(keyword in message_lower for keyword in doc_keywords):
        return "document_request"
    
    return None

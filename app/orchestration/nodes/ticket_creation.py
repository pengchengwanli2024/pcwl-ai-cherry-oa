"""
工单创建节点
当检测到需要创建工单时，自动创建并填充信息
"""
from typing import Dict, Any
from loguru import logger
from app.orchestration.state import LegalConsultationState
from app.gateway.bytedesk_client import BytedeskClient
from app.config import settings
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


# 工单信息提取 Prompt
TICKET_EXTRACTION_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """你是一个法律案件信息提取专家。
从用户对话中提取以下信息：
1. 当事人（原告、被告）
2. 案由（纠纷类型）
3. 涉案金额
4. 案件描述
5. 相关法条

请以 JSON 格式返回，如果某项信息缺失，使用 null。"""),
    ("human", "用户对话历史：\n{conversation_history}")
])


async def ticket_creation_node(state: LegalConsultationState) -> LegalConsultationState:
    """
    工单创建节点
    
    从对话中提取信息，创建工单
    """
    try:
        user_id = state.get("user_id", "")
        messages = state.get("messages", [])
        user_message = state.get("user_message", "")
        
        # 构建对话历史
        conversation_history = "\n".join([
            f"{msg.get('role', 'user')}: {msg.get('content', '')}"
            for msg in messages
        ])
        conversation_history += f"\nuser: {user_message}"
        
        # 使用 LLM 提取工单信息
        llm = ChatOpenAI(
            model=settings.llm_model,
            temperature=0.1,
            base_url=settings.llm_base_url
        )
        
        prompt = TICKET_EXTRACTION_PROMPT.format_messages(
            conversation_history=conversation_history
        )
        
        response = await llm.ainvoke(prompt)
        
        # 解析 JSON（简化处理，实际应更严格）
        import json
        try:
            ticket_metadata = json.loads(response.content)
        except:
            # 如果解析失败，使用默认值
            ticket_metadata = {
                "description": user_message,
                "case_type": "法律咨询"
            }
        
        # 创建工单标题
        case_type = ticket_metadata.get("case_type", "法律咨询")
        title = f"{case_type} - {user_id[:8]}"
        
        # 调用 Bytedesk API 创建工单
        bytedesk_client = BytedeskClient(
            api_url=settings.bytedesk_api_url,
            api_key=settings.bytedesk_api_key
        )
        
        ticket_result = await bytedesk_client.create_ticket(
            user_id=user_id,
            title=title,
            description=user_message,
            metadata=ticket_metadata
        )
        
        ticket_id = ticket_result.get("ticket_id")
        logger.info(f"工单创建成功: {ticket_id}")
        
        return {
            **state,
            "ticket_id": ticket_id,
            "ticket_metadata": ticket_metadata,
            "should_create_ticket": False  # 已创建，标记为完成
        }
    
    except Exception as e:
        logger.error(f"工单创建失败: {e}")
        return {
            **state,
            "error": f"工单创建失败: {str(e)}"
        }

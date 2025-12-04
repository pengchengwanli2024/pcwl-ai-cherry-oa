"""
LangGraph 状态定义
"""
from typing import TypedDict, List, Dict, Any, Optional, Annotated
from langgraph.graph.message import add_messages


class LegalConsultationState(TypedDict):
    """
    法律咨询工作流状态
    
    包含整个对话流程中需要维护的所有状态信息
    """
    # 基础信息
    thread_id: str
    user_id: str
    user_message: str
    
    # 消息历史
    messages: Annotated[List[Dict[str, Any]], add_messages]
    
    # 上下文信息
    context: Dict[str, Any]
    
    # 意图识别结果
    intent: Optional[str]  # "consultation", "case_creation", "document_request", etc.
    
    # 是否需要澄清
    needs_clarification: bool
    clarification_question: Optional[str]
    
    # GraphRAG 检索结果
    retrieved_documents: List[Dict[str, Any]]
    graph_entities: List[Dict[str, Any]]
    
    # GRPO 生成结果
    candidate_responses: List[Dict[str, Any]]
    selected_response: Optional[str]
    critic_scores: Dict[str, float]
    
    # 工单相关
    should_create_ticket: bool
    ticket_metadata: Optional[Dict[str, Any]]
    ticket_id: Optional[str]
    
    # 转人工相关
    should_transfer: bool
    transfer_reason: Optional[str]
    
    # 错误信息
    error: Optional[str]

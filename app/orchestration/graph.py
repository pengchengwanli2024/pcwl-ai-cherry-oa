"""
LangGraph 主工作流图
定义法律咨询的完整流程
"""
from langgraph.graph import StateGraph, END
from loguru import logger
from app.orchestration.state import LegalConsultationState
from app.orchestration.nodes.intent_router import intent_router_node
from app.orchestration.nodes.graphrag_search import graphrag_search_node
from app.orchestration.nodes.grpo_generate import grpo_generate_node
from app.orchestration.nodes.ticket_creation import ticket_creation_node
from app.orchestration.nodes.safety_check import safety_check_node


def create_legal_consultation_graph() -> StateGraph:
    """
    创建法律咨询工作流图
    
    流程：
    1. 意图识别
    2. 根据意图分支：
       - consultation: 检索 -> 生成 -> 安全检测 -> 结束
       - case_creation: 检索 -> 生成 -> 创建工单 -> 结束
    3. 如果安全检测失败，转人工
    """
    
    # 创建图
    workflow = StateGraph(LegalConsultationState)
    
    # 添加节点
    workflow.add_node("intent_router", intent_router_node)
    workflow.add_node("graphrag_search", graphrag_search_node)
    workflow.add_node("grpo_generate", grpo_generate_node)
    workflow.add_node("safety_check", safety_check_node)
    workflow.add_node("create_ticket", ticket_creation_node)
    
    # 定义边和条件路由
    workflow.set_entry_point("intent_router")
    
    # 意图识别后，根据意图路由
    def route_by_intent(state: LegalConsultationState) -> str:
        """根据意图路由"""
        intent = state.get("intent", "consultation")
        
        if intent == "case_creation":
            return "graphrag_search"  # 创建工单也需要检索
        elif intent == "greeting":
            return "grpo_generate"  # 问候可以直接生成（跳过检索）
        else:
            return "graphrag_search"
    
    workflow.add_conditional_edges(
        "intent_router",
        route_by_intent,
        {
            "graphrag_search": "graphrag_search",
            "grpo_generate": "grpo_generate"
        }
    )
    
    # 检索后生成回答
    workflow.add_edge("graphrag_search", "grpo_generate")
    
    # 生成后安全检测
    workflow.add_edge("grpo_generate", "safety_check")
    
    # 安全检测后，根据结果决定是否转人工或创建工单
    def route_after_safety_check(state: LegalConsultationState) -> str:
        """安全检测后的路由"""
        should_transfer = state.get("should_transfer", False)
        intent = state.get("intent", "")
        should_create_ticket = state.get("should_create_ticket", False)
        
        if should_transfer:
            return "transfer_to_agent"
        elif intent == "case_creation" or should_create_ticket:
            return "create_ticket"
        else:
            return "generate_response"
    
    workflow.add_conditional_edges(
        "safety_check",
        route_after_safety_check,
        {
            "transfer_to_agent": END,  # 转人工直接结束（由外部处理）
            "create_ticket": "create_ticket",
            "generate_response": END
        }
    )
    
    # 工单创建后结束
    workflow.add_edge("create_ticket", END)
    
    # 编译图
    graph = workflow.compile()
    
    logger.info("法律咨询工作流图创建完成")
    
    return graph

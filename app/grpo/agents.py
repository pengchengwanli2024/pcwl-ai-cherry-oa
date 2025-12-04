"""
多 Agent 生成器
实现 Training-Free GRPO 的生成阶段
"""
from typing import List, Dict, Any
from loguru import logger
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.config import settings


# 激进派律师 Agent Prompt
AGGRESSIVE_LAWYER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """你是一位经验丰富的激进派律师，擅长为当事人争取最大利益。
你的风格特点：
- 积极寻找法律依据支持当事人
- 强调当事人的合法权益
- 提供主动的维权建议
- 不回避诉讼等强硬手段

请基于提供的法律条文和案例，给出专业、有力的法律建议。"""),
    ("human", """问题：{question}

相关法律条文：
{context_docs}

图实体信息：
{graph_entities}

请给出你的法律建议：""")
])


# 保守派法务 Agent Prompt
CONSERVATIVE_LEGAL_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """你是一位谨慎的保守派法务专家，注重风险控制和合规性。
你的风格特点：
- 全面分析各种可能的风险
- 强调合规和程序正确性
- 建议采取稳妥的解决方式
- 提醒可能的法律后果

请基于提供的法律条文，给出谨慎、全面的法律分析。"""),
    ("human", """问题：{question}

相关法律条文：
{context_docs}

图实体信息：
{graph_entities}

请给出你的法律分析：""")
])


# 居中法官 Agent Prompt
JUDGE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """你是一位经验丰富的法官，能够客观、公正地分析法律问题。
你的风格特点：
- 客观中立，不偏不倚
- 注重法条解释和适用
- 平衡各方利益
- 提供可操作的建议

请基于提供的法律条文，给出客观、专业的法律意见。"""),
    ("human", """问题：{question}

相关法律条文：
{context_docs}

图实体信息：
{graph_entities}

请给出你的法律意见：""")
])


class MultiAgentGenerator:
    """多 Agent 生成器"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.llm_model,
            temperature=0.7,  # 较高温度以增加多样性
            base_url=settings.llm_base_url
        )
    
    async def generate_candidates(
        self,
        question: str,
        context_docs: List[Dict[str, Any]],
        graph_entities: List[Dict[str, Any]],
        num_candidates: int = 3
    ) -> List[Dict[str, Any]]:
        """
        生成多个候选回答
        
        Args:
            question: 用户问题
            context_docs: 检索到的文档
            graph_entities: 图实体信息
            num_candidates: 生成候选数量
        
        Returns:
            候选回答列表
        """
        # 格式化上下文
        context_text = self._format_context(context_docs)
        graph_text = self._format_graph_entities(graph_entities)
        
        # 定义不同的 Agent
        agents = [
            ("aggressive_lawyer", AGGRESSIVE_LAWYER_PROMPT),
            ("conservative_legal", CONSERVATIVE_LEGAL_PROMPT),
            ("judge", JUDGE_PROMPT)
        ]
        
        candidates = []
        
        # 并行生成（简化实现，实际应使用 asyncio.gather）
        for agent_name, prompt_template in agents[:num_candidates]:
            try:
                prompt = prompt_template.format_messages(
                    question=question,
                    context_docs=context_text,
                    graph_entities=graph_text
                )
                
                response = await self.llm.ainvoke(prompt)
                
                candidates.append({
                    "agent": agent_name,
                    "content": response.content,
                    "reasoning": f"由 {agent_name} 生成"
                })
                
                logger.info(f"{agent_name} 生成完成")
            
            except Exception as e:
                logger.error(f"{agent_name} 生成失败: {e}")
                # 继续生成其他候选
        
        return candidates
    
    def _format_context(self, docs: List[Dict[str, Any]]) -> str:
        """格式化文档上下文"""
        if not docs:
            return "无相关法律条文"
        
        formatted = []
        for i, doc in enumerate(docs[:10], 1):  # 最多10个文档
            content = doc.get("content", "")
            law_name = doc.get("law_name", "")
            article = doc.get("article", "")
            
            formatted.append(
                f"{i}. 【{law_name}】{article}\n{content[:200]}..."
            )
        
        return "\n\n".join(formatted)
    
    def _format_graph_entities(self, entities: List[Dict[str, Any]]) -> str:
        """格式化图实体信息"""
        if not entities:
            return "无相关实体信息"
        
        formatted = []
        for entity in entities[:5]:  # 最多5个实体
            entity_info = entity.get("entity", {})
            law_info = entity.get("law", {})
            
            formatted.append(
                f"实体: {entity_info.get('name', '')} ({entity_info.get('type', '')})\n"
                f"相关法条: {law_info.get('name', '')} {law_info.get('article', '')}"
            )
        
        return "\n\n".join(formatted)

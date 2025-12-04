"""
Critic 评分器
对生成的回答进行评分，检查法条引用准确性和逻辑自洽性
"""
from typing import Dict, Any, List
from loguru import logger
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.config import settings
from app.graphrag.neo4j_client import get_neo4j_client


# Critic 评分 Prompt
CRITIC_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """你是一位严格的法律专家，负责评估 AI 生成的法律建议质量。

评估维度：
1. **法条引用准确性** (0-1分): 引用的法律条文是否真实存在，是否与问题相关
2. **逻辑自洽性** (0-1分): 推理过程是否逻辑清晰，结论是否与前提一致
3. **实用性** (0-1分): 建议是否具有可操作性，是否解决了用户问题
4. **完整性** (0-1分): 是否涵盖了问题的关键方面

请对每个维度打分（0-1之间的小数），然后计算总分（0-4分）。

输出格式（JSON）：
{
    "accuracy": 0.9,
    "coherence": 0.8,
    "practicality": 0.85,
    "completeness": 0.75,
    "total_score": 3.3,
    "issues": ["指出发现的问题"]
}"""),
    ("human", """问题：{question}

AI 生成的回答：
{response}

相关法律条文（用于验证引用）：
{context_docs}

请评估这个回答的质量：""")
])


class CriticAgent:
    """Critic 评分器"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.llm_model,
            temperature=0.1,  # 低温度以保证评分一致性
            base_url=settings.llm_base_url
        )
        self.neo4j_client = get_neo4j_client()
    
    async def score_response(
        self,
        question: str,
        response: str,
        context_docs: List[Dict[str, Any]],
        graph_entities: List[Dict[str, Any]]
    ) -> float:
        """
        对回答进行评分
        
        Args:
            question: 用户问题
            response: AI 生成的回答
            context_docs: 检索到的文档
            graph_entities: 图实体信息
        
        Returns:
            总分（0-4分）
        """
        try:
            # 1. 使用 LLM 进行综合评分
            context_text = self._format_context(context_docs)
            
            prompt = CRITIC_PROMPT.format_messages(
                question=question,
                response=response,
                context_docs=context_text
            )
            
            llm_response = await self.llm.ainvoke(prompt)
            
            # 解析 JSON 响应
            import json
            try:
                score_data = json.loads(llm_response.content)
                total_score = score_data.get("total_score", 0.0)
            except:
                # 如果解析失败，尝试从文本中提取数字
                total_score = self._extract_score_from_text(llm_response.content)
            
            # 2. 验证法条引用（通过 Neo4j）
            accuracy_penalty = await self._verify_law_citations(response, context_docs)
            total_score -= accuracy_penalty
            
            # 确保分数在合理范围内
            total_score = max(0.0, min(4.0, total_score))
            
            logger.info(f"Critic 评分: {total_score:.2f}")
            return total_score
        
        except Exception as e:
            logger.error(f"Critic 评分失败: {e}")
            return 0.0  # 出错时返回最低分
    
    async def _verify_law_citations(
        self,
        response: str,
        context_docs: List[Dict[str, Any]]
    ) -> float:
        """
        验证法条引用准确性
        
        Returns:
            扣分（如果发现错误引用）
        """
        # 简单的实现：检查回答中提到的法条是否在上下文中
        # 实际应该更严格地验证
        
        penalty = 0.0
        cited_laws = self._extract_law_citations(response)
        
        if not cited_laws:
            return 0.0  # 没有引用，不扣分
        
        # 检查引用的法条是否在检索结果中
        available_laws = {doc.get("law_name", "") for doc in context_docs}
        
        for cited_law in cited_laws:
            if cited_law not in available_laws:
                # 引用不在检索结果中，可能是不准确的
                penalty += 0.2
        
        return min(penalty, 1.0)  # 最多扣1分
    
    def _extract_law_citations(self, text: str) -> List[str]:
        """从文本中提取引用的法律名称"""
        # 简单实现：查找常见的法律名称模式
        import re
        patterns = [
            r"《([^》]+)》",
            r"([^，。]+法)",
        ]
        
        citations = []
        for pattern in patterns:
            matches = re.findall(pattern, text)
            citations.extend(matches)
        
        return list(set(citations))
    
    def _extract_score_from_text(self, text: str) -> float:
        """从文本中提取分数"""
        import re
        # 查找数字
        numbers = re.findall(r"\d+\.?\d*", text)
        if numbers:
            try:
                return float(numbers[0])
            except:
                pass
        return 2.0  # 默认中等分数
    
    def _format_context(self, docs: List[Dict[str, Any]]) -> str:
        """格式化上下文"""
        if not docs:
            return "无相关法律条文"
        
        formatted = []
        for doc in docs[:10]:
            law_name = doc.get("law_name", "")
            article = doc.get("article", "")
            formatted.append(f"{law_name} {article}")
        
        return "\n".join(formatted)

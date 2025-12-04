"""
PII（个人身份信息）过滤
在发送给 LLM 前过滤敏感信息
"""
from typing import Dict, Any, List
from loguru import logger
from app.config import settings


class PIIFilter:
    """PII 过滤器"""
    
    def __init__(self):
        self.enabled = settings.pii_filter_enabled
        
        if self.enabled:
            try:
                from presidio_analyzer import AnalyzerEngine
                from presidio_anonymizer import AnonymizerEngine
                
                self.analyzer = AnalyzerEngine()
                self.anonymizer = AnonymizerEngine()
            except ImportError:
                logger.warning("Presidio 未安装，使用简单正则过滤")
                self.analyzer = None
                self.anonymizer = None
    
    def filter(self, text: str) -> str:
        """
        过滤文本中的 PII
        
        Args:
            text: 原始文本
        
        Returns:
            过滤后的文本
        """
        if not self.enabled:
            return text
        
        try:
            if self.analyzer and self.anonymizer:
                # 使用 Presidio
                results = self.analyzer.analyze(text=text, language="zh")
                anonymized = self.anonymizer.anonymize(
                    text=text,
                    analyzer_results=results
                )
                return anonymized.text
            else:
                # 使用简单正则
                return self._simple_filter(text)
        
        except Exception as e:
            logger.error(f"PII 过滤失败: {e}")
            return text  # 出错时返回原文本
    
    def _simple_filter(self, text: str) -> str:
        """简单正则过滤"""
        import re
        
        # 身份证号（18位）
        text = re.sub(r"\d{17}[\dXx]", "[身份证号]", text)
        
        # 手机号（11位）
        text = re.sub(r"1[3-9]\d{9}", "[手机号]", text)
        
        # 银行卡号（16-19位）
        text = re.sub(r"\d{16,19}", "[银行卡号]", text)
        
        return text

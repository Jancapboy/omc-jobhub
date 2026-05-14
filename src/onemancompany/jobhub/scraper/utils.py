"""
爬虫工具集

提供反爬、请求、解析等通用工具。
"""

import random
from typing import List, Optional

from fake_useragent import UserAgent


class ScraperUtils:
    """爬虫通用工具类"""
    
    _ua = UserAgent(fallback="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    
    @classmethod
    def random_ua(cls) -> str:
        """获取随机 User-Agent"""
        try:
            return cls._ua.random
        except Exception:
            return (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
    
    @classmethod
    def random_delay(cls, min_sec: float = 1.0, max_sec: float = 3.0) -> float:
        """生成随机延迟秒数"""
        return random.uniform(min_sec, max_sec)
    
    @classmethod
    def clean_text(cls, text: Optional[str]) -> str:
        """清洗文本：去空白、去HTML标签残留"""
        if not text:
            return ""
        import re
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    @classmethod
    def extract_skills(cls, text: str, known_skills: List[str]) -> List[str]:
        """
        从文本中提取技能关键词
        
        Args:
            text: 待分析文本
            known_skills: 已知的技能词库
            
        Returns:
            提取到的技能列表
        """
        text_lower = text.lower()
        found = []
        for skill in known_skills:
            if skill.lower() in text_lower:
                found.append(skill)
        return found

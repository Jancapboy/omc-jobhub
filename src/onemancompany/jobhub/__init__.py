"""
OMC-JobHub: 智能接单与招聘匹配中心

OneManCompany 的二次开发模块，为 AI 一人公司增加外部市场对接能力。
"""

__version__ = "1.0.0"

from .models import JobPosting, MatchResult, BidProposal
from .scraper.base import BaseScraper

__all__ = [
    "JobPosting",
    "MatchResult", 
    "BidProposal",
    "BaseScraper",
]

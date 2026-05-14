"""
Mock Scraper — 测试用爬虫

用于本地开发和测试，无需访问真实网站。
"""

from datetime import datetime, timedelta
from typing import List

from loguru import logger

from ..models import BudgetRange, ClientInfo, JobPosting, PlatformEnum
from .base import BaseScraper


class MockScraper(BaseScraper):
    """
    Mock 爬虫，生成模拟数据用于测试
    """
    
    name = "mock"
    platform = PlatformEnum.MOCK
    base_url = "https://mock.jobhub.local"
    
    async def scrape(self, limit: int = 50) -> List[JobPosting]:
        """生成模拟职位数据"""
        logger.info("[mock] Generating {} mock jobs...", limit)
        
        mock_jobs = [
            {
                "id": "mock_001",
                "title": "React + Node.js 全栈开发 — 电商平台",
                "description": "需要一个全栈工程师开发电商小程序，要求React前端，Node.js后端，MySQL数据库。工期2周。",
                "budget": {"min": 15000, "max": 25000, "currency": "CNY"},
                "skills": ["React", "Node.js", "MySQL", "微信小程序"],
                "posted_at": datetime.utcnow() - timedelta(hours=2),
                "deadline": datetime.utcnow() + timedelta(days=7),
                "url": "https://mock.jobhub.local/jobs/001",
                "client_info": {"name": "某电商公司", "rating": 4.5, "completed_projects": 12},
            },
            {
                "id": "mock_002",
                "title": "Python 数据爬虫脚本",
                "description": "需要爬取某招聘网站数据，要求使用Playwright，反爬策略，数据存储到PostgreSQL。",
                "budget": {"min": 5000, "max": 8000, "currency": "CNY"},
                "skills": ["Python", "Playwright", "PostgreSQL", "爬虫"],
                "posted_at": datetime.utcnow() - timedelta(hours=5),
                "deadline": datetime.utcnow() + timedelta(days=3),
                "url": "https://mock.jobhub.local/jobs/002",
                "client_info": {"name": "数据实验室", "rating": 4.8, "completed_projects": 30},
            },
            {
                "id": "mock_003",
                "title": "UI/UX 设计 — SaaS 后台系统",
                "description": "为B端SaaS产品设计后台管理界面，要求Figma交付，组件化设计，深色模式支持。",
                "budget": {"min": 8000, "max": 15000, "currency": "CNY"},
                "skills": ["Figma", "UI设计", "UX设计", "SaaS"],
                "posted_at": datetime.utcnow() - timedelta(hours=8),
                "deadline": datetime.utcnow() + timedelta(days=5),
                "url": "https://mock.jobhub.local/jobs/003",
                "client_info": {"name": "SaaS创业公司", "rating": 4.2, "completed_projects": 5},
            },
            {
                "id": "mock_004",
                "title": "Flutter 跨平台App开发",
                "description": "开发一个社交类App，iOS+Android双端，要求Flutter，Firebase后端，实时聊天功能。",
                "budget": {"min": 30000, "max": 50000, "currency": "CNY"},
                "skills": ["Flutter", "Firebase", "Dart", "iOS", "Android"],
                "posted_at": datetime.utcnow() - timedelta(hours=12),
                "deadline": datetime.utcnow() + timedelta(days=14),
                "url": "https://mock.jobhub.local/jobs/004",
                "client_info": {"name": "社交App团队", "rating": 4.0, "completed_projects": 3},
            },
            {
                "id": "mock_005",
                "title": "AI 客服机器人开发",
                "description": "基于大模型开发企业智能客服，接入微信公众号和网页，要求支持RAG知识库。",
                "budget": {"min": 20000, "max": 40000, "currency": "CNY"},
                "skills": ["Python", "LangChain", "RAG", "FastAPI", "大模型"],
                "posted_at": datetime.utcnow() - timedelta(hours=24),
                "deadline": datetime.utcnow() + timedelta(days=10),
                "url": "https://mock.jobhub.local/jobs/005",
                "client_info": {"name": "企业服务厂商", "rating": 4.9, "completed_projects": 50},
            },
        ]
        
        jobs = []
        for raw in mock_jobs[:limit]:
            job = self._normalize_job(raw)
            if job:
                jobs.append(job)
        
        logger.success("[mock] Generated {} mock jobs", len(jobs))
        return jobs

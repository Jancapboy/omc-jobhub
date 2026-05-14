"""
爬虫抽象基类

所有平台爬虫必须继承此类，实现统一接口。
"""

import random
from abc import ABC, abstractmethod
from typing import List, Optional

from loguru import logger

from ..models import JobPosting, PlatformEnum


class BaseScraper(ABC):
    """
    爬虫抽象基类
    
    子类必须实现:
    - name: 平台标识
    - platform: PlatformEnum 枚举值
    - scrape(): 核心爬取逻辑
    """
    
    name: str = ""
    platform: PlatformEnum = PlatformEnum.MOCK
    base_url: str = ""
    
    def __init__(
        self,
        keywords: Optional[List[str]] = None,
        max_pages: int = 5,
        request_delay: tuple = (1, 3),
        max_retries: int = 3,
        proxy_url: Optional[str] = None,
    ):
        self.keywords = keywords or []
        self.max_pages = max_pages
        self.request_delay = request_delay
        self.max_retries = max_retries
        self.proxy_url = proxy_url
        self._session = None
        
        logger.info(
            "[{}] Scraper initialized: keywords={}, max_pages={}",
            self.name,
            self.keywords,
            self.max_pages,
        )
    
    @abstractmethod
    async def scrape(self, limit: int = 50) -> List[JobPosting]:
        """
        执行爬取
        
        Args:
            limit: 最大返回数量
            
        Returns:
            职位列表，按发布时间倒序
            
        Raises:
            ScraperError: 爬取失败
        """
        pass
    
    async def health_check(self) -> bool:
        """
        检查目标网站可访问性
        
        Returns:
            True if accessible
        """
        try:
            # 子类可覆盖此实现
            # 默认尝试访问 base_url
            import httpx
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(self.base_url)
                return response.status_code < 400
        except Exception as e:
            logger.warning("[{}] Health check failed: {}", self.name, e)
            return False
    
    def _random_delay(self) -> None:
        """随机延迟，避免请求过快"""
        import asyncio
        delay = random.uniform(*self.request_delay)
        asyncio.create_task(asyncio.sleep(delay))
    
    def _normalize_job(self, raw: dict) -> Optional[JobPosting]:
        """
        将原始数据清洗为标准 JobPosting 格式
        
        子类可覆盖以实现平台特定的清洗逻辑。
        """
        try:
            return JobPosting(
                id=f"{self.platform.value}_{raw.get('id', '')}",
                platform=self.platform,
                title=raw.get("title", ""),
                description=raw.get("description", ""),
                url=raw.get("url", ""),
                budget=raw.get("budget"),
                skills_required=raw.get("skills", []),
                posted_at=raw.get("posted_at"),
                deadline=raw.get("deadline"),
                client_info=raw.get("client_info"),
                raw_data=raw,
            )
        except Exception as e:
            logger.error("[{}] Failed to normalize job: {}", self.name, e)
            return None
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口，清理资源"""
        if self._session:
            await self._session.close()


class ScraperError(Exception):
    """爬虫相关异常"""
    
    def __init__(self, platform: str, message: str, original_error: Optional[Exception] = None):
        self.platform = platform
        self.original_error = original_error
        super().__init__(f"[{platform}] {message}")

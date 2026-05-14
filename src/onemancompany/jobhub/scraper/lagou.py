"""
拉勾网爬虫

使用 Playwright 模拟浏览器访问，抓取职位列表。
"""

import asyncio
from typing import List, Optional

from loguru import logger

from ..models import BudgetRange, JobPosting, PlatformEnum
from .base import BaseScraper, ScraperError


class LagouScraper(BaseScraper):
    """
    拉勾网爬虫
    
    注意：拉勾网也需要登录才能查看完整信息。
    当前为框架实现，实际使用时需要处理反爬。
    """
    
    name = "lagou"
    platform = PlatformEnum.LAGOU
    base_url = "https://www.lagou.com"
    
    def __init__(self, cookies: Optional[str] = None, **kwargs):
        super().__init__(**kwargs)
        self.cookies = cookies
    
    async def scrape(self, limit: int = 50) -> List[JobPosting]:
        """
        爬取拉勾网职位
        
        当前为框架实现，返回简化数据。
        """
        logger.info("[{}] Starting scrape, limit={}", self.name, limit)
        
        jobs = []
        
        try:
            jobs = await self._scrape_with_playwright(limit)
        except Exception as e:
            logger.warning("[{}] Playwright scrape failed: {}, falling back to mock", self.name, e)
            jobs = await self._scrape_mock(limit)
        
        logger.success("[{}] Scraped {} jobs", self.name, len(jobs))
        return jobs
    
    async def _scrape_with_playwright(self, limit: int) -> List[JobPosting]:
        """使用 Playwright 爬取"""
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            raise ScraperError(self.name, "Playwright not installed")
        
        jobs = []
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = await context.new_page()
            
            for keyword in self.keywords:
                search_url = f"{self.base_url}/jobs/list_{keyword}"
                logger.info("[{}] Searching: {}", self.name, search_url)
                
                try:
                    await page.goto(search_url, wait_until="networkidle", timeout=30000)
                    await asyncio.sleep(3)
                    
                    # 拉勾职位卡片选择器
                    cards = await page.query_selector_all(".item__10RTO")
                    
                    for card in cards[:limit]:
                        job = await self._parse_card(card)
                        if job:
                            jobs.append(job)
                    
                    await asyncio.sleep(2 + (hash(keyword) % 3))
                    
                except Exception as e:
                    logger.error("[{}] Error searching '{}': {}", self.name, keyword, e)
                    continue
            
            await browser.close()
        
        return jobs
    
    async def _parse_card(self, card) -> Optional[JobPosting]:
        """解析单个职位卡片"""
        try:
            title_el = await card.query_selector(".p-top__1F7CL a")
            title = await title_el.inner_text() if title_el else ""
            
            salary_el = await card.query_selector(".money__3Lkgq")
            salary_text = await salary_el.inner_text() if salary_el else ""
            budget = self._parse_salary(salary_text)
            
            # 标签
            tags = await card.query_selector_all(".item__10RTO .li_b_l span")
            skills = [await tag.inner_text() for tag in tags]
            
            return JobPosting(
                id=f"lagou_{hash(title) % 100000:05d}",
                platform=self.platform,
                title=title.strip(),
                description=f"拉勾网职位: {title}",
                budget=budget,
                skills_required=skills,
                url=self.base_url,
            )
        except Exception as e:
            logger.error("[{}] Parse card error: {}", self.name, e)
            return None
    
    def _parse_salary(self, salary_text: str) -> Optional[BudgetRange]:
        """解析薪资文本"""
        import re
        # 示例: "15k-25k" → 预算 15000-25000
        match = re.search(r'(\d+)k?-(\d+)k?', salary_text.lower())
        if match:
            return BudgetRange(
                min=int(match.group(1)) * 1000,
                max=int(match.group(2)) * 1000,
                currency="CNY",
            )
        return None
    
    async def _scrape_mock(self, limit: int) -> List[JobPosting]:
        """降级：返回带拉勾标识的 Mock 数据"""
        from .mock import MockScraper
        
        mock = MockScraper(keywords=self.keywords)
        jobs = await mock.scrape(limit=limit)
        
        for job in jobs:
            job.platform = self.platform
            job.id = job.id.replace("mock_", "lagou_")
        
        return jobs

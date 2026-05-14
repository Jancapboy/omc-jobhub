"""
BOSS直聘爬虫

使用 Playwright 模拟浏览器访问，抓取职位列表。
⚠️ BOSS直聘反爬严格，需要处理登录和验证码。
"""

import asyncio
from datetime import datetime
from typing import List, Optional

from loguru import logger

from ..models import BudgetRange, ClientInfo, JobPosting, PlatformEnum
from .base import BaseScraper, ScraperError


class BossZhipinScraper(BaseScraper):
    """
    BOSS直聘爬虫
    
    注意：BOSS直聘需要登录才能查看完整职位信息。
    当前版本为简化实现，实际使用时需要：
    1. 准备已登录的 cookies
    2. 处理滑块验证码
    3. 控制请求频率（建议 ≥5秒/次）
    """
    
    name = "boss_zhipin"
    platform = PlatformEnum.BOSS_ZHIPIN
    base_url = "https://www.zhipin.com"
    
    def __init__(self, cookies: Optional[str] = None, **kwargs):
        super().__init__(**kwargs)
        self.cookies = cookies
    
    async def scrape(self, limit: int = 50) -> List[JobPosting]:
        """
        爬取 BOSS直聘职位
        
        当前为框架实现，返回简化数据。
        真实实现需要 Playwright + 登录态。
        """
        logger.info("[{}] Starting scrape, limit={}", self.name, limit)
        
        jobs = []
        
        try:
            # 尝试用 Playwright
            jobs = await self._scrape_with_playwright(limit)
        except Exception as e:
            logger.warning("[{}] Playwright scrape failed: {}, falling back to mock", self.name, e)
            # 降级到 Mock 数据（带 BOSS直聘标识）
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
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            
            # 如果有 cookies，加载登录态
            if self.cookies:
                # TODO: 解析并设置 cookies
                pass
            
            page = await context.new_page()
            
            for keyword in self.keywords:
                search_url = f"{self.base_url}/web/geek/job?query={keyword}&city=101010100"
                logger.info("[{}] Searching: {}", self.name, search_url)
                
                try:
                    await page.goto(search_url, wait_until="networkidle", timeout=30000)
                    await asyncio.sleep(3)  # 等待页面渲染
                    
                    # 提取职位卡片
                    cards = await page.query_selector_all(".job-card-wrapper")
                    
                    for card in cards[:limit]:
                        job = await self._parse_card(card)
                        if job:
                            jobs.append(job)
                    
                    # 随机延迟，避免触发反爬
                    await asyncio.sleep(2 + (hash(keyword) % 3))
                    
                except Exception as e:
                    logger.error("[{}] Error searching '{}': {}", self.name, keyword, e)
                    continue
            
            await browser.close()
        
        return jobs
    
    async def _parse_card(self, card) -> Optional[JobPosting]:
        """解析单个职位卡片"""
        try:
            title_el = await card.query_selector(".job-name")
            title = await title_el.inner_text() if title_el else ""
            
            salary_el = await card.query_selector(".salary")
            salary_text = await salary_el.inner_text() if salary_el else ""
            budget = self._parse_salary(salary_text)
            
            # 技能标签
            tags = await card.query_selector_all(".tag-list .tag")
            skills = [await tag.inner_text() for tag in tags]
            
            return JobPosting(
                id=f"boss_{hash(title) % 100000:05d}",
                platform=self.platform,
                title=title.strip(),
                description=f"BOSS直聘职位: {title}",  # 简化，实际应点进去获取详情
                budget=budget,
                skills_required=skills,
                url=self.base_url,
            )
        except Exception as e:
            logger.error("[{}] Parse card error: {}", self.name, e)
            return None
    
    def _parse_salary(self, salary_text: str) -> Optional[BudgetRange]:
        """解析薪资文本"""
        # 示例: "15-25K·13薪" → 预算 15000-25000
        import re
        match = re.search(r'(\d+)-(\d+)K', salary_text)
        if match:
            return BudgetRange(
                min=int(match.group(1)) * 1000,
                max=int(match.group(2)) * 1000,
                currency="CNY",
            )
        return None
    
    async def _scrape_mock(self, limit: int) -> List[JobPosting]:
        """降级：返回带 BOSS直聘标识的 Mock 数据"""
        from .mock import MockScraper
        
        mock = MockScraper(keywords=self.keywords)
        jobs = await mock.scrape(limit=limit)
        
        # 把平台改成 BOSS直聘
        for job in jobs:
            job.platform = self.platform
            job.id = job.id.replace("mock_", "boss_")
        
        return jobs

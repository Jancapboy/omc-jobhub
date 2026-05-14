"""
爬虫层

提供统一的职位数据抓取能力，支持多平台扩展。
"""

from .base import BaseScraper
from .utils import ScraperUtils

__all__ = ["BaseScraper", "ScraperUtils"]

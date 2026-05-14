"""
JobHub FastAPI 路由

提供 RESTful API 和 WebSocket 事件。
"""

from fastapi import APIRouter

router = APIRouter(prefix="/api/jobhub", tags=["jobhub"])

from . import jobs, matches, bids, stats

__all__ = ["router"]

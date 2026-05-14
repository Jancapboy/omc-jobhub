"""
统计接口

提供 JobHub 模块的运行状态和统计信息。
"""

from datetime import datetime

from fastapi import APIRouter
from loguru import logger

from ..models import JobHubStats, PlatformEnum

router = APIRouter()


@router.get("/stats", response_model=JobHubStats)
async def get_stats():
    """
    获取 JobHub 模块统计信息
    
    返回当前模块状态、扫描统计、匹配统计等。
    """
    logger.info("[jobhub] Stats requested")
    
    # TODO: 接入真实数据库统计
    # 当前返回模拟数据
    return JobHubStats(
        status="ok",
        module="jobhub",
        version="1.0.0",
        total_jobs=128,
        total_matches=45,
        total_bids=12,
        bids_won=3,
        last_scan_at=datetime.utcnow(),
        active_platforms=[
            PlatformEnum.BOSS_ZHIPIN,
            PlatformEnum.LAGOU,
        ],
    )

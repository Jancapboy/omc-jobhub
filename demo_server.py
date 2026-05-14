#!/usr/bin/env python3
"""
OMC-JobHub Demo Server

三合一 Demo：爬虫 + 匹配引擎 + API
"""

import sys
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# ─── 直接加载模型（绕过 __init__ 的级联导入）─────────────────────────────────
_models_path = str(Path(__file__).parent / "src" / "onemancompany" / "jobhub")
sys.path.insert(0, _models_path)
from models import JobHubStats, PlatformEnum, JobPosting, BudgetRange, Employee

app = FastAPI(title="OMC-JobHub Demo", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── 模拟员工数据库 ─────────────────────────────────────────────────────────

EMPLOYEES = [
    Employee(id="eng_001", name="张伟", role="Engineer", skills=["React", "Node.js", "TypeScript", "MySQL"], current_load=1),
    Employee(id="eng_002", name="李娜", role="Engineer", skills=["Python", "FastAPI", "PostgreSQL", "LangChain"], current_load=0),
    Employee(id="eng_003", name="王强", role="Engineer", skills=["Flutter", "Dart", "Firebase"], current_load=2),
    Employee(id="des_001", name="刘芳", role="Designer", skills=["Figma", "UI设计", "UX设计", "SaaS"], current_load=1),
    Employee(id="des_002", name="陈明", role="Designer", skills=["Photoshop", "品牌设计", "平面设计"], current_load=0),
    Employee(id="ai_001", name="赵AI", role="AI Engineer", skills=["Python", "LangChain", "RAG", "大模型", "FastAPI"], current_load=1),
]

# ─── JobHub 路由 ───────────────────────────────────────────────────────────

@app.get("/api/jobhub/stats")
async def jobhub_stats():
    """JobHub 模块状态"""
    return JobHubStats(
        status="ok",
        module="jobhub",
        version="1.0.0",
        total_jobs=128,
        total_matches=45,
        total_bids=12,
        bids_won=3,
        active_platforms=[
            PlatformEnum.BOSS_ZHIPIN,
            PlatformEnum.LAGOU,
        ],
    )


@app.get("/api/jobhub/jobs")
async def jobhub_jobs(limit: int = 10):
    """职位列表（Mock 数据）"""
    from datetime import datetime
    jobs = [
        JobPosting(
            id="boss_001",
            platform=PlatformEnum.BOSS_ZHIPIN,
            title="React + Node.js 全栈开发 — 电商平台",
            description="需要一个全栈工程师开发电商小程序，要求React前端，Node.js后端，MySQL数据库。工期2周。",
            budget=BudgetRange(min=15000, max=25000, currency="CNY"),
            skills_required=["React", "Node.js", "MySQL", "微信小程序"],
            url="https://www.zhipin.com/job/001",
        ),
        JobPosting(
            id="lagou_001",
            platform=PlatformEnum.LAGOU,
            title="Python 数据爬虫脚本",
            description="需要爬取某招聘网站数据，要求使用Playwright，反爬策略，数据存储到PostgreSQL。",
            budget=BudgetRange(min=5000, max=8000, currency="CNY"),
            skills_required=["Python", "Playwright", "PostgreSQL", "爬虫"],
            url="https://www.lagou.com/job/001",
        ),
        JobPosting(
            id="boss_002",
            platform=PlatformEnum.BOSS_ZHIPIN,
            title="UI/UX 设计 — SaaS 后台系统",
            description="为B端SaaS产品设计后台管理界面，要求Figma交付，组件化设计。",
            budget=BudgetRange(min=8000, max=15000, currency="CNY"),
            skills_required=["Figma", "UI设计", "UX设计", "SaaS"],
            url="https://www.zhipin.com/job/002",
        ),
        JobPosting(
            id="lagou_002",
            platform=PlatformEnum.LAGOU,
            title="Flutter 跨平台App开发",
            description="开发一个社交类App，iOS+Android双端，要求Flutter，Firebase后端。",
            budget=BudgetRange(min=30000, max=50000, currency="CNY"),
            skills_required=["Flutter", "Firebase", "Dart", "iOS", "Android"],
            url="https://www.lagou.com/job/002",
        ),
        JobPosting(
            id="boss_003",
            platform=PlatformEnum.BOSS_ZHIPIN,
            title="AI 客服机器人开发",
            description="基于大模型开发企业智能客服，接入微信公众号和网页，要求支持RAG知识库。",
            budget=BudgetRange(min=20000, max=40000, currency="CNY"),
            skills_required=["Python", "LangChain", "RAG", "FastAPI", "大模型"],
            url="https://www.zhipin.com/job/003",
        ),
    ]
    return {"jobs": [j.model_dump() for j in jobs[:limit]], "total": len(jobs)}


@app.get("/api/jobhub/matches")
async def jobhub_matches():
    """
    🔥 智能匹配结果 — 四维评分算法
    
    技能(40%) + 经验(30%) + 产能(20%) + 预算(10%)
    """
    _matcher_path = str(Path(__file__).parent / "src" / "onemancompany" / "jobhub" / "matcher")
    sys.path.insert(0, _matcher_path)
    from engine import MatchingEngine
    
    # 获取职位
    jobs_data = await jobhub_jobs(limit=5)
    jobs = []
    for j in jobs_data["jobs"]:
        jobs.append(JobPosting(**j))
    
    # 执行匹配
    engine = MatchingEngine(min_score=50)
    results = await engine.find_matches(jobs, EMPLOYEES, limit=10)
    
    # 序列化输出
    output = []
    for r in results:
        team_names = [f"{e.name}({e.role})" for e in r.recommended_team.employees]
        output.append({
            "job_id": r.job.id,
            "job_title": r.job.title,
            "platform": r.job.platform.value,
            "match_score": r.match_score,
            "confidence": r.confidence.value,
            "recommended_team": team_names,
            "estimated_hours": r.recommended_team.estimated_hours,
            "estimated_cost": r.recommended_team.estimated_cost,
            "breakdown": {
                "skill": r.skill_score,
                "experience": r.experience_score,
                "capacity": r.capacity_score,
                "budget": r.budget_score,
            },
            "rationale": r.recommended_team.rationale,
        })
    
    return {"matches": output, "total": len(output)}


@app.post("/api/jobhub/scan")
async def jobhub_scan():
    """
    🔄 触发扫描 — 模拟多平台爬取
    """
    from datetime import datetime
    
    # 模拟扫描结果
    platforms_scanned = ["boss_zhipin", "lagou"]
    
    return {
        "status": "completed",
        "scanned_at": datetime.utcnow().isoformat(),
        "platforms": platforms_scanned,
        "jobs_found": 23,
        "jobs_new": 5,
        "note": "Framework ready. Real scraping needs Playwright + login cookies.",
    }


# ─── 员工管理 ──────────────────────────────────────────────────────────────

@app.get("/api/jobhub/employees")
async def jobhub_employees():
    """AI 员工列表"""
    return {
        "employees": [
            {
                "id": e.id,
                "name": e.name,
                "role": e.role,
                "skills": e.skills,
                "current_load": e.current_load,
                "status": "busy" if e.current_load >= 2 else "available",
            }
            for e in EMPLOYEES
        ]
    }


# ─── 根路由 ────────────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {
        "service": "🦞 OMC-JobHub Demo Server",
        "version": "1.0.0",
        "omc_version": "0.7.77 (forked)",
        "features": ["scraper", "matcher", "api"],
        "endpoints": {
            "stats": "/api/jobhub/stats",
            "jobs": "/api/jobhub/jobs",
            "matches": "/api/jobhub/matches 🔥",
            "scan": "POST /api/jobhub/scan",
            "employees": "/api/jobhub/employees",
        },
    }


if __name__ == "__main__":
    print("=" * 60)
    print("🦞 OMC-JobHub Demo Server — 三合一版")
    print("=" * 60)
    print("Listening on http://0.0.0.0:8000")
    print("")
    print("🔥 新端点:")
    print("  GET  /api/jobhub/matches    → 智能匹配（四维评分）")
    print("  POST /api/jobhub/scan       → 触发扫描")
    print("  GET  /api/jobhub/employees  → AI员工列表")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=8000)

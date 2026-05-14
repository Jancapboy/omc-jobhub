"""
OMC-JobHub 核心数据模型

定义职位、匹配结果、投标方案等核心数据结构。
"""

from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# ─── 枚举 ───────────────────────────────────────────────────────────────────

class PlatformEnum(str, Enum):
    """支持的数据源平台"""
    BOSS_ZHIPIN = "boss_zhipin"
    LAGOU = "lagou"
    UPWORK = "upwork"
    FIVERR = "fiverr"
    FREELANCER = "freelancer"
    MOCK = "mock"


class MatchConfidence(str, Enum):
    """匹配置信度"""
    HIGH = "high"      # ≥80
    MEDIUM = "medium"  # 60-79
    LOW = "low"        # <60


class MatchStatus(str, Enum):
    """匹配结果状态"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    BID_SUBMITTED = "bid_submitted"


class BidStatus(str, Enum):
    """投标状态"""
    DRAFT = "draft"
    SUBMITTED = "submitted"
    WON = "won"
    LOST = "lost"


class PriceStrategy(str, Enum):
    """报价策略"""
    MARKET = "market"           # 市场均价
    AGGRESSIVE = "aggressive"   # 低价抢单
    CONSERVATIVE = "conservative"  # 高价保利润


# ─── 基础模型 ───────────────────────────────────────────────────────────────

class BudgetRange(BaseModel):
    """预算范围"""
    min: Optional[int] = None
    max: Optional[int] = None
    currency: str = "CNY"
    
    def __str__(self) -> str:
        if self.min and self.max:
            return f"{self.currency} {self.min:,} - {self.max:,}"
        elif self.min:
            return f"{self.currency} ≥{self.min:,}"
        elif self.max:
            return f"{self.currency} ≤{self.max:,}"
        return "面议"


class ClientInfo(BaseModel):
    """雇主/客户信息"""
    name: Optional[str] = None
    rating: Optional[float] = None
    completed_projects: Optional[int] = None
    location: Optional[str] = None


class Employee(BaseModel):
    """AI 员工（复用 OMC 定义，此处为简化版）"""
    id: str
    name: str
    role: str
    skills: List[str] = Field(default_factory=list)
    hourly_rate: Optional[Decimal] = None
    current_load: int = 0  # 当前任务数
    
    def get_project_similarity(self, project_title: str) -> float:
        """
        计算与历史项目的相似度（简化实现）
        实际应查询员工的历史项目记录
        """
        # TODO: 接入 OMC 的员工历史数据
        return 0.5


# ─── 核心模型 ───────────────────────────────────────────────────────────────

class JobPosting(BaseModel):
    """
    职位/项目发布信息
    
    统一的数据模型，无论来源是哪个平台，最终都清洗为此格式。
    """
    id: str = Field(..., description="唯一ID（由平台+原始ID组合）")
    platform: PlatformEnum
    title: str = Field(..., description="职位/项目标题")
    description: str = Field(..., description="详细描述（纯文本）")
    
    budget: Optional[BudgetRange] = Field(None, description="预算范围")
    skills_required: List[str] = Field(default_factory=list, description="所需技能标签")
    
    posted_at: Optional[datetime] = Field(None, description="发布时间")
    deadline: Optional[datetime] = Field(None, description="投标截止/期望交付时间")
    
    url: str = Field(..., description="原始链接")
    client_info: Optional[ClientInfo] = Field(None, description="雇主信息")
    
    # 内部字段
    raw_html: Optional[str] = Field(None, description="原始HTML（调试/追溯用）")
    raw_data: Optional[Dict[str, Any]] = Field(None, description="原始结构化数据")
    match_score: Optional[float] = Field(None, description="匹配度评分（内部计算）")
    
    # 元数据
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        from_attributes = True


class TeamRecommendation(BaseModel):
    """推荐的AI员工组合"""
    employees: List[Employee]
    rationale: str = Field("", description="推荐理由")
    estimated_hours: int = Field(0, description="预估总工时")
    estimated_cost: Decimal = Field(Decimal("0"), description="预估总成本")


class MatchResult(BaseModel):
    """
    匹配结果
    
    一个职位与一个AI员工团队的匹配评估。
    """
    id: Optional[str] = None
    job: JobPosting
    recommended_team: TeamRecommendation
    
    # 评分
    match_score: float = Field(..., ge=0, le=100, description="综合匹配度 0-100")
    skill_score: float = Field(..., ge=0, le=1, description="技能匹配度")
    experience_score: float = Field(..., ge=0, le=1, description="经验匹配度")
    capacity_score: float = Field(..., ge=0, le=1, description="产能匹配度")
    budget_score: float = Field(..., ge=0, le=1, description="预算匹配度")
    
    confidence: MatchConfidence = Field(..., description="置信度")
    status: MatchStatus = Field(default=MatchStatus.PENDING)
    
    # 关联
    bid_proposal: Optional["BidProposal"] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    def is_high_confidence(self) -> bool:
        """是否为高置信度匹配"""
        return self.confidence == MatchConfidence.HIGH


class BidProposal(BaseModel):
    """
    投标方案
    
    AI生成的完整投标文档。
    """
    id: Optional[str] = None
    match_id: Optional[str] = None
    
    # 方案内容
    title: str = Field(..., description="方案标题")
    content: str = Field(..., description="完整Markdown文档")
    
    # 结构化字段（从 content 中解析，也可单独存储）
    summary: str = Field("", description="项目理解摘要")
    tech_stack: List[str] = Field(default_factory=list, description="推荐技术栈")
    milestones: List[Dict[str, Any]] = Field(default_factory=list, description="里程碑规划")
    pricing: Optional[BudgetRange] = None
    
    # 状态
    status: BidStatus = Field(default=BidStatus.DRAFT)
    platform: Optional[PlatformEnum] = None
    submitted_at: Optional[datetime] = None
    
    # 元数据
    generated_by: str = Field("langchain", description="生成引擎")
    template_used: Optional[str] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ScanStats(BaseModel):
    """扫描统计"""
    platform: PlatformEnum
    jobs_found: int = 0
    jobs_new: int = 0
    jobs_updated: int = 0
    errors: List[str] = Field(default_factory=list)
    duration_ms: int = 0
    scanned_at: datetime = Field(default_factory=datetime.utcnow)


class JobHubStats(BaseModel):
    """JobHub 模块整体统计"""
    status: str = "ok"
    module: str = "jobhub"
    version: str = "1.0.0"
    
    total_jobs: int = 0
    total_matches: int = 0
    total_bids: int = 0
    bids_won: int = 0
    
    last_scan_at: Optional[datetime] = None
    active_platforms: List[PlatformEnum] = Field(default_factory=list)

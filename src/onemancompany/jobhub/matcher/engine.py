"""
匹配引擎核心

实现四维评分算法：技能(40%) + 经验(30%) + 产能(20%) + 预算(10%)
"""

from datetime import datetime
from itertools import combinations
from typing import List, Optional

from loguru import logger

from ..models import (
    BudgetRange,
    Employee,
    JobPosting,
    MatchConfidence,
    MatchResult,
    MatchStatus,
    TeamRecommendation,
)
from .skills import extract_skills_from_text, normalize_skill


class MatchingEngine:
    """
    职位与AI员工团队的匹配引擎
    
    评分维度：
    - 技能匹配 (40%): 需求技能 vs 团队技能的 Jaccard 相似度
    - 经验匹配 (30%): 团队历史项目中相似类型的完成率
    - 产能匹配 (20%): 当前负载 + 预估工时
    - 预算匹配 (10%): 项目预算 vs 预估成本
    """
    
    def __init__(
        self,
        weights: Optional[dict] = None,
        min_score: float = 50.0,
    ):
        self.weights = weights or {
            "skills": 0.40,
            "experience": 0.30,
            "capacity": 0.20,
            "budget": 0.10,
        }
        self.min_score = min_score
        
        # 校验权重和为1
        total = sum(self.weights.values())
        if abs(total - 1.0) > 0.001:
            logger.warning("Matching weights don't sum to 1.0: {}", total)
    
    async def find_matches(
        self,
        jobs: List[JobPosting],
        employees: List[Employee],
        limit: int = 20,
    ) -> List[MatchResult]:
        """
        为一组职位找到最佳匹配
        
        Args:
            jobs: 职位列表
            employees: 可用AI员工列表
            limit: 返回最大数量
            
        Returns:
            按匹配度排序的 MatchResult 列表
        """
        results = []
        
        for job in jobs:
            # 提取职位技能（如果为空，从描述中解析）
            if not job.skills_required:
                job.skills_required = extract_skills_from_text(job.description)
            
            # 尝试不同的团队组合
            best_result = self._find_best_team(job, employees)
            if best_result and best_result.match_score >= self.min_score:
                results.append(best_result)
        
        # 按匹配度降序
        results.sort(key=lambda r: r.match_score, reverse=True)
        return results[:limit]
    
    def _find_best_team(
        self,
        job: JobPosting,
        employees: List[Employee],
    ) -> Optional[MatchResult]:
        """为一个职位找到最佳员工组合"""
        
        job_skills = set(job.skills_required)
        if not job_skills:
            logger.debug("Job {} has no skills, skipping match", job.id)
            return None
        
        # 策略：找技能覆盖最多的1-3人组合
        best_result = None
        best_score = 0.0
        
        # 单人和双人组合
        for team_size in [1, 2, 3]:
            if team_size > len(employees):
                continue
            
            for team_combo in combinations(employees, team_size):
                result = self._score_team(job, list(team_combo), job_skills)
                if result.match_score > best_score:
                    best_score = result.match_score
                    best_result = result
        
        return best_result
    
    def _score_team(
        self,
        job: JobPosting,
        team: List[Employee],
        job_skills: set,
    ) -> MatchResult:
        """为一个团队组合打分"""
        
        # ─── 1. 技能匹配 (40%) ───────────────────────────────
        team_skills = set()
        for emp in team:
            team_skills.update(emp.skills)
        
        if job_skills:
            skill_score = len(job_skills & team_skills) / len(job_skills)
        else:
            skill_score = 0.0
        
        # ─── 2. 经验匹配 (30%) ───────────────────────────────
        exp_scores = []
        for emp in team:
            # 简化：技能重合度作为经验代理指标
            emp_skill_match = len(job_skills & set(emp.skills)) / len(job_skills) if job_skills else 0
            # 负载惩罚：当前任务越多，经验分越低
            load_penalty = min(emp.current_load * 0.1, 0.5)
            exp_scores.append(max(0, emp_skill_match - load_penalty))
        
        experience_score = sum(exp_scores) / len(exp_scores) if exp_scores else 0
        
        # ─── 3. 产能匹配 (20%) ───────────────────────────────
        # 预估工时：基于技能数量 * 每个技能8小时
        estimated_hours_per_skill = 8
        estimated_hours = len(job_skills) * estimated_hours_per_skill * max(1, len(team) - 1) * 0.6
        estimated_hours = max(estimated_hours, 16)  # 最少2天
        
        # 产能可用性
        total_capacity = sum(max(0, 5 - emp.current_load) for emp in team)  # 假设每人最大5个任务
        capacity_score = min(total_capacity / max(len(team) * 3, 1), 1.0)
        
        # ─── 4. 预算匹配 (10%) ───────────────────────────────
        budget_score = 0.5  # 默认中等
        if job.budget and job.budget.max:
            # 预估成本 = 工时 * 时薪
            avg_hourly_rate = 200  # CNY/小时（简化）
            estimated_cost = estimated_hours * avg_hourly_rate * len(team)
            
            if estimated_cost <= job.budget.max:
                # 成本在预算内，越接近预算上限得分越高（但不能太高，否则没利润）
                ratio = estimated_cost / job.budget.max
                budget_score = 0.5 + 0.5 * min(ratio, 1.0)
            else:
                # 超出预算，线性降分
                ratio = job.budget.max / estimated_cost
                budget_score = 0.5 * ratio
        
        # ─── 加权总分 ─────────────────────────────────────────
        total_score = (
            skill_score * self.weights["skills"] +
            experience_score * self.weights["experience"] +
            capacity_score * self.weights["capacity"] +
            budget_score * self.weights["budget"]
        ) * 100
        
        # 置信度
        if total_score >= 80:
            confidence = MatchConfidence.HIGH
        elif total_score >= 60:
            confidence = MatchConfidence.MEDIUM
        else:
            confidence = MatchConfidence.LOW
        
        return MatchResult(
            job=job,
            recommended_team=TeamRecommendation(
                employees=team,
                rationale=f"技能覆盖 {len(job_skills & team_skills)}/{len(job_skills)}，"
                         f"预估 {estimated_hours} 小时",
                estimated_hours=int(estimated_hours),
                estimated_cost=estimated_hours * 200 * len(team),
            ),
            match_score=round(total_score, 1),
            skill_score=round(skill_score, 2),
            experience_score=round(experience_score, 2),
            capacity_score=round(capacity_score, 2),
            budget_score=round(budget_score, 2),
            confidence=confidence,
            status=MatchStatus.PENDING,
        )

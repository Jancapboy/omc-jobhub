"""
技能标签库

统一的技能词汇表，用于跨平台匹配。
"""

# 前端
FRONTEND_SKILLS = [
    "React", "Vue", "Angular", "Svelte",
    "HTML", "CSS", "JavaScript", "TypeScript",
    "Next.js", "Nuxt.js", "Tailwind CSS",
    "微信小程序", "uni-app", "Flutter", "React Native",
]

# 后端
BACKEND_SKILLS = [
    "Node.js", "Python", "Go", "Java", "Rust",
    "Django", "Flask", "FastAPI", "Spring Boot",
    "Express", "NestJS", "Gin",
]

# 数据库
DB_SKILLS = [
    "MySQL", "PostgreSQL", "MongoDB", "Redis",
    "Elasticsearch", "SQLite", "Oracle",
]

# AI/ML
AI_SKILLS = [
    "Python", "PyTorch", "TensorFlow", "LangChain",
    "大模型", "RAG", "机器学习", "深度学习",
    "OpenAI", "Claude", "Hugging Face",
]

# 设计
DESIGN_SKILLS = [
    "Figma", "Sketch", "Adobe XD", "Photoshop",
    "Illustrator", "UI设计", "UX设计", "交互设计",
    "品牌设计", "平面设计",
]

# DevOps / 运维
DEVOPS_SKILLS = [
    "Docker", "Kubernetes", "CI/CD", "Jenkins",
    "GitHub Actions", "Terraform", "AWS", "阿里云",
    "Linux", "Nginx", "Prometheus", "Grafana",
]

# 移动
MOBILE_SKILLS = [
    "iOS", "Android", "Swift", "Kotlin",
    "Flutter", "React Native", "uni-app",
]

# 爬虫
SCRAPER_SKILLS = [
    "Python", "Playwright", "Selenium", "Scrapy",
    "爬虫", "反爬", "数据抓取",
]

# 全部分类
SKILLS_LIBRARY = {
    "frontend": FRONTEND_SKILLS,
    "backend": BACKEND_SKILLS,
    "database": DB_SKILLS,
    "ai": AI_SKILLS,
    "design": DESIGN_SKILLS,
    "devops": DEVOPS_SKILLS,
    "mobile": MOBILE_SKILLS,
    "scraper": SCRAPER_SKILLS,
}

# 展平列表
ALL_SKILLS = []
for cat in SKILLS_LIBRARY.values():
    ALL_SKILLS.extend(cat)
ALL_SKILLS = sorted(set(ALL_SKILLS))


def normalize_skill(skill: str) -> str:
    """标准化技能名称"""
    skill = skill.strip()
    # 简单的大小写和空格处理
    for s in ALL_SKILLS:
        if skill.lower() == s.lower():
            return s
    return skill


def extract_skills_from_text(text: str) -> list[str]:
    """从文本中提取技能关键词"""
    found = []
    text_lower = text.lower()
    for skill in ALL_SKILLS:
        if skill.lower() in text_lower:
            found.append(skill)
    return found

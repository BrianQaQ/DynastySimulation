"""
配置文件：常量、随机种子、API密钥读取
"""

import os
import random

# -------- 随机种子 --------
RANDOM_SEED = 42

# -------- 王朝初始参数 --------
INITIAL_VALUES = {
    "population": 0.35,
    "agriculture": 0.40,
    "technology": 0.20,
    "economy": 0.35,
    "military": 0.35,
    "corruption": 0.08,
    "social_cohesion": 0.75,
    "trade_routes": 0.20,
}

# -------- 模拟参数 --------
TICK_YEARS = 1           # 每个tick代表多少年
MAX_YEARS = 800          # 最大模拟年数
EVENT_CHANCE = 0.05      # 每年触发事件的概率

# -------- 阶段名称 --------
PHASES = ["founding", "growth", "peak", "decline", "collapse"]

# -------- Claude API --------
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = "claude-sonnet-4-20250514"
AI_NARRATION_COOLDOWN = 30  # 最少间隔多少个tick调用一次AI（约30年）

# -------- 可视化 --------
DEFAULT_DYNASTY_NAME = "大夏"


def init_random():
    """初始化随机种子"""
    random.seed(RANDOM_SEED)

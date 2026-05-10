"""
随机事件系统：事件列表 + 触发逻辑
"""

import random
from config import PHASES


# 事件定义：(名称, 条件函数或None, delta变量字典)
# 条件函数接收 dynasty 对象，返回 bool
# delta 值按每年尺度设计，配合 EVENT_CHANCE=0.05
EVENT_LIST = [
    {
        "name": "大丰收",
        "condition": lambda d: d.agriculture > 0.5,
        "deltas": {"agriculture": 0.03, "population": 0.025},
    },
    {
        "name": "旱灾蝗灾",
        "condition": None,
        "deltas": {"agriculture": -0.06, "population": -0.03},
    },
    {
        "name": "技术革新",
        "condition": lambda d: d.technology > 0.4,
        "deltas": {"technology": 0.05, "economy": 0.025},
    },
    {
        "name": "腐败丑闻",
        "condition": lambda d: d.corruption > 0.4,
        "deltas": {"corruption": 0.05, "social_cohesion": -0.04},
    },
    {
        "name": "清廉改革",
        "condition": lambda d: d.social_cohesion > 0.5,
        "deltas": {"corruption": -0.04, "social_cohesion": 0.025},
    },
    {
        "name": "外族入侵",
        "condition": lambda d: d.military < 0.4,
        "deltas": {"military": -0.075, "economy": -0.05},
    },
    {
        "name": "开疆拓土",
        "condition": lambda d: d.military > 0.6,
        "deltas": {"trade_routes": 0.05, "economy": 0.04},
    },
    {
        "name": "黄河决堤",
        "condition": None,
        "deltas": {"agriculture": -0.06, "population": -0.04},
    },
    {
        "name": "丝路繁荣",
        "condition": lambda d: d.trade_routes > 0.5,
        "deltas": {"trade_routes": 0.06, "economy": 0.05},
    },
    {
        "name": "农民起义",
        "condition": lambda d: d.social_cohesion < 0.3,
        "deltas": {"social_cohesion": -0.05, "military": -0.04},
    },
    {
        "name": "名臣辅政",
        "condition": None,
        "deltas": {"corruption": -0.03, "social_cohesion": 0.04},
    },
    {
        "name": "外戚专权",
        "condition": lambda d: d.phase in ("peak", "decline"),
        "deltas": {"corruption": 0.06, "social_cohesion": -0.05},
    },
    {
        "name": "文化鼎盛",
        "condition": lambda d: d.economy > 0.6,
        "deltas": {"social_cohesion": 0.04, "trade_routes": 0.025},
    },
    {
        "name": "瘟疫流行",
        "condition": None,
        "deltas": {"population": -0.06, "economy": -0.04},
    },
]


def _clamp(value: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, value))


def trigger_event(dynasty) -> str:
    """
    尝试触发随机事件。
    从EVENT_LIST中筛选出满足条件的事件，随机选取一个执行delta更新。
    返回事件名称；若未有事件触发则返回空字符串。
    """
    # 筛选满足条件的事件
    candidates = []
    for ev in EVENT_LIST:
        cond = ev["condition"]
        if cond is None or cond(dynasty):
            candidates.append(ev)

    if not candidates:
        return ""

    chosen = random.choice(candidates)

    # 应用 delta 修改
    for var_name, delta in chosen["deltas"].items():
        current = getattr(dynasty, var_name)
        setattr(dynasty, var_name, _clamp(current + delta))

    return chosen["name"]

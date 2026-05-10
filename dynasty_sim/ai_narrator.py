"""
AI 叙事引擎：调用 Claude API 生成史书风格的叙述文字
"""

from config import ANTHROPIC_API_KEY, CLAUDE_MODEL

# 尝试导入 anthropic SDK，若不可用则标记降级
try:
    from anthropic import Anthropic

    _anthropic_available = True
except ImportError:
    _anthropic_available = False

_ANTHROPIC_CLIENT = None


def _get_client():
    """惰性初始化 Anthropic 客户端"""
    global _ANTHROPIC_CLIENT
    if not ANTHROPIC_API_KEY:
        return None
    if _ANTHROPIC_CLIENT is None:
        try:
            _ANTHROPIC_CLIENT = Anthropic(api_key=ANTHROPIC_API_KEY)
        except Exception:
            return None
    return _ANTHROPIC_CLIENT


def generate_narrative(dynasty, event_name: str = "") -> str:
    """
    根据当前王朝状态调用 Claude 生成一段叙事。
    event_name: 本轮触发的事件名称（若无可为空串）

    返回叙事文本；若API不可用则返回空串。
    """
    client = _get_client()
    if client is None:
        return ""

    event_str = event_name if event_name else "无"

    prompt = (
        f"当前年份：{dynasty.year}年，王朝阶段：{dynasty.phase}\n"
        f"本轮发生事件：{event_str}\n"
        f"当前状态：人口{dynasty.population:.2f}，农业{dynasty.agriculture:.2f}，"
        f"经济{dynasty.economy:.2f}，"
        f"腐败{dynasty.corruption:.2f}，凝聚力{dynasty.social_cohesion:.2f}，"
        f"军事{dynasty.military:.2f}\n"
        f"请用2-3句话描述本年的史书记载。"
    )

    try:
        response = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=300,
            system="你是一位古代史官，用简洁的文言风格（夹杂白话）描述王朝历史。",
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text.strip()
        return text
    except Exception as e:
        return f"[叙事引擎调用失败: {e}]"


def is_available() -> bool:
    """检查AI叙事是否可用"""
    return _anthropic_available and bool(ANTHROPIC_API_KEY)

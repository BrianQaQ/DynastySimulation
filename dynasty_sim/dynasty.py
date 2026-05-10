"""
王朝核心类：管理所有状态变量、阶段转换和每tick更新逻辑
"""

import random
from config import INITIAL_VALUES, PHASES, TICK_YEARS


class Dynasty:
    """模拟一个古代王朝的完整生命周期"""

    def __init__(self, name: str = "大夏"):
        self.name = name
        self.year = 0  # 建国元年第0年（首个tick后变为10年）
        self.phase = "founding"
        self._init_variables()

        # 历史记录
        self.history = {
            "years": [],
            "economy": [],
            "population": [],
            "corruption": [],
            "social_cohesion": [],
            "agriculture": [],
            "military": [],
            "technology": [],
            "trade_routes": [],
            "phase": [],
        }
        # 阶段转换记录
        self.phase_transitions = []  # [(year, from_phase, to_phase), ...]
        # 事件日志
        self.event_log = []  # [(year, event_name), ...]
        # AI叙事日志
        self.narrative_log = []  # [(year, text), ...]

        # 记录初始状态
        self._record_history()

    def _init_variables(self):
        """初始化所有状态变量（深拷贝，避免共享）"""
        for key, value in INITIAL_VALUES.items():
            setattr(self, key, value)

    def to_dict(self) -> dict:
        """序列化当前状态为字典"""
        return {
            "name": self.name,
            "year": self.year,
            "phase": self.phase,
            "variables": {key: getattr(self, key) for key in INITIAL_VALUES},
            "phase_transitions": self.phase_transitions,
            "event_log": self.event_log,
            "narrative_log": self.narrative_log,
        }

    @staticmethod
    def _clamp(value: float, lo: float = 0.0, hi: float = 1.0) -> float:
        """将数值限制在 [lo, hi] 范围内"""
        return max(lo, min(hi, value))

    def _record_history(self):
        """记录当前tick的所有变量到历史"""
        self.history["years"].append(self.year)
        self.history["economy"].append(self.economy)
        self.history["population"].append(self.population)
        self.history["corruption"].append(self.corruption)
        self.history["social_cohesion"].append(self.social_cohesion)
        self.history["agriculture"].append(self.agriculture)
        self.history["military"].append(self.military)
        self.history["technology"].append(self.technology)
        self.history["trade_routes"].append(self.trade_routes)
        self.history["phase"].append(self.phase)

    def update_variables(self):
        """
        每tick更新所有变量。
        每个变量都有专属的阶段乘数，作用于整条delta：
        - 衰退型变量（人口/农业）：晚期乘数 > 1.0，加速衰退
        - 停滞型变量（技术/贸易）：晚期乘数 < 1.0，增长放缓
        以此形成真实的兴衰曲线。
        """
        p = self.phase

        # ---- 各变量专属阶段乘数 ----
        pop_mult        = {"founding": 0.6, "growth": 0.8, "peak": 1.0, "decline": 1.5, "collapse": 2.5}
        ag_mult         = {"founding": 0.6, "growth": 0.8, "peak": 1.0, "decline": 1.8, "collapse": 3.0}
        tech_mult       = {"founding": 0.8, "growth": 0.9, "peak": 1.0, "decline": 0.7, "collapse": 0.3}
        corruption_mult = {"founding": 1.0, "growth": 1.0, "peak": 1.0, "decline": 1.8, "collapse": 3.0}
        cohesion_mult   = {"founding": 1.0, "growth": 1.0, "peak": 1.0, "decline": 1.2, "collapse": 1.8}
        trade_mult      = {"founding": 0.7, "growth": 0.9, "peak": 1.0, "decline": 0.7, "collapse": 0.4}

        # ---- 人口——高腐败时加速减少，晚期加速衰退，含承载上限 ----
        raw = (self.agriculture * 0.015) - (self.corruption * 0.01) + random.uniform(-0.002, 0.004)
        if p in ("decline", "collapse"):
            raw -= 0.01  # 衰退/崩溃期人口加速流失
        # 承载上限：人口越高增长越慢，崩溃时人口越高损失越快
        cap = (1.0 - self.population) if raw >= 0 else self.population
        self.population += raw * pop_mult.get(p, 1.0) * cap

        # ---- 农业——高腐败抵消技术红利，晚期产出骤降 ----
        raw = (self.technology * 0.012) + (self.trade_routes * 0.006) - (self.corruption * 0.018)
        if p in ("decline", "collapse"):
            raw -= 0.004  # 衰退/崩溃期农业加速衰减
        self.agriculture += raw * ag_mult.get(p, 1.0)

        # ---- 技术：晚期积累速度骤降 ----
        raw = (self.trade_routes * 0.004) + 0.002
        self.technology += raw * tech_mult.get(p, 1.0)

        # ---- 经济：综合公式（底值下调，提高腐败权重以反映衰退） ----
        self.economy = (
            0.07
            + (self.agriculture * 0.25)
            + (self.technology * 0.20)
            + (self.trade_routes * 0.10)
            + (self.population * 0.20)
            - (self.corruption * 0.20)
        )

        # ---- 军事：基线增长 + 自然波动，被腐败和衰退侵蚀 ----
        self.military += 0.003 + random.uniform(-0.006, 0.006) - (self.corruption * 0.004)
        if p in ("decline", "collapse"):
            self.military -= 0.003

        # ---- 腐败：随阶段加速 ----
        self.corruption += (0.004 - self.social_cohesion * 0.002) * corruption_mult.get(p, 1.0)

        # ---- 凝聚力：被腐败侵蚀，晚期加速崩溃 ----
        self.social_cohesion -= ((self.corruption * 0.01) + random.uniform(-0.003, 0.003)) * cohesion_mult.get(p, 1.0)

        # ---- 贸易路线：受军事/经济正反馈、腐败负反馈 ----
        raw = (self.military * 0.005) + (self.economy * 0.004) - (self.corruption * 0.01) + random.uniform(-0.003, 0.003)
        self.trade_routes += raw * trade_mult.get(p, 1.0)

        # Clamp 所有变量到 [0, 1]
        for key in INITIAL_VALUES:
            setattr(self, key, self._clamp(getattr(self, key)))

    def check_phase_transition(self) -> tuple:
        """
        检查并执行阶段转换
        返回: (transitions: bool, old_phase: str, new_phase: str)
        """
        old_phase = self.phase
        phase_map = {
            "founding": self._check_founding_to_growth,
            "growth": self._check_growth_to_peak,
            "peak": self._check_peak_to_decline,
            "decline": self._check_decline_to_collapse,
        }

        check_fn = phase_map.get(self.phase)
        if check_fn and check_fn():
            new_phase = self._next_phase(self.phase)
            self.phase = new_phase
            self.phase_transitions.append((self.year, old_phase, new_phase))
            return True, old_phase, new_phase
        return False, old_phase, old_phase

    def _check_founding_to_growth(self) -> bool:
        return self.economy > 0.32 and self.population > 0.37

    def _check_growth_to_peak(self) -> bool:
        return self.economy > 0.42 and self.population > 0.42 and self.agriculture > 0.42

    def _check_peak_to_decline(self) -> bool:
        return (
            self.corruption > 0.45
            or self.social_cohesion < 0.28
            or self.military < 0.15
        )

    def _check_decline_to_collapse(self) -> bool:
        return self.economy < 0.18 or (
            self.corruption > 0.80 and self.social_cohesion < 0.12
        )

    @staticmethod
    def _next_phase(current: str) -> str:
        idx = PHASES.index(current)
        return PHASES[idx + 1] if idx + 1 < len(PHASES) else current

    @property
    def is_collapsed(self) -> bool:
        return self.phase == "collapse"

    def tick(self):
        """推进一个tick"""
        self.year += TICK_YEARS
        self.update_variables()
        transitioned, old_p, new_p = self.check_phase_transition()
        self._record_history()
        return transitioned, old_p, new_p

    def print_status(self):
        """打印当前tick的简要状态"""
        print(
            f"  [tick] 第{self.year:>3d}年 | "
            f"阶段: {self.phase:<8} | "
            f"经济: {self.economy:.3f} | "
            f"人口: {self.population:.3f} | "
            f"腐败: {self.corruption:.3f} | "
            f"凝聚力: {self.social_cohesion:.3f}"
        )

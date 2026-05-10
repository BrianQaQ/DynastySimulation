"""
可视化模块：绘制王朝兴衰多折线图和各阶段经济柱状图
"""

import warnings
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import matplotlib.font_manager as fm

# 抑制 matplotlib 的字体回退警告
warnings.filterwarnings("ignore", message="Glyph.*missing from font")


# 变量→显示颜色映射
LINE_CONFIG = {
    "economy": {"color": "#E74C3C", "label": "经济"},
    "population": {"color": "#3498DB", "label": "人口"},
    "corruption": {"color": "#F39C12", "label": "腐败"},
    "social_cohesion": {"color": "#2ECC71", "label": "凝聚力"},
    "agriculture": {"color": "#8B4513", "label": "农业"},
    "military": {"color": "#9B59B6", "label": "军事"},
}


# 全局缓存：设置好的中文字体名
_CHINESE_FONT_NAME = None


def _setup_chinese_font():
    """查找系统中可用的中文字体，返回字体名称"""
    global _CHINESE_FONT_NAME
    if _CHINESE_FONT_NAME is not None:
        return _CHINESE_FONT_NAME

    # 强制重建字体缓存
    try:
        fm._load_fontmanager(try_read_cache=False)
    except Exception:
        pass

    candidates = [
        "SimHei", "Microsoft YaHei", "Noto Sans SC",
        "STSong", "SimSun", "FangSong", "KaiTi",
    ]
    available = {f.name for f in fm.fontManager.ttflist}
    for name in candidates:
        if name in available:
            _CHINESE_FONT_NAME = name
            return name
    return None


def _try_set_style():
    """尝试设置图表风格，若不支持则优雅降级"""
    for style in ["seaborn-v0_8-darkgrid", "seaborn-darkgrid", "ggplot", "default"]:
        try:
            plt.style.use(style)
            return
        except Exception:
            continue


def _apply_font_after_style():
    """
    在 style 设置之后强制应用中文字体。
    plt.style.use() 会重置 rcParams，所以必须在之后调用。
    使用直接设置 font.family 的方式，比 font.sans-serif 更可靠。
    """
    font_name = _setup_chinese_font()
    if font_name:
        plt.rcParams.update({
            "font.family": font_name,
            "axes.unicode_minus": False,
        })
    return font_name


def plot(dynasty, save_path: str = ""):
    """
    绘制王朝兴衰图表：
    图1：多变量折线图（含阶段标注和事件标记）
    图2：各阶段平均经济柱状图
    """
    _try_set_style()
    _apply_font_after_style()
    history = dynasty.history
    years = np.array(history["years"])

    # ---- 图1：主折线图 ----
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), gridspec_kw={"height_ratios": [2, 1]})

    # 绘制每条曲线
    for var_name, cfg in LINE_CONFIG.items():
        ax1.plot(years, history[var_name], color=cfg["color"], label=cfg["label"], linewidth=1.8)

    # 标注阶段转换（垂直虚线）
    for trans_year, from_p, to_p in dynasty.phase_transitions:
        idx = years.tolist().index(trans_year) if trans_year in years else -1
        if idx >= 0:
            ax1.axvline(x=trans_year, color="gray", linestyle="--", alpha=0.7, linewidth=1.2)
            ax1.text(
                trans_year + 5,
                0.95,
                f"->{to_p}",
                rotation=90,
                fontsize=9,
                color="dimgray",
                va="top",
            )

    # 标记随机事件年份
    event_years = [ev[0] for ev in dynasty.event_log]
    event_values = []
    for ey in event_years:
        if ey in years:
            idx = years.tolist().index(ey)
            event_values.append(history["economy"][idx])
        else:
            event_values.append(0.5)

    if event_years:
        ax1.scatter(
            event_years,
            event_values,
            color="black",
            s=30,
            zorder=5,
            marker="o",
            alpha=0.6,
            label="历史事件",
        )

    ax1.set_ylim(-0.05, 1.05)
    ax1.set_xlabel("年份", fontsize=11)
    ax1.set_ylabel("变量值 (0~1)", fontsize=11)
    ax1.set_title(
        f"「{dynasty.name}」兴衰史 "
        f"（建国{dynasty.history['years'][0]}年 ~ "
        f"灭亡{dynasty.history['years'][-1]}年，"
        f"共{dynasty.history['years'][-1]}年）",
        fontsize=13,
        fontweight="bold",
    )
    ax1.legend(loc="upper left", fontsize=9, ncol=2)
    ax1.grid(True, alpha=0.3)
    ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1f"))

    # ---- 图2：各阶段平均经济柱状图 ----
    phase_data = {}
    for i in range(len(history["years"])):
        ph = history["phase"][i]
        if ph not in phase_data:
            phase_data[ph] = []
        phase_data[ph].append(history["economy"][i])

    phases_order = ["founding", "growth", "peak", "decline", "collapse"]
    phase_labels = {
        "founding": "建立期",
        "growth": "发展期",
        "peak": "鼎盛期",
        "decline": "衰落期",
        "collapse": "崩溃期",
    }
    means = []
    labels = []
    colors = []
    palette = {"founding": "#3498DB", "growth": "#2ECC71", "peak": "#E74C3C",
               "decline": "#F39C12", "collapse": "#7F8C8D"}

    for ph in phases_order:
        if ph in phase_data and phase_data[ph]:
            means.append(np.mean(phase_data[ph]))
            labels.append(phase_labels.get(ph, ph))
            colors.append(palette.get(ph, "#999999"))

    bar_positions = np.arange(len(means))
    ax2.bar(bar_positions, means, color=colors, alpha=0.85, edgecolor="white", linewidth=1.2)
    ax2.set_xticks(bar_positions)
    ax2.set_xticklabels(labels, fontsize=10)
    ax2.set_ylabel("平均经济值", fontsize=11)
    ax2.set_title("各阶段平均经济生产力对比", fontsize=12)
    ax2.set_ylim(0, 1.0)
    ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.1f"))
    ax2.grid(True, alpha=0.3, axis="y")

    # 在柱状图上方标出数值
    for i, v in enumerate(means):
        ax2.text(i, v + 0.02, f"{v:.3f}", ha="center", fontsize=9, fontweight="bold")

    plt.tight_layout()

    # 保存或展示
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"\n[图表] 已保存至: {save_path}")
    else:
        plt.show()

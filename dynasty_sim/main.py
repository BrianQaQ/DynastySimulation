#!/usr/bin/env python3
"""
古代王朝兴衰模拟器 —— 主入口

运行方式：
    python main.py

若配置了 ANTHROPIC_API_KEY 环境变量，将启用AI叙事（Claude Sonnet）；
否则叙事功能将优雅跳过，不影响模拟主流程。
"""

import sys
import os

# Windows GBK 终端兼容
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]

# 确保可找到同目录模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import init_random, DEFAULT_DYNASTY_NAME, MAX_YEARS, AI_NARRATION_COOLDOWN, EVENT_CHANCE
from dynasty import Dynasty
from events import trigger_event
from ai_narrator import generate_narrative, is_available
from visualizer import plot


def print_separator(title: str = ""):
    width = 60
    if title:
        title = f" {title} "
        side = "=" * ((width - len(title)) // 2)
        print(f"\n{side}{title}{side}")
    else:
        print("=" * width)


def main():
    # 初始化随机种子
    init_random()

    # 读取王朝名称（可通过命令行参数指定）
    dynasty_name = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DYNASTY_NAME

    print_separator(f"「{dynasty_name}」王朝建立")
    print(f"模拟最大时长: {MAX_YEARS}年 (每tick=1年)")
    if is_available():
        print("AI叙事引擎: 已启用 ✓")
    else:
        print("AI叙事引擎: 未启用（设置 ANTHROPIC_API_KEY 可开启）")
    print_separator()

    # 实例化王朝
    dynasty = Dynasty(name=dynasty_name)

    # AI叙事冷却计数器
    narrator_cooldown = 0

    # ======== 主模拟循环 ========
    while dynasty.year < MAX_YEARS and not dynasty.is_collapsed:
        # 1) 推进tick → 更新变量 + 阶段转换
        transitioned, old_phase, new_phase = dynasty.tick()

        # 2) 打印简要状态
        dynasty.print_status()

        # 3) 随机触发事件
        event_name = ""
        if __import__("random").random() < EVENT_CHANCE:
            event_name = trigger_event(dynasty)
            if event_name:
                dynasty.event_log.append((dynasty.year, event_name))
                print(f"        [事件] {event_name}")

        # 4) 触发AI叙事（有事件或阶段转换时，且冷却期已过）
        should_narrate = (event_name or transitioned) and narrator_cooldown <= 0
        if should_narrate:
            narrative = generate_narrative(dynasty, event_name)
            if narrative:
                dynasty.narrative_log.append((dynasty.year, narrative))
                print(f"        [史载] {narrative}")
            narrator_cooldown = AI_NARRATION_COOLDOWN
        else:
            narrator_cooldown -= 1

        # 5) 阶段转换提示
        if transitioned:
            print(f"        [转变] {old_phase} -> {new_phase}")

        print()  # 空行分隔

    # ======== 模拟结束 ========
    print_separator("模拟结束")
    end_year = dynasty.year
    end_phase = dynasty.phase

    print(f"王朝: {dynasty.name}")
    print(f"持续时间: {end_year}年")
    print(f"最终阶段: {end_phase}")
    print(f"最终经济值: {dynasty.economy:.4f}")
    print(f"最终人口: {dynasty.population:.4f}")
    print(f"最终腐败: {dynasty.corruption:.4f}")

    # 打印完整事件日志
    if dynasty.event_log:
        print_separator("历史事件年表")
        for eyear, ename in dynasty.event_log:
            print(f"  第{eyear}年: {ename}")

    # 打印AI叙事日志
    if dynasty.narrative_log:
        print_separator("史书记载")
        for nyear, ntext in dynasty.narrative_log:
            print(f"  第{nyear}年: {ntext}")

    # 生成图表
    print_separator("生成图表")
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               f"{dynasty.name}_兴衰史.png")
    plot(dynasty, save_path=output_path)

    print("\n模拟完成。")


if __name__ == "__main__":
    main()

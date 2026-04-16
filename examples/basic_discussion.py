#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基本讨论示例
演示如何使用 MBTI agents 进行简单的圆桌讨论
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.agents.agent_factory import AgentFactory, DiscussionManager


async def basic_discussion_example():
    """基本讨论示例"""

    print("=== MBTI 圆桌讨论示例 ===\n")

    # 创建 agent 工厂
    factory = AgentFactory()

    # 选择几个代表性的 MBTI 类型进行讨论
    participants = ['INTJ', 'ENFP', 'ISTJ', 'ESFP']

    print(f"参与者: {', '.join(participants)}")
    print("正在创建 agents...\n")

    # 创建 agents
    agents = factory.create_all_agents(participants)

    print("Agents 创建成功！")
    for agent in agents:
        info = agent.get_info()
        print(f"  - {info['mbti_type']}: {info['personality_name']} ({info['group']})")

    # 创建讨论管理器
    manager = DiscussionManager(factory)

    # 开始讨论
    topic = "远程办公对未来工作方式的影响"
    print(f"\n讨论主题: {topic}\n")
    print("开始讨论...\n")
    print("=" * 60)

    # 运行讨论
    history = await manager.start_discussion(
        topic=topic,
        participants=participants,
        rounds=2,
        shuffle_order=False
    )

    # 显示讨论结果
    print("\n" + "=" * 60)
    print("\n讨论内容:\n")

    for item in history:
        if item['speaker'] != 'Moderator':
            speaker = f"{item['speaker']} ({item['mbti_type']})"
            print(f"[{speaker}] 第{item['round']}轮:")
            print(f"{item['message']}\n")

    # 显示统计信息
    summary = manager.get_discussion_summary()
    print("=" * 60)
    print("\n讨论统计:")
    print(f"总消息数: {summary['total_messages']}")
    print(f"讨论轮数: {summary['rounds']}")
    print(f"参与人数: {len(summary['participants'])}")


async def single_agent_example():
    """单个 agent 对话示例"""

    print("=== 单个 Agent 对话示例 ===\n")

    # 创建 agent 工厂
    factory = AgentFactory()

    # 创建一个 INTJ agent
    agent = factory.create_agent('INTJ')

    info = agent.get_info()
    print(f"创建的 Agent: {info['mbti_type']} - {info['personality_name']}")
    print(f"描述: {info['description']}\n")

    # 与 agent 对话
    questions = [
        "对于工作与生活的平衡，你有什么建议？",
        "你如何看待人工智能的发展？",
        "你认为团队合作中最重要的品质是什么？"
    ]

    for question in questions:
        print(f"问题: {question}")
        response = await factory.agent_chat('INTJ', question)
        print(f"回答: {response}\n")
        print("-" * 60)


if __name__ == '__main__':
    print("选择示例:")
    print("1. 圆桌讨论示例")
    print("2. 单个 Agent 对话示例")

    choice = input("\n请输入选择 (1/2): ").strip()

    if choice == '1':
        asyncio.run(basic_discussion_example())
    elif choice == '2':
        asyncio.run(single_agent_example())
    else:
        print("无效选择")

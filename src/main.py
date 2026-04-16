#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主入口文件
提供命令行接口来运行 MBTI agents 圆桌讨论
"""

import asyncio
import argparse
import sys
from pathlib import Path
from typing import List, Optional

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.agents.agent_factory import AgentFactory, DiscussionManager
from src.config import get_config
from src.utils.helpers import (
    validate_mbti_types,
    get_timestamp,
    ensure_directory,
    save_json
)
from src.mbti.personalities import get_all_mbti_types, get_mbti_groups


def parse_arguments():
    """
    解析命令行参数

    Returns:
        解析后的参数
    """
    parser = argparse.ArgumentParser(
        description='MBTI 多 Agent 圆桌讨论沙盘'
    )

    parser.add_argument(
        '--topic',
        type=str,
        default='人工智能的未来发展',
        help='讨论主题'
    )

    parser.add_argument(
        '--participants',
        type=str,
        nargs='+',
        choices=get_all_mbti_types(),
        help='参与讨论的 MBTI 类型（默认全部）'
    )

    parser.add_argument(
        '--rounds',
        type=int,
        default=3,
        help='讨论轮数（默认：3）'
    )

    parser.add_argument(
        '--shuffle',
        action='store_true',
        help='随机打乱发言顺序'
    )

    parser.add_argument(
        '--output',
        type=str,
        help='输出文件路径（JSON 格式）'
    )

    parser.add_argument(
        '--export',
        type=str,
        choices=['txt', 'json'],
        default='txt',
        help='导出格式（默认：txt）'
    )

    parser.add_argument(
        '--list-groups',
        action='store_true',
        help='列出所有 MBTI 组'
    )

    parser.add_argument(
        '--list-types',
        action='store_true',
        help='列出所有 MBTI 类型'
    )

    parser.add_argument(
        '--config',
        type=str,
        help='自定义配置文件路径'
    )

    return parser.parse_args()


def list_mbti_groups():
    """列出所有 MBTI 组"""
    groups = get_mbti_groups()

    print("\n=== MBTI 人格分组 ===\n")
    for group_name, mbti_types in groups.items():
        print(f"{group_name}:")
        for mbti_type in mbti_types:
            print(f"  - {mbti_type}")
        print()


def list_mbti_types():
    """列出所有 MBTI 类型"""
    from agents.mbti.personalities import get_all_personalities

    personalities = get_all_personalities()

    print("\n=== MBTI 人格类型 ===\n")
    for mbti_type, info in personalities.items():
        print(f"{mbti_type} - {info['name']}")
        print(f"  组别: {info['group']}")
        print(f"  描述: {info['description']}")
        print()


async def run_discussion(
    topic: str,
    participants: List[str],
    rounds: int,
    shuffle_order: bool,
    output_path: Optional[str] = None,
    export_format: str = 'txt'
):
    """
    运行圆桌讨论

    Args:
        topic: 讨论主题
        participants: 参与者列表
        rounds: 讨论轮数
        shuffle_order: 是否打乱顺序
        output_path: 输出文件路径
        export_format: 导出格式
    """
    print(f"\n=== MBTI 圆桌讨论 ===")
    print(f"主题: {topic}")
    print(f"参与者: {', '.join(participants)}")
    print(f"轮数: {rounds}")
    print(f"随机顺序: {'是' if shuffle_order else '否'}")
    print(f"\n开始讨论...\n")

    # 创建 agent 工厂和讨论管理器
    agent_factory = AgentFactory()
    discussion_manager = DiscussionManager(agent_factory)

    try:
        # 运行讨论
        history = await discussion_manager.start_discussion(
            topic=topic,
            participants=participants,
            rounds=rounds,
            shuffle_order=shuffle_order
        )

        # 打印讨论内容
        print("\n=== 讨论内容 ===\n")
        for item in history:
            speaker = item['speaker']
            if item['mbti_type']:
                speaker += f" ({item['mbti_type']})"
            print(f"[{speaker}] 第{item['round']}轮:")
            print(f"{item['message']}\n")

        # 获取摘要
        summary = discussion_manager.get_discussion_summary()
        print("\n=== 讨论摘要 ===")
        print(f"总消息数: {summary['total_messages']}")
        print(f"讨论轮数: {summary['rounds']}")
        print(f"参与人数: {len(summary['participants'])}")

        for mbti_type, info in summary['participants'].items():
            print(f"  {mbti_type} ({info['name']}): {info['message_count']} 条消息")

        # 导出结果
        if output_path:
            output_dir = Path(output_path).parent
            ensure_directory(output_dir)

            content = discussion_manager.export_discussion(export_format)

            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)

            print(f"\n讨论记录已保存到: {output_path}")

        # 自动保存到 outputs 目录
        timestamp = get_timestamp()
        output_dir = Path(__file__).parent.parent / "outputs"
        ensure_directory(output_dir)

        json_output = output_dir / f"discussion_{timestamp}.json"
        save_json(history, json_output)
        print(f"JSON 记录已保存到: {json_output}")

    except Exception as e:
        print(f"\n讨论过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


def main():
    """主函数"""
    args = parse_arguments()

    # 处理配置文件
    if args.config:
        get_config(args.config)

    # 处理列表命令
    if args.list_groups:
        list_mbti_groups()
        return

    if args.list_types:
        list_mbti_types()
        return

    # 确定参与者
    participants = args.participants if args.participants else get_all_mbti_types()
    participants = validate_mbti_types(participants)

    if not participants:
        print("错误: 没有有效的参与者")
        return

    # 运行讨论
    asyncio.run(run_discussion(
        topic=args.topic,
        participants=participants,
        rounds=args.rounds,
        shuffle_order=args.shuffle,
        output_path=args.output,
        export_format=args.export,
    ))


if __name__ == '__main__':
    main()

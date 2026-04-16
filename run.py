#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目启动脚本
用于方便启动项目
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 加载 .env 文件（优先于命令行参数）
from dotenv import load_dotenv
load_dotenv()

import argparse


def main():
    parser = argparse.ArgumentParser(description='MBTI Agents Sandbox 启动器')
    parser.add_argument(
        'mode',
        choices=['web', 'cli'],
        help='运行模式: web（Web界面）或 cli（命令行）'
    )
    parser.add_argument(
        '--host',
        default='0.0.0.0',
        help='Web 服务器主机地址（仅 web 模式）'
    )
    parser.add_argument(
        '--port',
        type=int,
        default=5522,
        help='Web 服务器端口（仅 web 模式）'
    )
    parser.add_argument(
        '--debug',
        action='store_true',
        help='启用调试模式'
    )

    args = parser.parse_args()

    if args.mode == 'web':
        # 启动 Web 服务器
        from src.server import get_server
        server = get_server()
        server.run(host=args.host, port=args.port, debug=args.debug)
    else:
        # 启动命令行模式
        from src.main import main as cli_main
        # 解析剩余参数传递给 CLI
        cli_args = sys.argv[2:]  # 跳过 'run.py' 和 'cli'
        sys.argv = ['cli'] + cli_args
        cli_main()


if __name__ == '__main__':
    main()

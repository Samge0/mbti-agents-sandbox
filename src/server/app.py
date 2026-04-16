#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web 服务器模块
提供 Web 界面和 API 服务
"""

import asyncio
import json
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO

from ..agents.agent_factory import AgentFactory, DiscussionManager
from ..config import get_config
from ..utils.helpers import save_json, get_timestamp, ensure_directory


class WebServer:
    """
    Web 服务器类
    管理 Flask 应用和 WebSocket 连接
    """

    def __init__(self):
        """初始化 Web 服务器"""
        self.config = get_config()
        self.web_config = self.config.get_web_config()

        # 创建 Flask 应用
        self.app = Flask(
            __name__,
            template_folder=str(Path(__file__).parent.parent.parent / "web" / "templates"),
            static_folder=str(Path(__file__).parent.parent.parent / "web" / "static")
        )
        self.app.config['SECRET_KEY'] = 'mbti-agents-secret-key'

        # 配置 CORS
        cors_origins = self.web_config.get('cors_origins', ['*'])
        CORS(self.app, resources={r"/*": {"origins": cors_origins}})

        # 配置 WebSocket（使用 threading）
        socketio_config = self.web_config.get('websocket', {})
        self.socketio = SocketIO(
            self.app,
            cors_allowed_origins=socketio_config.get('cors_allowed_origins', '*'),
            async_mode='threading',
            logger=False,
            engineio_logger=False
        )

        # 创建 Agent 工厂和讨论管理器
        self.agent_factory = AgentFactory()
        self.discussion_manager = DiscussionManager(self.agent_factory)

        # 讨论状态
        self.is_running = False
        self.current_task = None

        # 注册路由
        self._register_routes()
        self._register_socket_events()

    def _register_routes(self):
        """注册 HTTP 路由"""

        @self.app.route('/')
        def index():
            """主页"""
            return render_template('index.html')

        @self.app.route('/api/health', methods=['GET'])
        def health_check():
            """健康检查"""
            return jsonify({
                'status': 'healthy',
                'timestamp': datetime.now().isoformat()
            })

        @self.app.route('/api/mbti_types', methods=['GET'])
        def get_mbti_types():
            """获取所有 MBTI 类型"""
            from ..mbti.personalities import get_all_personalities, get_mbti_groups

            personalities = get_all_personalities()
            groups = get_mbti_groups()

            return jsonify({
                'personalities': personalities,
                'groups': groups
            })

        @self.app.route('/api/agents', methods=['GET'])
        def get_agents():
            """获取已创建的 agents"""
            agents = self.agent_factory.get_all_agents()
            agent_info = [agent.get_info() for agent in agents]

            return jsonify({
                'agents': agent_info,
                'count': len(agent_info)
            })

        @self.app.route('/api/create_agents', methods=['POST'])
        def create_agents():
            """创建 agents"""
            data = request.get_json()
            mbti_types = data.get('mbti_types', [])
            custom_prompt = data.get('custom_prompt')

            try:
                agents = self.agent_factory.create_all_agents(mbti_types, custom_prompt)
                agent_info = [agent.get_info() for agent in agents]

                return jsonify({
                    'success': True,
                    'agents': agent_info,
                    'count': len(agent_info)
                })
            except Exception as e:
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 400

        @self.app.route('/api/start_discussion', methods=['POST'])
        def start_discussion():
            """开始讨论"""
            if self.is_running:
                return jsonify({
                    'success': False,
                    'error': 'Discussion already running'
                }), 400

            data = request.get_json()
            topic = data.get('topic', '')
            participants = data.get('participants', [])
            rounds = data.get('rounds', 3)
            shuffle_order = data.get('shuffle_order', False)

            if not topic:
                return jsonify({
                    'success': False,
                    'error': 'Topic is required'
                }), 400

            if not participants:
                return jsonify({
                    'success': False,
                    'error': 'At least one participant is required'
                }), 400

            # 在后台线程中运行讨论
            self._run_discussion_async(topic, participants, rounds, shuffle_order)

            return jsonify({
                'success': True,
                'message': 'Discussion started',
                'topic': topic,
                'participants': participants,
                'rounds': rounds
            })

        @self.app.route('/api/stop_discussion', methods=['POST'])
        def stop_discussion():
            """停止讨论"""
            if not self.is_running:
                return jsonify({
                    'success': False,
                    'error': 'No discussion running'
                }), 400

            self.is_running = False

            return jsonify({
                'success': True,
                'message': 'Discussion stopped'
            })

        @self.app.route('/api/discussion_history', methods=['GET'])
        def get_discussion_history():
            """获取讨论历史"""
            history = self.discussion_manager.discussion_history

            return jsonify({
                'history': history,
                'count': len(history)
            })

        @self.app.route('/api/discussion_summary', methods=['GET'])
        def get_discussion_summary():
            """获取讨论摘要"""
            summary = self.discussion_manager.get_discussion_summary()

            return jsonify(summary)

        @self.app.route('/api/export_discussion', methods=['POST'])
        def export_discussion():
            """导出讨论"""
            data = request.get_json()
            format_type = data.get('format', 'txt')

            try:
                content = self.discussion_manager.export_discussion(format_type)

                # 保存到文件
                output_dir = Path(__file__).parent.parent.parent / "outputs"
                ensure_directory(output_dir)

                timestamp = get_timestamp()
                if format_type == 'json':
                    filename = output_dir / f"discussion_{timestamp}.json"
                else:
                    filename = output_dir / f"discussion_{timestamp}.txt"

                if format_type == 'json':
                    save_json(json.loads(content), filename)
                else:
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(content)

                return jsonify({
                    'success': True,
                    'filename': str(filename),
                    'content': content
                })
            except Exception as e:
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 400

    def _register_socket_events(self):
        """注册 WebSocket 事件"""

        @self.socketio.on('connect')
        def handle_connect():
            """处理客户端连接"""
            print(f"Client connected: {request.sid}")

        @self.socketio.on('disconnect')
        def handle_disconnect():
            """处理客户端断开"""
            print(f"Client disconnected: {request.sid}")

    def _run_discussion_async(
        self,
        topic: str,
        participants: List[str],
        rounds: int,
        shuffle_order: bool
    ):
        """
        在后台线程中运行讨论

        Args:
            topic: 讨论主题
            participants: 参与者列表
            rounds: 讨论轮数
            shuffle_order: 是否打乱顺序
        """

        def run_discussion():
            """运行讨论的同步函数"""
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            try:
                self.is_running = True

                # 定义消息回调函数，实时推送到前端
                def message_callback(message_data):
                    """实时推送新消息到前端"""
                    if self.is_running:
                        self.socketio.emit('discussion_update', message_data)

                # 运行讨论，传入回调函数
                history = loop.run_until_complete(
                    self.discussion_manager.start_discussion(
                        topic, participants, rounds, shuffle_order, message_callback
                    )
                )

                # 发送完成消息
                if self.is_running:
                    self.socketio.emit('discussion_complete', {
                        'topic': topic,
                        'rounds': rounds,
                        'total_messages': len(history)
                    })

            except Exception as e:
                print(f"Discussion error: {e}")
                self.socketio.emit('discussion_error', {
                    'message': str(e)
                })
            finally:
                self.is_running = False
                loop.close()

        # 在后台线程中运行
        thread = threading.Thread(target=run_discussion)
        thread.daemon = True
        thread.start()

    def emit_discussion_update(self, message_data: Dict[str, Any]):
        """
        发送讨论更新到客户端

        Args:
            message_data: 消息数据
        """
        self.socketio.emit('discussion_update', message_data)

    def run(self, host: Optional[str] = None, port: Optional[int] = None, debug: bool = False):
        """
        运行 Web 服务器

        Args:
            host: 主机地址
            port: 端口号
            debug: 调试模式
        """
        if host is None:
            host = self.web_config.get('host', '0.0.0.0')
        if port is None:
            port = self.web_config.get('port', 5522)

        print(f"Starting MBTI Agents Sandbox server...")
        print(f"Server running at http://{host}:{port}")
        print("Press Ctrl+C to stop the server\n")

        try:
            self.socketio.run(
                self.app,
                host=host,
                port=port,
                debug=debug,
                allow_unsafe_werkzeug=True
            )
        except KeyboardInterrupt:
            print("\n\nShutting down server gracefully...")
            print("Server stopped. Goodbye!")
        except Exception as e:
            print(f"\n\nServer error: {e}")
            raise


# 创建全局服务器实例
server_instance = None


def get_server() -> WebServer:
    """
    获取全局服务器实例

    Returns:
        WebServer 实例
    """
    global server_instance

    if server_instance is None:
        server_instance = WebServer()

    return server_instance


def create_app() -> Flask:
    """
    创建 Flask 应用（用于部署）

    Returns:
        Flask 应用实例
    """
    server = get_server()
    return server.app


if __name__ == '__main__':
    server = get_server()
    server.run()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agent 工厂模块
负责创建和管理不同 MBTI 类型的 agents
"""

from typing import List, Dict, Any, Optional

from agentscope.agent import ReActAgent
from agentscope.model import OpenAIChatModel
from agentscope.formatter import OpenAIChatFormatter
from agentscope.memory import InMemoryMemory
from agentscope.message import Msg

from ..mbti.personalities import get_personality, get_all_mbti_types
from ..config import get_config


class MBTIAgent:
    """
    MBTI Agent 包装类
    包装 AgentScope 的 Agent 以提供额外的 MBTI 相关功能
    """

    def __init__(
        self,
        mbti_type: str,
        agent: ReActAgent,
        personality: Dict[str, str]
    ):
        """
        初始化 MBTI Agent

        Args:
            mbti_type: MBTI 类型代码
            agent: AgentScope Agent 实例
            personality: 人格定义字典
        """
        self.mbti_type = mbti_type
        self.agent = agent
        self.personality = personality
        self.message_count = 0
        self.last_response_time = 0.0

    @property
    def name(self) -> str:
        """获取 agent 名称"""
        return self.agent.name

    async def __call__(self, msg: Optional[Msg] = None) -> Msg:
        """
        调用 agent 处理消息

        Args:
            msg: 输入消息

        Returns:
            agent 的响应消息
        """
        self.message_count += 1
        return await self.agent(msg)

    @staticmethod
    def extract_text_content(content) -> str:
        """
        从响应内容中提取文本

        Args:
            content: 响应内容（可能是字符串或列表）

        Returns:
            提取的文本字符串
        """
        if isinstance(content, str):
            return content
        elif isinstance(content, list):
            # 处理结构化内容列表
            text_parts = []
            for item in content:
                if isinstance(item, dict):
                    if item.get('type') == 'text':
                        text_parts.append(item.get('text', ''))
                    elif 'text' in item:
                        text_parts.append(item['text'])
                elif isinstance(item, str):
                    text_parts.append(item)
            return ''.join(text_parts)
        else:
            return str(content)

    def get_info(self) -> Dict[str, Any]:
        """
        获取 agent 的信息

        Returns:
            包含 agent 信息的字典
        """
        return {
            "mbti_type": self.mbti_type,
            "name": self.name,
            "personality_name": self.personality.get("name", ""),
            "group": self.personality.get("group", ""),
            "description": self.personality.get("description", ""),
            "message_count": self.message_count,
            "traits": self.personality.get("traits", {})
        }


class AgentFactory:
    """
    Agent 工厂类
    负责创建和管理不同 MBTI 类型的 agents
    """

    def __init__(self):
        """初始化 Agent 工厂"""
        self.config = get_config()
        self.agents: Dict[str, MBTIAgent] = {}
        self._initialize_model_config()

    def _initialize_model_config(self):
        """初始化模型配置"""
        self.model_config = {
            "config_name": "mbti_discussion_model",
            "model_type": "openai",
            "model_name": self.config.get_model_name(),
            "api_key": self.config.get_api_key(),
            "base_url": self.config.get_base_url(),
            "temperature": self.config.get_temperature(),
            "max_tokens": self.config.get_max_tokens(),
            "stream": True,
        }

        # 创建 OpenAI 模型实例
        self.model = OpenAIChatModel(
            model_name=self.config.get_model_name(),
            api_key=self.config.get_api_key(),
            stream=True,
            client_kwargs={
                "base_url": self.config.get_base_url(),
            },
            generate_kwargs={
                "temperature": self.config.get_temperature(),
                "max_tokens": self.config.get_max_tokens(),
            }
        )

    def _create_system_prompt(
        self,
        mbti_type: str,
        personality: Dict[str, str],
        custom_prompt: Optional[str] = None
    ) -> str:
        """
        创建 agent 的系统提示

        Args:
            mbti_type: MBTI 类型代码
            personality: 人格定义
            custom_prompt: 自定义提示（可选）

        Returns:
            完整的系统提示字符串
        """
        base_prompt = self.config.get_agent_config().get(
            "system_prompt_prefix",
            "你是一个具有特定MBTI人格的AI助手。"
        )

        personality_prompt = personality.get("system_prompt", "")

        system_prompt = f"""{base_prompt}

你的 MBTI 类型是 {mbti_type} - {personality['name']}

{personality_prompt}

讨论规则：
1. 保持你的人格特质一致
2. 用你自己的方式思考和表达
3. 尊重其他参与者
4. 基于你的性格特点给出观点
5. 发言简洁明了，控制在200字以内
"""

        if custom_prompt:
            system_prompt += f"\n\n{custom_prompt}"

        return system_prompt

    def create_agent(
        self,
        mbti_type: str,
        custom_prompt: Optional[str] = None
    ) -> MBTIAgent:
        """
        创建单个 MBTI agent

        Args:
            mbti_type: MBTI 类型代码
            custom_prompt: 自定义提示（可选）

        Returns:
            MBTIAgent 实例
        """
        if mbti_type not in get_all_mbti_types():
            raise ValueError(f"未知的 MBTI 类型: {mbti_type}")

        personality = get_personality(mbti_type)

        # 创建系统提示
        system_prompt = self._create_system_prompt(
            mbti_type,
            personality,
            custom_prompt
        )

        # 创建 AgentScope agent
        agent = ReActAgent(
            name=f"{mbti_type}_{personality['name']}",
            sys_prompt=system_prompt,
            model=self.model,
            formatter=OpenAIChatFormatter(),
            memory=InMemoryMemory(),
        )

        # 创建包装的 MBTI agent
        mbti_agent = MBTIAgent(mbti_type, agent, personality)
        self.agents[mbti_type] = mbti_agent

        return mbti_agent

    def create_all_agents(
        self,
        mbti_types: Optional[List[str]] = None,
        custom_prompt: Optional[str] = None
    ) -> List[MBTIAgent]:
        """
        创建多个 MBTI agents

        Args:
            mbti_types: 要创建的 MBTI 类型列表，默认为全部
            custom_prompt: 自定义提示（可选）

        Returns:
            MBTIAgent 列表
        """
        if mbti_types is None:
            mbti_types = get_all_mbti_types()

        agents = []
        for mbti_type in mbti_types:
            agent = self.create_agent(mbti_type, custom_prompt)
            agents.append(agent)

        return agents

    def get_agent(self, mbti_type: str) -> Optional[MBTIAgent]:
        """
        获取已创建的 agent

        Args:
            mbti_type: MBTI 类型代码

        Returns:
            MBTIAgent 实例或 None
        """
        return self.agents.get(mbti_type)

    def get_all_agents(self) -> List[MBTIAgent]:
        """
        获取所有已创建的 agents

        Returns:
            MBTIAgent 列表
        """
        return list(self.agents.values())

    def remove_agent(self, mbti_type: str) -> bool:
        """
        移除已创建的 agent

        Args:
            mbti_type: MBTI 类型代码

        Returns:
            是否成功移除
        """
        if mbti_type in self.agents:
            del self.agents[mbti_type]
            return True
        return False

    def clear_all_agents(self):
        """清除所有已创建的 agents"""
        self.agents.clear()

    async def agent_chat(
        self,
        mbti_type: str,
        message: str
    ) -> str:
        """
        让指定 agent 进行对话

        Args:
            mbti_type: MBTI 类型代码
            message: 消息内容

        Returns:
            agent 的响应文本
        """
        agent = self.get_agent(mbti_type)
        if agent is None:
            raise ValueError(f"Agent {mbti_type} 未创建")

        msg = Msg(name="user", content=message, role="user")
        response = await agent(msg)
        return response.content


class DiscussionManager:
    """
    讨论管理器
    管理 MBTI agents 之间的圆桌讨论
    """

    def __init__(self, agent_factory: AgentFactory):
        """
        初始化讨论管理器

        Args:
            agent_factory: Agent 工厂实例
        """
        self.agent_factory = agent_factory
        self.config = get_config()
        self.discussion_history: List[Dict[str, Any]] = []

    async def start_discussion(
        self,
        topic: str,
        participants: List[str],
        rounds: int = 3,
        shuffle_order: bool = False,
        message_callback: Optional[callable] = None
    ) -> List[Dict[str, Any]]:
        """
        开始圆桌讨论

        Args:
            topic: 讨论主题
            participants: 参与者的 MBTI 类型列表
            rounds: 讨论轮数
            shuffle_order: 是否打乱发言顺序
            message_callback: 消息回调函数，每条消息生成时调用

        Returns:
            讨论历史记录
        """
        import random

        # 确保所有参与者都已创建
        agents = []
        for mbti_type in participants:
            agent = self.agent_factory.get_agent(mbti_type)
            if agent is None:
                agent = self.agent_factory.create_agent(mbti_type)
            agents.append(agent)

        if shuffle_order:
            random.shuffle(agents)

        # 清除之前的讨论历史
        self.discussion_history = []

        # 初始主题
        topic_msg = Msg(
            name="Moderator",
            content=f"讨论主题：{topic}。请各位发表自己的看法。",
            role="assistant"
        )

        self.discussion_history.append({
            "speaker": "Moderator",
            "mbti_type": None,
            "message": topic_msg.content,
            "round": 0
        })

        # 多轮讨论
        for round_num in range(1, rounds + 1):
            for agent in agents:
                # 构建 context
                context = self._build_context(agent, topic_msg)

                try:
                    response = await agent(context)

                    # 提取响应文本内容
                    message_text = MBTIAgent.extract_text_content(response.content)

                    message_data = {
                        "speaker": agent.name,
                        "mbti_type": agent.mbti_type,
                        "message": message_text,
                        "round": round_num,
                        "personality": agent.personality.get("name", "")
                    }

                    self.discussion_history.append(message_data)

                    # 实时推送消息到前端
                    if message_callback:
                        message_callback(message_data)

                except Exception as e:
                    print(f"Error in {agent.name} response: {e}")
                    continue

        return self.discussion_history

    def _build_context(self, agent: MBTIAgent, topic: Msg) -> Msg:
        """
        为 agent 构建对话上下文

        Args:
            agent: 目标 agent
            topic: 主题消息

        Returns:
            包含上下文的消息
        """
        # 获取最近的讨论历史作为上下文
        recent_history = self.discussion_history[-5:] if self.discussion_history else []

        context_str = f"讨论主题：{topic.content}\n\n"
        if recent_history:
            context_str += "之前的讨论：\n"
            for item in recent_history:
                if item["speaker"] != "Moderator":
                    context_str += f"{item['speaker']}: {item['message']}\n"

        context_str += f"\n轮到你了，{agent.name}。请基于你的性格特点发表看法。"

        return Msg(
            name="Moderator",
            content=context_str,
            role="assistant"
        )

    def get_discussion_summary(self) -> Dict[str, Any]:
        """
        获取讨论摘要

        Returns:
            讨论摘要字典
        """
        if not self.discussion_history:
            return {
                "total_messages": 0,
                "rounds": 0,
                "participants": {},
                "topic": ""
            }

        participants = {}
        for item in self.discussion_history:
            if item["mbti_type"]:
                mbti_type = item["mbti_type"]
                if mbti_type not in participants:
                    participants[mbti_type] = {
                        "name": item["speaker"],
                        "personality": item.get("personality", ""),
                        "message_count": 0
                    }
                participants[mbti_type]["message_count"] += 1

        return {
            "total_messages": len(self.discussion_history),
            "rounds": max(item["round"] for item in self.discussion_history),
            "participants": participants,
            "topic": self.discussion_history[0]["message"] if self.discussion_history else ""
        }

    def export_discussion(self, format: str = "txt") -> str:
        """
        导出讨论记录

        Args:
            format: 导出格式（txt 或 json）

        Returns:
            导出的内容字符串
        """
        if format == "json":
            import json
            return json.dumps(self.discussion_history, ensure_ascii=False, indent=2)
        else:
            lines = []
            for item in self.discussion_history:
                speaker_info = f"[{item['speaker']}"
                if item["mbti_type"]:
                    speaker_info += f" ({item['mbti_type']})"
                speaker_info += "]"
                lines.append(f"{speaker_info}: {item['message']}")
            return "\n\n".join(lines)

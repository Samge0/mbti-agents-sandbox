# MBTI Agents Sandbox 使用指南 

> 这是旧文档，请优先看[README.md](../README.md)

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API

编辑 `config/api_config.yaml` 文件，配置你的 API 信息：

```yaml
model_config:
  base_url: "http://localhost:12345/v1"
  api_key: "sk-local-test"
  model: "Qwen3-4B-AWQ"
```

### 3. 运行方式

#### Web 界面模式（推荐）

```bash
python run.py web
```

然后访问 `http://localhost:5522` 查看 Web 界面。

#### 命令行模式

```bash
# 基本用法
python run.py cli --topic "人工智能的未来"

# 指定参与者
python run.py cli --topic "远程办公" --participants INTJ ENFP ISTJ

# 指定轮数
python run.py cli --topic "教育改革" --rounds 5

# 随机顺序
python run.py cli --topic "气候变化" --shuffle

# 导出结果
python run.py cli --topic "城市规划" --output discussion_result.json
```

### 4. 查看帮助

```bash
# 查看 MBTI 分组
python run.py cli --list-groups

# 查看 MBTI 类型
python run.py cli --list-types

# 查看完整帮助
python run.py cli --help
```

## Web 界面使用

### 主界面功能

1. **讨论设置面板**
   - 输入讨论主题
   - 设置讨论轮数
   - 选择参与者（MBTI 类型）
   - 选择是否随机发言顺序

2. **讨论面板**
   - 实时显示讨论内容
   - 显示当前状态（等待/进行中）
   - 统计信息（消息数、轮数、参与人数、时长）
   - 导出讨论记录（TXT/JSON）

### 操作步骤

1. 在"讨论主题"文本框中输入主题
2. 调整讨论轮数（1-10轮）
3. 选择参与讨论的 MBTI 类型
4. 点击"开始讨论"按钮
5. 观察讨论过程
6. 讨论结束后可导出记录

## MBTI 人格类型

项目包含 16 种完整的 MBTI 人格类型：

### 分析师 (Analysts)
- **INTJ** - 建筑师：富有想象力和战略性的思想家
- **INTP** - 逻辑学家：具有创新性的发明家
- **ENTJ** - 指挥官：大胆、富有想象力且意志强大的领导者
- **ENTP** - 辩论家：聪明的挑战者

### 外交官 (Diplomats)
- **INFJ** - 提倡者：安静而神秘的理想主义者
- **INFP** - 调停者：诗意、善良的利他主义者
- **ENFJ** - 主人公：有魅力和鼓舞人心的领导者
- **ENFP** - 竞选者：热情、有创造力的自由派

### 守护者 (Sentinels)
- **ISTJ** - 物流师：实际且注重事实的个人
- **ISFJ** - 守卫者：非常专注而温暖的守护者
- **ESTJ** - 总经理：出色的管理者
- **ESFJ** - 执政官：非常关心他人、社交能力强的人

### 探险家 (Explorers)
- **ISTP** - 鉴赏家：大胆而实际的实验家
- **ISFP** - 探险家：灵活有魅力的艺术家
- **ESTP** - 企业家：聪明、精力充沛的感知者
- **ESFP** - 表演者：自然的娱乐家

## 代码示例

### 基本讨论

```python
import asyncio
from src.agents.agent_factory import AgentFactory, DiscussionManager

async def main():
    # 创建工厂和管理器
    factory = AgentFactory()
    manager = DiscussionManager(factory)

    # 开始讨论
    history = await manager.start_discussion(
        topic="人工智能的未来",
        participants=['INTJ', 'ENFP', 'ISTJ'],
        rounds=3
    )

    # 处理结果
    for item in history:
        print(f"{item['speaker']}: {item['message']}")

asyncio.run(main())
```

### 单个 Agent 对话

```python
import asyncio
from src.agents.agent_factory import AgentFactory

async def main():
    factory = AgentFactory()
    agent = factory.create_agent('INTJ')

    # 与 agent 对话
    response = await factory.agent_chat('INTJ', "你好，请介绍一下自己")
    print(response)

asyncio.run(main())
```

## 高级配置

### 自定义配置文件

```bash
python run.py cli --config path/to/custom_config.yaml
```

### API 参数配置

在 `config/api_config.yaml` 中可以调整：

```yaml
model_config:
  parameters:
    temperature: 0.8      # 温度参数
    max_tokens: 1000      # 最大 tokens
    top_p: 0.9            # Top-p 采样
    stream: true          # 流式输出
```

### Agent 配置

```yaml
agent_config:
  memory_size: 10              # 记忆容量
  timeout: 30                  # 超时时间
```

## 输出目录

讨论结果会自动保存到 `outputs/` 目录：

- `discussion_*.json` - JSON 格式的讨论记录
- `discussion_*.txt` - 文本格式的讨论记录

## 故障排除

### API 连接问题

如果遇到 API 连接问题，请检查：

1. API 地址是否正确
2. API 密钥是否有效
3. 网络连接是否正常
4. 模型名称是否正确

### 性能问题

如果运行缓慢，可以：

1. 减少 participants 数量
2. 减少 rounds 数量
3. 调整 API 参数（如 max_tokens）
4. 使用更快的模型

### 内存问题

如果遇到内存问题：

1. 减小 agent_config.memory_size
2. 减少同时运行的 agents 数量
3. 定期重启程序

## 开发说明

### 项目结构

```
mbti-agents-sandbox/
├── src/
│   ├── agents/          # Agent 相关代码
│   ├── mbti/            # MBTI 人格定义
│   ├── server/          # Web 服务器
│   ├── utils/           # 工具函数
│   ├── config.py        # 配置管理
│   └── main.py          # 主入口
├── web/
│   ├── templates/       # HTML 模板
│   └── static/          # 静态资源
├── config/              # 配置文件
├── examples/            # 示例代码
├── outputs/             # 输出结果
└── requirements.txt     # 依赖管理
```

### 添加新功能

1. **添加新的人格类型**：在 `src/mbti/personalities.py` 中添加
2. **修改 agent 行为**：在 `src/agents/agent_factory.py` 中修改
3. **扩展 Web 功能**：在 `src/server/app.py` 中添加
4. **修改配置**：在 `config/api_config.yaml` 中调整

## 最佳实践

1. **选择合适的参与者**：不同人格类型会产生不同风格的讨论
2. **控制讨论规模**：建议 4-8 个参与者，2-4 轮讨论
3. **设计好主题**：开放性主题能产生更好的讨论效果
4. **保存重要讨论**：使用 --output 参数保存有价值的讨论
5. **定期清理输出**：及时清理 outputs 目录中的旧文件

## 常见问题

**Q: 如何选择合适的 MBTI 类型？**

A: 根据讨论主题选择。技术话题可选分析师组，人文话题可选外交官组，商业话题可选守护官组。

**Q: 讨论轮数多少合适？**

A: 建议 2-4 轮。太少难以深入，太多可能重复。

**Q: 如何让讨论更深入？**

A: 在主题中添加具体背景和要求，引导 agents 深入思考。

**Q: 可以自定义 agent 人格吗？**

A: 可以，通过修改 `src/mbti/personalities.py` 或使用 custom_prompt 参数。

**Q: Web 界面支持多用户吗？**

A: 当前版本支持单用户，多用户功能可以基于现有代码扩展。

## 更多资源

- [AgentScope 官方文档](https://github.com/agentscope-ai/agentscope)
- [MBTI 理论介绍](https://www.myersbriggs.org/)
- 项目 Issues：报告问题和建议
- 项目 Wiki：更多技术细节

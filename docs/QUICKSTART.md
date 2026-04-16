# 快速开始指南

> 这是旧文档，请优先看[README.md](../README.md)

## 5 分钟快速启动 MBTI Agents Sandbox

### 前置要求

- Python 3.12 或更高版本
- 已配置的 LLM API（支持 OpenAI 兼容接口）

### 第一步：安装依赖

```bash
pip install -r requirements.txt
```

### 第二步：配置 API

编辑 `config/api_config.yaml` 文件：

```yaml
model_config:
  base_url: "你的API地址"  # 如: http://localhost:12345/v1
  api_key: "你的API密钥"    # 如: sk-local-test
  model: "你的模型名称"     # 如: Qwen3-4B-AWQ
```

### 第三步：选择运行模式

#### 方式一：Web 界面（推荐新手）

```bash
python run.py web
```

然后访问：http://localhost:5522

#### 方式二：命令行模式

```bash
# 基本用法
python run.py cli --topic "讨论主题"

# 完整示例
python run.py cli --topic "人工智能的未来" --participants INTJ ENFP ISTJ --rounds 3
```

### 第四步：开始讨论

**Web 界面**：
1. 输入讨论主题
2. 选择参与者（MBTI 类型）
3. 设置讨论轮数
4. 点击"开始讨论"

**命令行**：
```bash
python run.py cli --topic "你的讨论主题"
```

### 常用命令

```bash
# 查看 MBTI 分组
python run.py cli --list-groups

# 查看 MBTI 类型详情
python run.py cli --list-types

# 指定特定参与者
python run.py cli --topic "远程办公" --participants INTJ ENFP ISTJ ESFJ

# 设置讨论轮数
python run.py cli --topic "教育改革" --rounds 5

# 随机发言顺序
python run.py cli --topic "城市规划" --shuffle

# 导出讨论结果
python run.py cli --topic "环境保护" --output result.json
```

### 示例代码

```python
import asyncio
from src.agents.agent_factory import AgentFactory, DiscussionManager

async def quick_example():
    # 创建工厂和管理器
    factory = AgentFactory()
    manager = DiscussionManager(factory)

    # 开始讨论
    history = await manager.start_discussion(
        topic="人工智能的未来",
        participants=['INTJ', 'ENFP', 'ISTJ'],
        rounds=2
    )

    # 打印结果
    for item in history:
        print(f"{item['speaker']}: {item['message']}")

asyncio.run(quick_example())
```

### 故障排除

**问题 1：API 连接失败**
- 检查 `config/api_config.yaml` 中的地址和密钥
- 确认网络连接正常

**问题 2：安装依赖失败**
- 尝试升级 pip：`pip install --upgrade pip`
- 使用虚拟环境

**问题 3：端口被占用**
- 修改启动端口：`python run.py web --port 8000`

### 下一步

- 阅读完整文档：[USAGE.md](USAGE.md)
- 查看开发指南：[DEVELOPMENT.md](DEVELOPMENT.md)
- 运行示例代码：[examples/basic_discussion.py](examples/basic_discussion.py)

### 获取帮助

```bash
# 查看帮助信息
python run.py cli --help
```

祝你使用愉快！🚀

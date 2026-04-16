# 开发指南

## 开发环境设置

### 1. 克隆项目

```bash
git clone <repository-url>
cd mbti-agents-sandbox
```

### 2. 创建虚拟环境

```bash
uv venv --python 3.12
# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

### 3. 安装开发依赖

```bash
uv pip install -r requirements.txt
```

### 4. 配置开发环境

复制示例配置并修改：

```bash
cp config/api_config.yaml.example config/api_config.yaml
# 编辑 api_config.yaml 添加你的 API 配置
```

## 项目架构

### 核心模块

#### 1. 配置管理 (`src/config.py`)

负责加载和管理配置：

```python
from src.config import get_config

config = get_config()
base_url = config.get_base_url()
api_key = config.get_api_key()
```

#### 2. MBTI 人格定义 (`src/mbti/personalities.py`)

包含 16 种 MBTI 人格类型定义：

```python
from src.mbti.personalities import get_personality, get_all_mbti_types

personality = get_personality('INTJ')
all_types = get_all_mbti_types()
```

#### 3. Agent 工厂 (`src/agents/agent_factory.py`)

创建和管理 agents：

```python
from src.agents.agent_factory import AgentFactory

factory = AgentFactory()
agent = factory.create_agent('INTJ')
```

#### 4. 讨论管理器 (`src/agents/agent_factory.py`)

管理多 agent 讨论：

```python
from src.agents.agent_factory import DiscussionManager

manager = DiscussionManager(factory)
history = await manager.start_discussion(topic, participants, rounds)
```

#### 5. Web 服务器 (`src/server/app.py`)

提供 Web 界面和 API：

```python
from src.server import get_server

server = get_server()
server.run(host='0.0.0.0', port=5522)
```

## 扩展开发

### 添加新的 MBTI 人格

1. 在 `src/mbti/personalities.py` 中添加新人格：

```python
MBTI_PERSONALITIES["NEW_TYPE"] = {
    "name": "新人格名称",
    "group": "分析师",  # 或其他组
    "description": "人格描述",
    "traits": {
        "thinking": "思考方式",
        "communication": "沟通风格",
        "decision": "决策方式",
        "work_style": "工作风格"
    },
    "system_prompt": """详细的系统提示..."""
}
```

### 自定义 Agent 行为

修改 `src/agents/agent_factory.py` 中的 `create_agent` 方法：

```python
def create_agent(
    self,
    mbti_type: str,
    custom_prompt: Optional[str] = None,
    temperature: Optional[float] = None
) -> MBTIAgent:
    # 自定义创建逻辑
    pass
```

### 添加新的 API 端点

在 `src/server/app.py` 中添加路由：

```python
@self.app.route('/api/your_endpoint', methods=['POST'])
def your_endpoint():
    data = request.get_json()
    # 处理逻辑
    return jsonify({'success': True, 'data': result})
```

### 扩展 WebSocket 功能

在 `src/server/app.py` 中添加事件处理：

```python
@self.socketio.on('custom_event')
def handle_custom_event(data):
    # 处理自定义事件
    emit('response', {'data': processed_data})
```

## 测试

### 运行示例

```bash
python examples/basic_discussion.py
```

### 单元测试（待实现）

```bash
pytest tests/
```

## 调试

### 启用调试模式

```bash
# Web 模式
python run.py web --debug

# CLI 模式
python run.py cli --debug --topic "测试"
```

### 日志配置

在代码中添加日志：

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug("Debug message")
logger.info("Info message")
logger.error("Error message")
```

## 性能优化

### 减少延迟

1. 减小 `max_tokens` 参数
2. 使用流式输出
3. 并行处理多个请求

### 内存优化

1. 限制 agent 记忆容量
2. 定期清理不用的数据
3. 使用生成器而非列表

### 并发处理

```python
import asyncio

async def process_multiple_agents():
    tasks = [agent.chat(message) for agent in agents]
    results = await asyncio.gather(*tasks)
    return results
```

## 部署

### Docker 部署（待实现）

创建 `Dockerfile`：

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "run.py", "web", "--host", "0.0.0.0", "--port", "5522"]
```

### 生产环境配置

1. 使用环境变量管理敏感信息
2. 启用 HTTPS
3. 配置反向代理（Nginx）
4. 设置日志轮转
5. 配置监控告警

## 贡献指南

### 代码风格

- 遵循 PEP 8 规范
- 使用有意义的变量名
- 添加适当的注释和文档字符串

### 提交规范

```
feat: 添加新功能
fix: 修复 bug
docs: 更新文档
style: 代码格式调整
refactor: 代码重构
test: 添加测试
chore: 构建/工具变更
```

### Pull Request 流程

1. Fork 项目
2. 创建特性分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

## 常见开发任务

### 修改 agent 提示词

编辑 `src/mbti/personalities.py` 中的 `system_prompt` 字段。

### 添加新的导出格式

在 `src/agents/agent_factory.py` 的 `export_discussion` 方法中添加：

```python
def export_discussion(self, format: str = "txt") -> str:
    if format == "your_format":
        # 实现新格式
        pass
```

### 自定义 Web 界面

编辑 `web/templates/index.html` 和相关静态资源。

### 添加新的讨论模式

在 `src/agents/agent_factory.py` 中扩展 `DiscussionManager` 类。

## 资源链接

- [AgentScope 文档](https://github.com/agentscope-ai/agentscope)
- [Flask 文档](https://flask.palletsprojects.com/)
- [WebSocket 文档](https://socketio.getdocs.com/)
- [MBTI 理论](https://www.myersbriggs.org/)

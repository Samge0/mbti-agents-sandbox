# MBTI Agents Sandbox 项目结构说明

## 完整项目结构

```
mbti-agents-sandbox/
├── README.md                          # 项目说明文档
├── USAGE.md                           # 使用指南
├── DEVELOPMENT.md                     # 开发指南
├── .gitignore                         # Git 忽略文件配置
├── requirements.txt                   # Python 依赖管理
├── run.py                             # 项目启动脚本
│
├── config/                            # 配置文件目录
│   └── api_config.yaml                # API 配置文件
│
├── src/                               # 源代码目录
│   ├── __init__.py                    # 包初始化文件
│   ├── config.py                      # 配置管理模块
│   ├── main.py                        # 命令行入口
│   │
│   ├── agents/                        # Agent 模块
│   │   ├── __init__.py
│   │   └── agent_factory.py           # Agent 工厂和讨论管理器
│   │
│   ├── mbti/                          # MBTI 人格模块
│   │   ├── __init__.py
│   │   └── personalities.py           # 16种MBTI人格定义
│   │
│   ├── server/                        # Web 服务器模块
│   │   ├── __init__.py
│   │   └── app.py                     # Flask应用和API路由
│   │
│   └── utils/                         # 工具模块
│       ├── __init__.py
│       └── helpers.py                 # 辅助函数集合
│
├── web/                               # Web 前端目录
│   ├── templates/                     # HTML 模板
│   │   └── index.html                 # 主页面
│   │
│   └── static/                        # 静态资源
│       ├── css/
│       │   └── style.css              # 自定义样式
│       └── js/
│           └── app.js                 # 前端JavaScript
│
├── examples/                          # 示例代码
│   └── basic_discussion.py            # 基本讨论示例
│
└── outputs/                           # 输出文件目录
    ├── discussion_*.json              # JSON格式讨论记录
    └── discussion_*.txt               # 文本格式讨论记录
```

## 核心模块说明

### 1. 配置管理 (`src/config.py`)

**功能**：
- 加载和管理 YAML 配置文件
- 提供配置访问接口
- 支持配置热重载

**主要类**：
- `Config`: 配置管理类
- `get_config()`: 获取全局配置实例

**配置项**：
- `model_config`: API 模型配置
- `agent_config`: Agent 行为配置
- `discussion_config`: 讨论规则配置
- `web_config`: Web 服务配置

### 2. MBTI 人格定义 (`src/mbti/personalities.py`)

**功能**：
- 定义 16 种完整的 MBTI 人格类型
- 提供人格特征和系统提示词
- 支持按组查询人格类型

**数据结构**：
```python
MBTI_PERSONALITIES = {
    "INTJ": {
        "name": "建筑师",
        "group": "分析师",
        "description": "描述文本",
        "traits": {...},
        "system_prompt": "..."
    },
    # ... 其他 15 种类型
}
```

**主要函数**：
- `get_personality(mbti_type)`: 获取单个人格定义
- `get_all_personalities()`: 获取所有人格定义
- `get_personalities_by_group(group)`: 按组获取人格
- `get_mbti_groups()`: 获取人格分组

### 3. Agent 工厂 (`src/agents/agent_factory.py`)

**功能**：
- 创建和管理 MBTI Agent 实例
- 管理多 Agent 讨论
- 导出讨论记录

**主要类**：
- `MBTIAgent`: Agent 包装类，提供 MBTI 相关功能
- `AgentFactory`: Agent 工厂类
- `DiscussionManager`: 讨论管理器

**核心方法**：
- `create_agent(mbti_type)`: 创建单个 Agent
- `create_all_agents(mbti_types)`: 批量创建 Agents
- `start_discussion()`: 开始圆桌讨论
- `export_discussion()`: 导出讨论记录

### 4. Web 服务器 (`src/server/app.py`)

**功能**：
- 提供 Web 界面
- RESTful API 服务
- WebSocket 实时通信

**主要类**：
- `WebServer`: Web 服务器类

**API 端点**：
- `GET /`: Web 界面
- `GET /api/health`: 健康检查
- `GET /api/mbti_types`: 获取 MBTI 类型
- `POST /api/start_discussion`: 开始讨论
- `GET /api/discussion_history`: 获取讨论历史
- `POST /api/export_discussion`: 导出讨论

**WebSocket 事件**：
- `discussion_update`: 讨论进度更新
- `discussion_complete`: 讨论完成
- `discussion_error`: 讨论错误

### 5. 工具函数 (`src/utils/helpers.py`)

**功能**：
- 文件操作辅助函数
- 数据格式化和验证
- 通用工具函数

**主要函数**：
- `ensure_directory()`: 确保目录存在
- `save_json/load_json`: JSON 文件操作
- `get_timestamp()`: 获取时间戳
- `validate_mbti_types()`: 验证 MBTI 类型
- `generate_color_palette()`: 生成颜色调色板

## 数据流

### 讨论流程

1. **用户发起讨论**
   ```
   Web界面/CLI → API请求 → DiscussionManager
   ```

2. **创建 Agents**
   ```
   AgentFactory → 创建MBTI Agents → 初始化人格和记忆
   ```

3. **执行讨论**
   ```
   DiscussionManager → 协调agents发言 → 收集响应 → 更新历史
   ```

4. **实时更新**
   ```
   WebSocket → 发送更新 → 前端显示
   ```

5. **导出结果**
   ```
   DiscussionManager → 格式化数据 → 保存文件
   ```

## 扩展点

### 1. 添加新的人格类型

在 `src/mbti/personalities.py` 的 `MBTI_PERSONALITIES` 字典中添加新定义。

### 2. 自定义 Agent 行为

修改 `src/agents/agent_factory.py` 中的 Agent 创建逻辑。

### 3. 扩展 Web 功能

在 `src/server/app.py` 中添加新的 API 路由或 WebSocket 事件。

### 4. 自定义前端界面

修改 `web/templates/index.html` 和相关的静态资源文件。

## 配置说明

### API 配置 (`config/api_config.yaml`)

```yaml
model_config:
  base_url: "API地址"
  api_key: "API密钥"
  model: "模型名称"
  parameters:
    temperature: 0.8
    max_tokens: 1000
```

### Agent 配置

```yaml
agent_config:
  memory_size: 10        # 记忆容量
  timeout: 30            # 超时时间
```

### 讨论配置

```yaml
discussion_config:
  default_rounds: 3      # 默认轮数
  speaking_time_limit: 60  # 发言时限
```

## 依赖关系

```
run.py (启动脚本)
  ├── src/main.py (CLI入口)
  ├── src/server/app.py (Web服务器)
  │
  ├── src/config.py (配置管理)
  │   └── config/api_config.yaml
  │
  ├── src/agents/agent_factory.py
  │   └── src/mbti/personalities.py
  │
  └── src/utils/helpers.py

AgentScope (第三方框架)
  ├── AgentBase
  ├── OpenAIChatWrapper
  ├── InMemoryMemory
  └── Msg
```

## 文件说明

| 文件 | 说明 |
|------|------|
| `run.py` | 项目启动脚本，支持 web/cli 模式 |
| `requirements.txt` | Python 依赖包列表 |
| `.gitignore` | Git 忽略文件配置 |
| `README.md` | 项目说明文档 |
| `USAGE.md` | 使用指南 |
| `DEVELOPMENT.md` | 开发指南 |
| `config/api_config.yaml` | API 配置文件 |
| `src/config.py` | 配置管理代码 |
| `src/mbti/personalities.py` | MBTI 人格定义 |
| `src/agents/agent_factory.py` | Agent 工厂和管理器 |
| `src/server/app.py` | Web 服务器 |
| `web/templates/index.html` | 主页面 |
| `examples/basic_discussion.py` | 使用示例 |

## 开发建议

1. **遵循模块化原则**：每个模块专注于单一功能
2. **保持配置分离**：配置与代码分离，便于部署
3. **使用类型提示**：提高代码可读性和可维护性
4. **添加文档字符串**：为公共 API 添加说明
5. **编写单元测试**：确保代码质量（待实现）
6. **遵循代码规范**：使用 PEP 8 风格指南

## 部署建议

### 开发环境

```bash
python run.py web --debug
```

### 生产环境

```bash
# 使用 Gunicorn + Nginx
gunicorn -w 4 -b 0.0.0.0:5522 'src.server.app:create_app()'
```

### Docker 部署

```bash
# 构建镜像
docker build -t mbti-agents-sandbox .

# 运行容器
docker run -p 5522:5522 mbti-agents-sandbox
```

## 维护说明

### 定期维护任务

1. 更新依赖包：`pip install -r requirements.txt --upgrade`
2. 清理输出文件：删除 `outputs/` 目录中的旧文件
3. 检查配置：确保 API 配置正确
4. 备份数据：重要的讨论记录及时备份

### 常见问题

1. **API 连接失败**：检查网络和配置
2. **内存不足**：减少 participants 或 rounds
3. **响应缓慢**：调整模型参数或使用更快的模型

## 项目特色

1. **完整的 MBTI 覆盖**：支持所有 16 种人格类型
2. **解耦的架构**：模块间低耦合，易于扩展
3. **双模式支持**：命令行和 Web 界面
4. **实时通信**：WebSocket 支持实时更新
5. **灵活配置**：YAML 配置文件管理
6. **完善的文档**：详细的使用和开发指南

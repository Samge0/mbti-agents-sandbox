# MBTI 多 Agent 圆桌讨论沙盘

基于 AgentScope 框架的多 agent 模拟沙盘，演示 16 种不同 MBTI 人格类型的 agent 进行圆桌讨论 - 仅Demo。


> 🌐 **[在线宣传页](https://samge0.github.io/mbti-agents-sandbox/)** — 可视化了解功能特性与工作流程

<img width="1345" height="850" alt="image" src="https://github.com/user-attachments/assets/39791311-e6d0-4559-8253-55d32903e4ac" />


## 项目简介

本项目使用 AgentScope 框架创建 16 个具有不同 MBTI 人格特征的 AI agents，它们可以就特定话题进行圆桌讨论，展示不同性格特质在对话中的表现。

## 功能特性

- 支持 16 种完整的 MBTI 人格类型
- 基于 AgentScope 框架的多 agent 协作
- 实时 web 可视化界面
- 解耦的项目结构
- 灵活的配置管理
- 完整的 API 配置支持

## 系统架构

```
mbti-agents-sandbox/
├── src/
│   ├── agents/          # Agent 定义
│   ├── mbti/            # MBTI 人格定义
│   ├── server/          # Web 服务器
│   ├── utils/           # 工具函数
│   └── config.py        # 配置管理
├── web/
│   ├── static/          # 静态资源
│   ├── templates/       # HTML 模板
│   └── dist/            # 构建输出
├── config/              # 配置文件
├── outputs/             # 输出结果
└── requirements.txt     # 依赖管理
```

## 运行方式

### Docker 部署

使用 Docker Compose 快速部署：

```bash
# 1. 复制环境变量配置
cp .env.example .env

# 2. 编辑 .env 文件，配置你的 API 信息
API_BASE_URL=http://your-api-url
API_KEY=your-api-key
MODEL_NAME=your-model-name

# 3. 构建并启动容器
docker-compose up -d

# 4. 查看日志
docker-compose logs -f

# 5. 停止容器
docker-compose down
```

使用 Docker 单独构建：

```bash
# 1. 构建镜像（如不想构建可使用：`samge/mbti-agents-sandbox`）
docker build -t mbti-agents-sandbox .

# 2. 运行容器（windows系统下需要将 \ 替换为 ` 符号）
docker run -d \
  -p 5522:5522 \
  -e API_BASE_URL=http://your-api-url \
  -e API_KEY=your-api-key \
  -e MODEL_NAME=your-model-name \
  --restart unless-stopped \
  --name mbti-agents-sandbox \
  mbti-agents-sandbox
```

### 源码部署

拉取仓库+创建环境+安装依赖
```bash
git clone https://github.com/Samge0/mbti-agents-sandbox.git

cd mbti-agents-sandbox

# 创建python环境
uv venv --python 3.12

# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate

# 安装依赖
uv pip install -r requirements.txt

# 运行：
python run.py web

# 或指定端口：
python run.py web --host 0.0.0.0 --port 8080
```

然后访问 [http://localhost:5522](http://localhost:5522) 查看 Web 界面。

## MBTI 人格类型

项目包含完整的 16 种 MBTI 人格类型：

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

## Web 可视化功能

- 实时显示讨论进度
- 按时间轴展示对话内容
- MBTI 人格特征可视化
- 讨论统计分析
- 导出讨论记录

## 项目特点

1. **解耦架构**：MBTI 人格定义、Agent 逻辑、Web 服务完全解耦
2. **可扩展性**：易于添加新的人格类型或讨论主题
3. **实时交互**：Web 界面支持实时查看讨论过程
4. **配置灵活**：支持多种配置方式，适应不同使用场景
5. **完整文档**：包含详细的 README 和代码注释

## 技术栈

- **AgentScope**：多 agent 框架
- **Flask**：Web 服务器
- **WebSocket**：实时通信
- **HTML/CSS/JavaScript**：前端界面
- **WebSocket**：实时数据传输

## 开发计划

- [x] 基础项目结构
- [x] 16 种 MBTI 人格定义
- [x] Agent 初始化和交互逻辑
- [x] Web 可视化界面

## 许可证

MIT License

## 联系方式

本项目仅是一个DEMO，如有问题或建议，请通过 GitHub Issues 联系。

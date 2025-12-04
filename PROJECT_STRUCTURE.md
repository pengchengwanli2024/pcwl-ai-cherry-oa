# 项目结构说明

```
.
├── app/                          # 主应用目录
│   ├── __init__.py              # 包初始化
│   ├── main.py                  # FastAPI 主入口
│   ├── config.py                # 配置管理
│   │
│   ├── gateway/                 # 网关层
│   │   ├── __init__.py
│   │   ├── bytedesk_client.py   # Bytedesk API 客户端
│   │   └── webhook_handler.py   # Webhook 处理器
│   │
│   ├── orchestration/           # LangGraph 编排
│   │   ├── __init__.py
│   │   ├── graph.py             # 主工作流图
│   │   ├── state.py             # 状态定义
│   │   └── nodes/               # 工作流节点
│   │       ├── __init__.py
│   │       ├── intent_router.py      # 意图识别
│   │       ├── graphrag_search.py    # GraphRAG 检索
│   │       ├── grpo_generate.py      # GRPO 生成
│   │       ├── safety_check.py       # 安全检测
│   │       └── ticket_creation.py    # 工单创建
│   │
│   ├── graphrag/                # GraphRAG 引擎
│   │   ├── __init__.py
│   │   ├── neo4j_client.py      # Neo4j 客户端
│   │   ├── milvus_client.py     # Milvus 客户端
│   │   └── hybrid_search.py     # 混合检索
│   │
│   ├── grpo/                    # GRPO 推理引擎
│   │   ├── __init__.py
│   │   ├── agents.py            # 多 Agent 生成器
│   │   ├── critic.py            # Critic 评分器
│   │   └── selector.py          # 答案选择器
│   │
│   ├── memory/                  # 记忆系统
│   │   ├── __init__.py
│   │   ├── short_term.py        # Redis 短期记忆
│   │   └── long_term.py         # Mem0/Zep 长期记忆
│   │
│   └── utils/                   # 工具函数
│       ├── __init__.py
│       ├── pii_filter.py        # PII 过滤
│       └── content_safety.py    # 内容风控
│
├── scripts/                     # 脚本目录
│   └── import_laws.py          # 导入法律条文脚本
│
├── data/                        # 数据目录（需要创建）
│   └── laws/                    # 法律条文数据
│
├── tests/                       # 测试目录（待创建）
│
├── .env.example                 # 环境变量示例
├── .gitignore                   # Git 忽略文件
├── requirements.txt             # Python 依赖
├── Dockerfile                   # Docker 镜像定义
├── docker-compose.yml           # Docker Compose 配置
├── README.md                    # 项目说明
├── ARCHITECTURE.md              # 架构文档
├── DEPLOYMENT.md                # 部署指南
└── PROJECT_STRUCTURE.md        # 本文件
```

## 核心模块说明

### 1. `app/main.py`
FastAPI 应用入口，处理 HTTP 请求和 Webhook。

### 2. `app/orchestration/`
LangGraph 工作流编排，定义整个法律咨询的流程。

### 3. `app/graphrag/`
GraphRAG 检索引擎，结合 Neo4j 和 Milvus 实现混合检索。

### 4. `app/grpo/`
GRPO 推理引擎，实现多 Agent 生成和 Critic 评分。

### 5. `app/memory/`
记忆系统，包括短期记忆（Redis）和长期记忆（Mem0/Zep）。

### 6. `app/gateway/`
Bytedesk 集成模块，处理与业务中台的交互。

## 数据流

1. **用户消息** → Bytedesk → Webhook → `app/main.py`
2. **意图识别** → `app/orchestration/nodes/intent_router.py`
3. **知识检索** → `app/graphrag/hybrid_search.py`
4. **生成回答** → `app/grpo/agents.py` + `app/grpo/critic.py`
5. **安全检测** → `app/orchestration/nodes/safety_check.py`
6. **返回结果** → 流式响应 → Bytedesk → 用户

## 扩展点

- **新增 Agent**: 在 `app/grpo/agents.py` 中添加新的 Prompt
- **新增节点**: 在 `app/orchestration/nodes/` 中创建新节点
- **新增数据源**: 在 `app/graphrag/` 中添加新的检索客户端
- **新增工作流**: 在 `app/orchestration/graph.py` 中定义新图

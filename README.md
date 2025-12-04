# 安心 AI 法务系统

基于 Bytedesk + LangGraph + GraphRAG + Youtu-Agent GRPO 深度融合方案

## 项目概述

**安心AI法务系统** 是一个"双核心"驱动的智能法务平台：

- **业务核 (Body)**: 基于 **Bytedesk**，提供成熟的 IM 交互、工单流转、人工客服兜底能力
- **智能核 (Brain)**: 基于 **Python 自研中台**，融合 **GraphRAG** 和 **Training-Free GRPO** 实现严谨推理和自我进化

## 核心特性

1. **GraphRAG (图+向量检索)**: 精准理解法律条文的引用关系、修订关系、适用范围
2. **Training-Free GRPO**: 多 Agent 辩论机制，生成多个方案并由 Critic 评判优选
3. **长期记忆**: 通过 Critic 评分积累优质案例，实现"越用越强"
4. **全流程闭环**: 聊天 + 工单 + 人工兜底

## 技术架构

```
用户 → Bytedesk (业务层) → Python AI 网关 (FastAPI)
                              ↓
                    LangGraph 编排引擎
                              ↓
        ┌─────────────────────┴─────────────────────┐
        ↓                                           ↓
    GraphRAG 引擎                              GRPO 推理引擎
    (Neo4j + Milvus)                    (多 Agent + Critic)
        ↓                                           ↓
    记忆系统 (Redis + Mem0/Zep)
```

## 快速开始

### 环境要求

- Python 3.11+
- Neo4j Community/Enterprise
- Milvus Standalone/Cluster
- Redis
- GPU (可选，用于本地 LLM 推理)

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置环境变量

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

### 启动服务

```bash
# 启动 AI 网关服务
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## 项目结构

```
.
├── app/
│   ├── main.py                 # FastAPI 主入口
│   ├── config.py               # 配置管理
│   ├── gateway/                # 网关层
│   │   ├── bytedesk_client.py  # Bytedesk API 客户端
│   │   └── webhook_handler.py  # Webhook 处理器
│   ├── orchestration/          # LangGraph 编排
│   │   ├── graph.py            # 主工作流图
│   │   ├── nodes/              # 节点实现
│   │   └── state.py            # 状态定义
│   ├── graphrag/               # GraphRAG 引擎
│   │   ├── neo4j_client.py     # Neo4j 客户端
│   │   ├── milvus_client.py    # Milvus 客户端
│   │   └── hybrid_search.py    # 混合检索
│   ├── grpo/                   # GRPO 推理引擎
│   │   ├── agents.py           # 多 Agent 生成器
│   │   ├── critic.py           # Critic 评分器
│   │   └── selector.py         # 答案选择器
│   ├── memory/                 # 记忆系统
│   │   ├── short_term.py       # Redis 短期记忆
│   │   └── long_term.py        # Mem0/Zep 长期记忆
│   └── utils/                  # 工具函数
│       ├── pii_filter.py       # PII 过滤
│       └── content_safety.py   # 内容风控
├── data/                       # 数据目录
│   └── laws/                   # 法律条文数据
├── tests/                      # 测试
├── docker-compose.yml          # Docker 编排
├── requirements.txt            # Python 依赖
└── README.md                   # 本文档
```

## 开发路线图

### Phase 1: 基础连接 (M1)
- [x] 项目结构搭建
- [ ] Bytedesk 连接
- [ ] 基础 RAG 实现

### Phase 2: 图谱与智能 (M2)
- [ ] Neo4j 图谱构建
- [ ] LangGraph 流程实现
- [ ] Bytedesk 深度对接

### Phase 3: 进化与记忆 (M3)
- [ ] GRPO 机制实现
- [ ] 长期记忆接入
- [ ] 前端优化

## 许可证

MIT License

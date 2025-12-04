# 技术架构文档

## 系统架构概览

安心 AI 法务系统采用**微服务架构**，核心分为两个部分：

1. **Bytedesk 业务中台** (Java/Spring) - 负责 IM、工单、人工客服
2. **Python AI 中台** (FastAPI + LangGraph) - 负责智能推理和知识检索

## 核心组件

### 1. FastAPI 网关层 (`app/main.py`)

- **职责**: 接收 Bytedesk Webhook，处理 HTTP 请求，流式响应
- **技术**: FastAPI, SSE (Server-Sent Events)
- **接口**:
  - `POST /webhook/bytedesk` - 接收用户消息
  - `POST /api/v1/messages/send` - 发送消息到 Bytedesk
  - `POST /api/v1/thread/{thread_id}/transfer_to_agent` - 转人工

### 2. LangGraph 编排引擎 (`app/orchestration/`)

- **职责**: 定义和执行业务工作流
- **技术**: LangGraph, LangChain
- **工作流节点**:
  1. `intent_router` - 意图识别
  2. `graphrag_search` - 知识检索
  3. `grpo_generate` - 多 Agent 生成
  4. `safety_check` - 安全检测
  5. `create_ticket` - 工单创建

### 3. GraphRAG 引擎 (`app/graphrag/`)

- **职责**: 混合检索（图 + 向量）
- **技术**: Neo4j, Milvus, Sentence Transformers
- **流程**:
  1. 实体提取
  2. Neo4j 图遍历（查找引用关系）
  3. Milvus 向量检索（语义相似度）
  4. 混合重排序

### 4. GRPO 推理引擎 (`app/grpo/`)

- **职责**: Training-Free 相对策略优化
- **技术**: 多 LLM 调用, Prompt Engineering
- **流程**:
  1. **Sampling**: 3 个 Agent 生成候选回答
     - 激进派律师
     - 保守派法务
     - 居中法官
  2. **Scoring**: Critic Agent 评分
     - 法条引用准确性
     - 逻辑自洽性
     - 实用性
     - 完整性
  3. **Selection**: 选择最高分回答
  4. **Memory Update**: 高分案例存入长期记忆

### 5. 记忆系统 (`app/memory/`)

- **短期记忆 (Redis)**: 存储当前会话上下文
- **长期记忆 (Mem0/Zep)**: 存储高质量案例，用于 Few-shot 学习

### 6. Bytedesk 集成 (`app/gateway/`)

- **职责**: 与 Bytedesk API 交互
- **功能**:
  - 发送消息
  - 创建工单
  - 转人工客服
  - 获取会话历史

## 数据流

```
用户消息
  ↓
Bytedesk Webhook
  ↓
FastAPI Gateway
  ↓
LangGraph 工作流
  ├─→ 意图识别
  ├─→ GraphRAG 检索 (Neo4j + Milvus)
  ├─→ GRPO 生成 (3 Agents + Critic)
  ├─→ 安全检测
  └─→ 工单创建 (可选)
  ↓
流式响应 (SSE)
  ↓
Bytedesk → 用户
```

## 关键技术决策

### 1. 为什么选择 LangGraph？

- **有状态工作流**: 法律咨询是典型的有向循环图（DAG）
- **条件路由**: 需要根据意图、评分等动态决定下一步
- **可观测性**: 可以追踪每个节点的执行状态

### 2. 为什么 GraphRAG？

- **结构化知识**: 法律条文之间有明确的引用、修订关系
- **精准检索**: 图遍历可以找到"间接相关"的法条
- **混合优势**: 向量检索保证语义相似度，图检索保证逻辑关联

### 3. 为什么 Training-Free GRPO？

- **成本低**: 不需要昂贵的模型微调
- **灵活性**: 可以快速调整 Agent 策略
- **可解释性**: 可以看到不同 Agent 的观点和 Critic 的评分

## 性能优化

### 1. 首字延迟优化

- **流式输出**: 使用 SSE 实现打字机效果
- **预检索**: 在用户输入时就开始检索
- **缓存**: 常见问题的回答缓存

### 2. 并发处理

- **异步 I/O**: 所有数据库操作使用 async/await
- **连接池**: Redis, Neo4j, Milvus 使用连接池
- **批处理**: 多个 Agent 并行生成

### 3. 数据库优化

- **Neo4j 索引**: 为常用查询字段创建索引
- **Milvus 索引**: 使用 HNSW 或 IVF_FLAT 索引
- **Redis 过期**: 短期记忆设置合理的过期时间

## 安全与合规

### 1. PII 过滤

- **Presidio**: 自动识别和脱敏个人信息
- **正则过滤**: 身份证、手机号、银行卡号

### 2. 内容风控

- **敏感词检测**: 关键词过滤
- **LLM 审核**: 使用 LLM 进行内容安全审核
- **转人工机制**: 高风险内容自动转人工

### 3. 数据隔离

- **多租户**: 依托 Bytedesk 的多租户架构
- **权限控制**: API Key 认证
- **日志脱敏**: 日志中不记录敏感信息

## 扩展性

### 1. 水平扩展

- **无状态服务**: FastAPI 服务可以多实例部署
- **数据库集群**: Neo4j, Milvus 支持集群模式
- **负载均衡**: 使用 Nginx 或 Kubernetes Service

### 2. 功能扩展

- **新 Agent**: 可以轻松添加新的生成 Agent
- **新数据源**: 可以接入更多法律数据库
- **新工作流**: LangGraph 支持动态添加节点

## 监控与运维

### 1. 日志

- **结构化日志**: 使用 loguru，输出 JSON 格式
- **日志级别**: DEBUG, INFO, WARNING, ERROR
- **日志聚合**: 可以接入 ELK 或 Loki

### 2. 指标

- **性能指标**: TTFT, 总响应时间, 并发数
- **业务指标**: 问题解决率, 转人工率, 用户满意度
- **系统指标**: CPU, 内存, GPU 使用率

### 3. 告警

- **错误率告警**: 当错误率超过阈值
- **延迟告警**: 当响应时间过长
- **资源告警**: 当资源使用率过高

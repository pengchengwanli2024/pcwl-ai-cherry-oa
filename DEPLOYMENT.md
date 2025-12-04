# 部署指南

## 前置要求

1. **Docker & Docker Compose** (推荐)
2. **Python 3.11+** (本地开发)
3. **Neo4j** (图数据库)
4. **Milvus** (向量数据库)
5. **Redis** (短期记忆)

## 快速部署（Docker Compose）

### 1. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，填写必要的配置
```

### 2. 启动服务

```bash
docker-compose up -d
```

这将启动：
- Redis (端口 6379)
- Neo4j (端口 7474, 7687)
- Milvus (端口 19530)
- AI 网关 (端口 8000)

### 3. 初始化 Neo4j 图谱

```bash
# 连接到 Neo4j
docker exec -it <neo4j_container> cypher-shell -u neo4j -p your_password

# 创建法律条文节点和关系
# (需要准备法律条文数据)
```

### 4. 导入法律文档到 Milvus

```python
# 使用 scripts/import_laws.py 导入法律文档
python scripts/import_laws.py
```

## 本地开发部署

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动依赖服务

```bash
# 使用 Docker Compose 只启动依赖服务
docker-compose up -d redis neo4j milvus
```

### 3. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env
```

### 4. 启动 AI 网关

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## 与 Bytedesk 集成

### 1. 配置 Bytedesk Webhook

在 Bytedesk 管理后台配置 Webhook URL：
```
http://your-ai-gateway:8000/webhook/bytedesk
```

### 2. 测试连接

```bash
curl -X POST http://localhost:8000/webhook/bytedesk \
  -H "Content-Type: application/json" \
  -d '{
    "thread_id": "test_123",
    "user_id": "user_456",
    "content": "我被公司辞退了，没有赔偿怎么办？",
    "client": "Web"
  }'
```

## 性能优化

### 1. GPU 加速（可选）

如果使用本地 LLM，需要 GPU 支持：

```dockerfile
# 在 Dockerfile 中使用 nvidia/cuda 基础镜像
FROM nvidia/cuda:11.8.0-runtime-ubuntu22.04
```

### 2. 并发配置

调整 `uvicorn` 工作进程数：

```bash
uvicorn app.main:app --workers 4
```

### 3. 数据库优化

- **Neo4j**: 创建适当的索引
- **Milvus**: 调整索引参数（IVF_FLAT, HNSW等）

## 监控与日志

### 查看日志

```bash
# Docker Compose
docker-compose logs -f ai-gateway

# 本地开发
# 日志会输出到控制台（使用 loguru）
```

### 健康检查

```bash
curl http://localhost:8000/health
```

## 故障排查

### 1. Neo4j 连接失败

- 检查 Neo4j 是否运行：`docker ps`
- 检查连接字符串：`bolt://localhost:7687`
- 验证用户名密码

### 2. Milvus 连接失败

- 检查 Milvus 和 etcd 是否运行
- 检查端口 19530 是否开放

### 3. LLM 调用失败

- 检查 API Key 是否正确
- 检查网络连接
- 查看日志中的错误信息

## 生产环境建议

1. **使用 HTTPS**: 配置 Nginx 反向代理和 SSL 证书
2. **数据库备份**: 定期备份 Neo4j 和 Milvus 数据
3. **监控告警**: 集成 Prometheus + Grafana
4. **日志聚合**: 使用 ELK 或 Loki
5. **负载均衡**: 使用 Kubernetes 或 Docker Swarm

"""
FastAPI 主入口
处理 Bytedesk Webhook 请求，启动 LangGraph 工作流
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
import json
import asyncio
from typing import AsyncGenerator

from app.config import settings
from app.gateway.webhook_handler import WebhookHandler
from app.gateway.bytedesk_client import BytedeskClient
from app.orchestration.graph import create_legal_consultation_graph

# 初始化 FastAPI 应用
app = FastAPI(
    title="安心 AI 法务系统",
    description="基于 Bytedesk + LangGraph + GraphRAG + GRPO",
    version="3.0.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化客户端
bytedesk_client = BytedeskClient(
    api_url=settings.bytedesk_api_url,
    api_key=settings.bytedesk_api_key
)

# 初始化工作流图
legal_graph = create_legal_consultation_graph()


@app.on_event("startup")
async def startup_event():
    """启动时初始化"""
    logger.info("安心 AI 法务系统启动中...")
    logger.info(f"LLM 模型: {settings.llm_model}")
    logger.info(f"Neo4j URI: {settings.neo4j_uri}")
    logger.info(f"Milvus: {settings.milvus_host}:{settings.milvus_port}")


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "version": "3.0.0",
        "llm_model": settings.llm_model
    }


@app.post("/webhook/bytedesk")
async def bytedesk_webhook(request: Request):
    """
    接收 Bytedesk Webhook 请求
    格式: {
        "thread_id": "t_12345",
        "user_id": "u_888",
        "content": "我被公司辞退了，没有赔偿怎么办？",
        "client": "Uniapp"
    }
    """
    try:
        body = await request.json()
        logger.info(f"收到 Bytedesk Webhook: {body}")
        
        # 验证 Webhook 签名（可选）
        # webhook_handler = WebhookHandler(settings.bytedesk_webhook_secret)
        # if not webhook_handler.verify_signature(request.headers, body):
        #     raise HTTPException(status_code=401, detail="Invalid signature")
        
        # 提取消息信息
        thread_id = body.get("thread_id")
        user_id = body.get("user_id")
        content = body.get("content")
        
        if not all([thread_id, user_id, content]):
            raise HTTPException(status_code=400, detail="Missing required fields")
        
        # 创建流式响应
        async def generate_response() -> AsyncGenerator[str, None]:
            """流式生成响应"""
            try:
                # 先发送"思考中"提示，确保首字延迟 < 1.5s
                yield f"data: {json.dumps({'type': 'thinking', 'content': '正在检索相关法律法规...'})}\n\n"
                await asyncio.sleep(0.1)
                
                # 启动 LangGraph 工作流
                initial_state = {
                    "thread_id": thread_id,
                    "user_id": user_id,
                    "user_message": content,
                    "messages": [],
                    "context": {},
                    "intent": None,
                    "needs_clarification": False
                }
                
                # 流式执行图
                async for event in legal_graph.astream(initial_state):
                    # 处理图执行事件
                    for node_name, node_output in event.items():
                        if node_name == "generate_response":
                            # 流式输出生成的内容
                            if "response" in node_output:
                                response_text = node_output["response"]
                                # 分段发送，实现打字机效果
                                for chunk in _chunk_text(response_text, chunk_size=10):
                                    yield f"data: {json.dumps({'type': 'content', 'content': chunk})}\n\n"
                                    await asyncio.sleep(0.05)
                        
                        elif node_name == "create_ticket":
                            # 工单创建事件
                            if "ticket_id" in node_output:
                                yield f"data: {json.dumps({'type': 'ticket_created', 'ticket_id': node_output['ticket_id']})}\n\n"
                        
                        elif node_name == "transfer_to_agent":
                            # 转人工事件
                            yield f"data: {json.dumps({'type': 'transfer', 'reason': node_output.get('reason', '')})}\n\n"
                
                # 发送完成信号
                yield f"data: {json.dumps({'type': 'done'})}\n\n"
                
            except Exception as e:
                logger.error(f"处理请求时出错: {e}")
                yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
        
        return StreamingResponse(
            generate_response(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            }
        )
        
    except Exception as e:
        logger.error(f"Webhook 处理失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def _chunk_text(text: str, chunk_size: int = 10) -> list[str]:
    """将文本分块，用于流式输出"""
    chunks = []
    for i in range(0, len(text), chunk_size):
        chunks.append(text[i:i + chunk_size])
    return chunks


@app.post("/api/v1/messages/send")
async def send_message(request: Request):
    """
    向 Bytedesk 发送消息（用于流式回复）
    """
    body = await request.json()
    thread_id = body.get("thread_id")
    content = body.get("content")
    stream = body.get("stream", False)
    
    if not thread_id or not content:
        raise HTTPException(status_code=400, detail="Missing thread_id or content")
    
    # 调用 Bytedesk API 发送消息
    result = await bytedesk_client.send_message(
        thread_id=thread_id,
        content=content,
        stream=stream
    )
    
    return result


@app.post("/api/v1/thread/{thread_id}/transfer_to_agent")
async def transfer_to_agent(thread_id: str, request: Request):
    """
    转人工客服
    """
    body = await request.json()
    reason = body.get("reason", "AI 无法处理")
    
    result = await bytedesk_client.transfer_to_agent(
        thread_id=thread_id,
        reason=reason
    )
    
    return result


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug
    )

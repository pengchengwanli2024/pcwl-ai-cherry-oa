"""
基础功能测试脚本
用于验证各个模块是否正常工作
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from loguru import logger


async def test_config():
    """测试配置加载"""
    logger.info("测试配置加载...")
    logger.info(f"LLM 模型: {settings.llm_model}")
    logger.info(f"Neo4j URI: {settings.neo4j_uri}")
    logger.info(f"Milvus Host: {settings.milvus_host}:{settings.milvus_port}")
    logger.info("✓ 配置加载成功")


async def test_redis():
    """测试 Redis 连接"""
    logger.info("测试 Redis 连接...")
    try:
        from app.memory.short_term import ShortTermMemory
        memory = ShortTermMemory()
        await memory.add_message("test_thread", "user", "测试消息")
        history = await memory.get_conversation_history("test_thread")
        logger.info(f"✓ Redis 连接成功，历史记录: {len(history)} 条")
    except Exception as e:
        logger.error(f"✗ Redis 连接失败: {e}")


async def test_neo4j():
    """测试 Neo4j 连接"""
    logger.info("测试 Neo4j 连接...")
    try:
        from app.graphrag.neo4j_client import get_neo4j_client
        client = get_neo4j_client()
        # 简单查询测试
        entities = await client.extract_entities("合同纠纷")
        logger.info(f"✓ Neo4j 连接成功，提取实体: {len(entities)} 个")
    except Exception as e:
        logger.error(f"✗ Neo4j 连接失败: {e}")


async def test_milvus():
    """测试 Milvus 连接"""
    logger.info("测试 Milvus 连接...")
    try:
        from app.graphrag.milvus_client import get_milvus_client
        client = get_milvus_client()
        # 简单搜索测试
        results = await client.search("劳动合同", top_k=1)
        logger.info(f"✓ Milvus 连接成功，检索结果: {len(results)} 个")
    except Exception as e:
        logger.error(f"✗ Milvus 连接失败: {e}")


async def test_pii_filter():
    """测试 PII 过滤"""
    logger.info("测试 PII 过滤...")
    try:
        from app.utils.pii_filter import PIIFilter
        filter = PIIFilter()
        test_text = "我的身份证号是 110101199001011234，手机号是 13800138000"
        filtered = filter.filter(test_text)
        logger.info(f"原始: {test_text}")
        logger.info(f"过滤后: {filtered}")
        logger.info("✓ PII 过滤测试成功")
    except Exception as e:
        logger.error(f"✗ PII 过滤测试失败: {e}")


async def main():
    """运行所有测试"""
    logger.info("=" * 50)
    logger.info("开始基础功能测试")
    logger.info("=" * 50)
    
    await test_config()
    await test_redis()
    await test_neo4j()
    await test_milvus()
    await test_pii_filter()
    
    logger.info("=" * 50)
    logger.info("测试完成")
    logger.info("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())

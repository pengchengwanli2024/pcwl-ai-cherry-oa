"""
导入法律条文到 Milvus 向量库
示例脚本
"""
import asyncio
from app.graphrag.milvus_client import get_milvus_client
from app.config import settings


async def import_laws():
    """导入法律条文"""
    client = get_milvus_client()
    
    # 示例法律条文数据
    sample_laws = [
        {
            "law_name": "民法典",
            "article": "第一千零七十九条",
            "content": "夫妻一方要求离婚的，可以由有关组织进行调解或者直接向人民法院提起离婚诉讼。人民法院审理离婚案件，应当进行调解；如果感情确已破裂，调解无效的，应当准予离婚。",
            "metadata": {
                "chapter": "婚姻家庭",
                "category": "离婚"
            }
        },
        {
            "law_name": "劳动合同法",
            "article": "第四十七条",
            "content": "经济补偿按劳动者在本单位工作的年限，每满一年支付一个月工资的标准向劳动者支付。六个月以上不满一年的，按一年计算；不满六个月的，向劳动者支付半个月工资的经济补偿。",
            "metadata": {
                "chapter": "劳动合同的解除和终止",
                "category": "经济补偿"
            }
        },
        # 可以添加更多法律条文
    ]
    
    # 插入文档
    success = await client.insert_documents(sample_laws)
    
    if success:
        print(f"成功导入 {len(sample_laws)} 条法律条文")
    else:
        print("导入失败")


if __name__ == "__main__":
    asyncio.run(import_laws())

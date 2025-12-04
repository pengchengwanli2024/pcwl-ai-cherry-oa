#!/usr/bin/env python3
"""
文档助手服务 - RAG功能，使用LangChain + LanceDB
"""

import sys
import json
import argparse
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

try:
    import fitz  # PyMuPDF
except ImportError:
    print("错误: 请先安装 pymupdf", file=sys.stderr)
    sys.exit(1)

try:
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain.embeddings import HuggingFaceEmbeddings
    from langchain.vectorstores import LanceDB
    from langchain.llms import LlamaCpp
    from langchain.chains import RetrievalQA
    import lancedb
except ImportError:
    print("错误: 请先安装依赖", file=sys.stderr)
    print("安装命令: pip install langchain lancedb sentence-transformers", file=sys.stderr)
    sys.exit(1)

DATA_DIR = Path(__file__).parent.parent.parent / "data"
DOCS_DIR = DATA_DIR / "documents"
VECTOR_DB_DIR = DATA_DIR / "vector_db"
MODELS_DIR = Path(__file__).parent.parent.parent / "models" / "embeddings"

DOCS_DIR.mkdir(parents=True, exist_ok=True)
VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)

# 全局变量
_vector_store = None
_qa_chain = None

def extract_text_from_pdf(pdf_path):
    """从PDF提取文本"""
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text
    except Exception as e:
        print(f"提取文本失败: {e}", file=sys.stderr)
        return None

def create_vector_store(documents):
    """创建向量数据库"""
    global _vector_store
    
    try:
        # 文本分割
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        texts = text_splitter.create_documents(documents)
        
        # 嵌入模型
        embeddings = HuggingFaceEmbeddings(
            model_name="BAAI/bge-small-en-v1.5",  # 使用较小的模型
            model_kwargs={'device': 'cpu'}
        )
        
        # 创建LanceDB向量存储
        db_path = str(VECTOR_DB_DIR / "documents.lancedb")
        table = lancedb.connect(db_path).create_table(
            "documents",
            data=[{"vector": embeddings.embed_query("test"), "text": "test", "id": "0"}],
            mode="overwrite"
        )
        
        _vector_store = LanceDB.from_documents(texts, embeddings, connection=table)
        return _vector_store
    except Exception as e:
        print(f"创建向量存储失败: {e}", file=sys.stderr)
        return None

def load_vector_store():
    """加载现有的向量数据库"""
    global _vector_store
    
    if _vector_store is not None:
        return _vector_store
    
    db_path = VECTOR_DB_DIR / "documents.lancedb"
    if not db_path.exists():
        return None
    
    try:
        embeddings = HuggingFaceEmbeddings(
            model_name="BAAI/bge-small-en-v1.5",
            model_kwargs={'device': 'cpu'}
        )
        
        table = lancedb.connect(str(db_path)).open_table("documents")
        _vector_store = LanceDB(embeddings, connection=table)
        return _vector_store
    except Exception as e:
        print(f"加载向量存储失败: {e}", file=sys.stderr)
        return None

def get_qa_chain():
    """获取QA链"""
    global _qa_chain
    
    if _qa_chain is not None:
        return _qa_chain
    
    vector_store = load_vector_store()
    if not vector_store:
        return None
    
    try:
        # 加载LLM（使用较小的模型）
        # 查找gguf文件
        llm_model_dir = Path(__file__).parent.parent.parent / "models" / "llm" / "Qwen_Qwen2.5-1.5B-Instruct-GGUF"
        gguf_files = list(llm_model_dir.glob("*.gguf")) if llm_model_dir.exists() else []
        
        if not gguf_files:
            print("警告: 未找到LLM模型，文档问答功能可能不可用", file=sys.stderr)
            return None
        
        llm = LlamaCpp(
            model_path=str(gguf_files[0]),
            n_ctx=2048,
            verbose=False
        )
        
        _qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=vector_store.as_retriever(search_kwargs={"k": 3})
        )
        return _qa_chain
    except Exception as e:
        print(f"创建QA链失败: {e}", file=sys.stderr)
        return None

def upload_document(file_path):
    """上传并索引文档"""
    if not Path(file_path).exists():
        return {"error": "文件不存在"}
    
    # 复制文件到文档目录
    import shutil
    doc_name = Path(file_path).name
    dest_path = DOCS_DIR / doc_name
    shutil.copy(file_path, dest_path)
    
    # 提取文本
    text = extract_text_from_pdf(str(dest_path))
    if not text:
        return {"error": "无法提取文本"}
    
    # 创建或更新向量存储
    vector_store = load_vector_store()
    if vector_store:
        # 添加新文档到现有存储
        # 这里简化处理，实际应该增量添加
        pass
    
    # 创建新的向量存储
    create_vector_store([text])
    
    return {"status": "success", "message": f"文档已索引: {doc_name}"}

def query_document(question):
    """基于文档提问"""
    qa_chain = get_qa_chain()
    if not qa_chain:
        return {"error": "向量数据库未初始化，请先上传文档"}
    
    try:
        result = qa_chain.run(question)
        return {"response": result}
    except Exception as e:
        return {"error": str(e)}

def list_documents():
    """列出已索引的文档"""
    docs = list(DOCS_DIR.glob("*.pdf"))
    return {
        "documents": [
            {"name": doc.name, "path": str(doc)}
            for doc in docs
        ]
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["upload", "query", "list"])
    parser.add_argument("--file_path", type=str, default="")
    parser.add_argument("--question", type=str, default="")
    
    args = parser.parse_args()
    
    if args.action == "upload":
        if not args.file_path:
            print(json.dumps({"error": "缺少file_path参数"}), file=sys.stderr)
            sys.exit(1)
        
        result = upload_document(args.file_path)
        print(json.dumps(result, ensure_ascii=False))
    
    elif args.action == "query":
        if not args.question:
            print(json.dumps({"error": "缺少question参数"}), file=sys.stderr)
            sys.exit(1)
        
        result = query_document(args.question)
        print(json.dumps(result, ensure_ascii=False))
    
    elif args.action == "list":
        result = list_documents()
        print(json.dumps(result, ensure_ascii=False))

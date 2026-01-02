"""
FastAPI 应用：流式 RAG 医学咨询接口
支持 Server-Sent Events (SSE) 和混合 JSON+文本流
"""

import json
import asyncio
import shutil
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
import os
import uuid
import datetime
from langchain_community.document_loaders import TextLoader, PyPDFLoader, UnstructuredMarkdownLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag_engine import search_with_evidence, check_and_init_db, add_documents, reset_vector_store
import models, database, auth
from routers import auth as auth_router, chat_history

UPLOAD_DIR = "documents"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# 初始化数据库
check_and_init_db()
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(
    title="智医链 API",
    description="全息健康助手 RAG 引擎",
    version="0.1.0"
)

app.include_router(auth_router.router)
app.include_router(chat_history.router)
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 请求/响应模型
class ChatQuery(BaseModel):
    question: str
    k: int = 3  # 检索文档数量


class Evidence(BaseModel):
    content: str
    source: str
    page: int
    score: float


class ChatResponse(BaseModel):
    question: str
    answer: str
    evidence: list[Evidence]


# 模拟 LLM 响应或调用智谱 AI
async def generate_llm_response(context: str, question: str) -> str:
    """
    调用 LLM 生成回答
    - 有上下文：基于医学知识库RAG回答
    - 无上下文：LLM自由发挥（问候、常识等）
    """
    # 打印调试信息
    print(f"📚 上下文长度: {len(context)} 字符")
    print(f"❓ 用户问题: {question}")

    # 调用智谱 AI LLM
    try:
        from langchain_zhipuai import ChatZhipuAI
        api_key = os.getenv("ZHIPUAI_API_KEY", "f0011393164246189dc20e73751ae4a4.2PBDMocoJ9IHzCMI")
        model_name = os.getenv("ZHIPUAI_MODEL", "glm-4-flash")

        if not api_key:
            raise ValueError("ZHIPUAI_API_KEY is not set")

        llm = ChatZhipuAI(
            api_key=api_key,
            model=model_name,
            temperature=0.7,
            max_tokens=1000
        )

        # 根据是否有上下文，构建不同的 Prompt
        if context and context.strip():
            # 有医学知识库上下文 → RAG模式
            prompt = f"""你是一位专业的医学知识助手。请根据以下医学知识库内容，准确、专业地回答患者的问题。

【重要】优先基于提供的医学知识库内容回答，如果知识库未覆盖该问题，可以补充你的医学常识。

医学知识库：
{context}

患者问题：{question}

请提供准确、易于理解的医学解释，并在回答中引用知识库来源。"""
        else:
            # 无相关医学知识 → 自由对话模式
            prompt = f"""你是智医链的医学知识助手。用户问了一个问题，但我在医学知识库中没有找到相关资料。

请你：
1. 如果是问候（如hello/你好），友好回应并介绍自己的能力
2. 如果是医学问题，基于你的医学常识回答，并提示用户上传相关文档可获得更精准答案
3. 如果是其他问题，礼貌回应并引导用户提问医学相关问题

用户问题：{question}"""

        print(f"🤖 调用智谱AI模型: {model_name}")

        # 流式调用
        has_content = False
        async for chunk in llm.astream(prompt):
            content = chunk.content
            if content:
                has_content = True
                yield content

        if not has_content:
            yield "AI 模型未返回内容，请稍后重试。"

    except Exception as e:
        print(f"⚠️ 智谱 AI 调用失败：{e}")
        import traceback
        traceback.print_exc()

        # 回退方案
        if context:
            fallback = f"根据医学知识库检索到的内容：\n\n{context[:300]}...\n\n（AI服务暂时不可用，以上为原始检索结果）"
        else:
            fallback = "抱歉，AI服务暂时不可用。请稍后重试或咨询专业医疗人士。"

        for char in fallback:
            yield char
            await asyncio.sleep(0.01)

        # 回退方案：使用上下文生成简单响应
        fallback_response = f"""根据检索到的医学知识库内容：

{context[:500]}...

针对您的问题"{question}"，建议参考以上医学资料。如需更详细的解答，请咨询专业医疗人士。

注意：由于AI服务暂时不可用，以上为检索到的原始医学文献内容。"""

        for char in fallback_response:
            yield char
            await asyncio.sleep(0.01)


async def generate_response_stream(
    question: str,
    k: int = 3,
    user: models.User = None,
    db: Session = None,
    session_id: str = None
):
    """
    生成混合流响应：先发送 JSON 证据，再发送流式文本
    """
    # 保存用户消息
    try:
        user_msg = models.ChatHistory(
            user_id=user.id,
            session_id=session_id,
            sender="user",
            message=question
        )
        db.add(user_msg)
        db.commit()
    except Exception as e:
        print(f"Failed to save user message: {e}")

    try:
        # 1. 检索证据
        print(f"🔍 开始 RAG 检索，问题: {question}, Top-K: {k}")
        context_text, evidence_list = await asyncio.to_thread(search_with_evidence, question, k=k)

        print(f"📊 检索结果: 找到 {len(evidence_list)} 条证据")
        print(f"📝 上下文长度: {len(context_text)} 字符")

        if not evidence_list:
            print("⚠️ 警告：未检索到任何相关文档！")

        # 2. 发送 JSON 证据（前端通过特殊前缀识别）
        evidence_json = json.dumps(evidence_list, ensure_ascii=False, indent=2)
        yield f"EVIDENCE_JSON:{evidence_json}\n\n"

        # 3. 生成并流式返回 LLM 回答
        yield "ANSWER_START:\n"
        print("🤖 开始生成 LLM 响应...")
        full_answer = ""
        async for chunk in generate_llm_response(context_text, question):
            full_answer += chunk
            yield chunk
        yield "\n:ANSWER_END"

        print(f"✅ LLM 响应完成，长度: {len(full_answer)} 字符")

        # 保存 AI 消息
        try:
            ai_msg = models.ChatHistory(
                user_id=user.id,
                session_id=session_id,
                sender="ai",
                message=full_answer
            )
            db.add(ai_msg)
            db.commit()
        except Exception as e:
            print(f"Failed to save AI message: {e}")

    except Exception as e:
        yield f"ERROR: {str(e)}"


@app.get("/")
async def root():
    """健康检查"""
    return {
        "status": "running",
        "service": "智医链 全息健康助手 v0.1.0",
        "endpoints": {
            "chat_stream": "/api/chat_stream",
            "docs": "/docs"
        }
    }


@app.post("/api/chat_stream")
async def chat_stream(
    body: ChatQuery,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db)
):
    """
    流式聊天接口（需要登录）

    响应格式：
    - 第一部分：EVIDENCE_JSON:{...}
    - 第二部分：ANSWER_START: ... :ANSWER_END

    使用 text/event-stream 媒体类型，前端可用 EventSource 或 fetch 监听
    """
    session_id = str(uuid.uuid4())
    return StreamingResponse(
        generate_response_stream(body.question, body.k, current_user, db, session_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@app.post("/api/chat")
async def chat(
    body: ChatQuery,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(database.get_db)
) -> ChatResponse:
    """
    非流式聊天接口（需要登录）
    """
    try:
        session_id = str(uuid.uuid4())

        # 保存用户消息
        user_msg = models.ChatHistory(
            user_id=current_user.id,
            session_id=session_id,
            sender="user",
            message=body.question
        )
        db.add(user_msg)
        db.commit()

        context_text, evidence_list = await asyncio.to_thread(search_with_evidence, body.question, body.k)

        # 收集 LLM 响应
        answer = ""
        async for chunk in generate_llm_response(context_text, body.question):
            answer += chunk

        # 保存 AI 消息
        ai_msg = models.ChatHistory(
            user_id=current_user.id,
            session_id=session_id,
            sender="ai",
            message=answer
        )
        db.add(ai_msg)
        db.commit()

        return ChatResponse(
            question=body.question,
            answer=answer,
            evidence=[Evidence(**ev) for ev in evidence_list]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    """系统健康检查"""
    return {
        "status": "SYSTEM NORMAL",
        "components": {
            "api": "online",
            "rag_engine": "online",
            "vector_db": "online"
        }
    }

@app.get("/api/documents")
async def get_documents(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """获取文档列表（需要登录）"""
    try:
        # 从数据库获取当前用户的文档
        docs = db.query(models.Document).filter(
            models.Document.user_id == current_user.id
        ).order_by(models.Document.upload_time.desc()).all()

        return [{
            "source": doc.filename,
            "chunks": doc.vector_count,
            "file_size": doc.file_size,
            "file_type": doc.file_type,
            "upload_time": doc.upload_time.isoformat(),
            "status": doc.status,
            "category": doc.category
        } for doc in docs]
    except Exception as e:
        print(f"获取文档列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取文档列表失败: {str(e)}")

@app.delete("/api/documents/{source}")
async def delete_document_endpoint(
    source: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """删除文档（仅限登录用户）"""
    from rag_engine import delete_document

    # 1. 检查数据库中是否存在且属于当前用户
    db_doc = db.query(models.Document).filter(
        models.Document.filename == source,
        models.Document.user_id == current_user.id
    ).first()

    if not db_doc:
        raise HTTPException(status_code=404, detail="文档未找到或无权删除")

    deleted_from_db = False
    deleted_from_vector = False
    deleted_physical = False

    # 2. 从数据库删除（立即）
    db.delete(db_doc)
    db.commit()
    deleted_from_db = True
    print(f"✅ 数据库记录已删除: {source}")

    # 3. 删除物理文件（快速）
    try:
        file_path = os.path.join(UPLOAD_DIR, source)
        if os.path.exists(file_path):
            os.remove(file_path)
            deleted_physical = True
            print(f"✅ 物理文件已删除: {source}")
    except Exception as e:
        print(f"⚠️ 物理文件删除失败: {e}")

    # 4. 异步删除向量（避免阻塞）
    async def async_delete_vector():
        try:
            await asyncio.to_thread(delete_document, source)
            print(f"✅ 向量库已删除: {source}")
        except Exception as e:
            print(f"⚠️ 向量库删除失败: {e}")

    # 启动后台任务，不等待完成
    asyncio.create_task(async_delete_vector())

    # 5. 立即返回成功响应
    return {
        "message": "文档删除成功",
        "details": {
            "database": deleted_from_db,
            "vector_store": "后台处理中",
            "physical_file": deleted_physical
        },
        "note": "向量库正在后台更新，可能需要几秒钟时间"
    }


@app.post("/api/admin/clear_vectors")
async def clear_vector_database(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """清空本地 Faiss 向量数据库，并将所有文档的向量计数和状态重置（需要登录）。"""
    try:
        removed_paths = []

        # 清空后端向量存储（删除目录并重建空目录）
        try:
            reset_vector_store()
            removed_paths.append("backend/faiss_db")
        except Exception as e:
            print(f"清空后端向量库失败: {e}")

        # 也尝试删除仓库根目录下的 faiss_db（如果存在）
        try:
            repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
            repo_db = os.path.join(repo_root, "faiss_db")
            if os.path.exists(repo_db):
                import shutil
                shutil.rmtree(repo_db)
                removed_paths.append("repo_root/faiss_db")
                print(f"✅ 已删除仓库级 faiss_db: {repo_db}")
        except Exception as e:
            print(f"清空仓库级 faiss_db 失败: {e}")

        # 将文档表的向量计数和状态重置为初始值
        all_docs = db.query(models.Document).all()
        for d in all_docs:
            d.vector_count = 0
            d.status = 'pending'
            d.error_message = None
        db.commit()

        return {
            "message": "向量库已清空，文档状态已重置",
            "documents_updated": len(all_docs),
            "removed_paths": removed_paths
        }
    except Exception as e:
        print(f"清空向量库失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def process_file(file_path: str):
    """处理上传的文件并向量化"""
    try:
        # 1. 加载文件
        if file_path.endswith(".pdf"):
            loader = PyPDFLoader(file_path)
        elif file_path.endswith(".md"):
            loader = UnstructuredMarkdownLoader(file_path)
        else:
            loader = TextLoader(file_path, encoding="utf-8")

        docs = loader.load()

        # 2. 分块
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        splits = text_splitter.split_documents(docs)

        # 3. 准备文档数据
        filename = os.path.basename(file_path)
        documents_data = []
        for split in splits:
            documents_data.append({
                "content": split.page_content,
                "source": filename,
                "page": split.metadata.get("page", 1)
            })

        # 4. 入库
        add_documents(documents_data)

        return {
            "filename": filename,
            "chunks": len(documents_data),
            "status": "success"
        }
    except Exception as e:
        print(f"File processing failed: {e}")
        raise e

@app.post("/api/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """上传并处理文档（需要登录）"""
    try:
        # 1. Determine safe filename and save file
        requested_name = file.filename
        print(f"📁 接收文件: {requested_name}")

        # If the same user already has a document with this filename, we'll overwrite/update it.
        existing_user_doc = db.query(models.Document).filter(
            models.Document.filename == requested_name,
            models.Document.user_id == current_user.id
        ).first()

        # If another user has the same filename, generate a unique filename to avoid DB unique constraint
        conflict_doc = db.query(models.Document).filter(models.Document.filename == requested_name).first()
        safe_name = requested_name
        if conflict_doc and (existing_user_doc is None):
            base, dot, ext = requested_name.rpartition('.')
            if dot:
                safe_name = f"{base}_{uuid.uuid4().hex[:8]}.{ext}"
            else:
                safe_name = f"{requested_name}_{uuid.uuid4().hex[:8]}"

        file_path = os.path.join(UPLOAD_DIR, safe_name)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        print(f"✅ 文件已保存: {file_path}")

        # 2. Save or update metadata in database
        if existing_user_doc:
            db_doc = existing_user_doc
            db_doc.original_name = requested_name
            db_doc.file_size = os.path.getsize(file_path)
            db_doc.file_type = requested_name.split('.')[-1].lower()
            db_doc.upload_time = datetime.datetime.utcnow()
            db_doc.status = 'processing'
            db_doc.vector_count = 0
            db_doc.error_message = None
            db.commit()
            db.refresh(db_doc)
            print(f"✅ 已更新现有文档元数据 (ID: {db_doc.id})")
        else:
            db_doc = models.Document(
                user_id=current_user.id,
                filename=safe_name,
                original_name=requested_name,
                file_size=os.path.getsize(file_path),
                file_type=requested_name.split('.')[-1].lower(),
                status='processing',
                category='General'
            )
            db.add(db_doc)
            db.commit()
            db.refresh(db_doc)
            print(f"✅ 文档元数据已保存到数据库 (ID: {db_doc.id})")

        # 3. 异步处理文档向量化
        print(f"🔄 开始向量化处理...")
        try:
            result = await asyncio.to_thread(process_file, file_path)
            print(f"✅ 向量化完成: {result}")

            # 4. 更新数据库状态
            db_doc.status = 'completed'
            db_doc.vector_count = result['chunks']
            db.commit()
            print(f"✅ 数据库状态已更新为 completed")

            return {"message": "上传并处理成功", "details": result}

        except Exception as e:
            # 向量化失败，更新数据库状态
            db_doc.status = 'error'
            db_doc.error_message = str(e)
            db.commit()
            raise e

    except FileNotFoundError as e:
        print(f"❌ 文件未找到: {e}")
        raise HTTPException(status_code=404, detail=f"文件未找到: {str(e)}")
    except ValueError as e:
        print(f"❌ 文件类型错误: {e}")
        raise HTTPException(status_code=400, detail=f"不支持的文件类型: {str(e)}")
    except Exception as e:
        print(f"❌ 处理失败: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")

@app.get("/api/documents/{source}/chunks")
async def get_chunks(source: str):
    """获取文档切片详情"""
    from rag_engine import get_document_chunks
    return get_document_chunks(source)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

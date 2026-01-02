r"""
RAG 引擎：带相似度评分的医学知识检索系统

所有测试通过即表示迁移成功！🎉```python app.py# 4. 启动服务python rag_engine.py# 3. 测试 RAG 引擎python -c "from langchain_community.embeddings import HuggingFaceBgeEmbeddings; e = HuggingFaceBgeEmbeddings(model_name='BAAI/bge-m3'); print(len(e.embed_query('测试')))"# 2. 测试嵌入pip list | grep -E "faiss|sentence-transformers|FlagEmbedding"# 1. 检查依赖```bash运行以下命令验证：## ✅ 验证迁移成功```pip install -r requirements.txt# 重新安装依赖git checkout HEAD -- rag_engine.py# 恢复旧的 rag_engine.pygit checkout HEAD -- requirements.txt# 恢复旧的 requirements.txtcd SmartMedChain/backend```bash如果需要回退：## 🔙 回滚到旧版本待实现...### 3. 混合检索（关键词+向量）待实现...### 2. 分布式检索待实现...### 1. 使用量化模型（节省内存）## 📚 进一步优化```pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118```bash如果返回 `False`，安装 CUDA 版本的 PyTorch：```python -c "import torch; print(torch.cuda.is_available())"```bash确认 PyTorch 支持 CUDA：### 问题 3：GPU 不可用```}    "batch_size": 8  # 减小批次    "normalize_embeddings": True,encode_kwargs = {```python减少批处理大小：### 问题 2：内存不足```python -c "from FlagEmbedding import BGEM3FlagModel; model = BGEM3FlagModel('BAAI/bge-m3')"export HF_ENDPOINT=https://hf-mirror.com# 使用镜像站点```bash### 问题 1：模型下载失败## 🐛 故障排除已创建的 ChromaDB 数据库不能直接迁移到 Faiss，需要重新导入。### 4. 兼容性首次运行会自动下载 BGE-M3 模型（约 2GB），需要稳定网络。### 3. 首次启动- Faiss 索引：约 4GB / 100万向量- BGE-M3 模型：约 2GB### 2. 磁盘空间- Faiss 索引：约 1GB RAM / 100万向量（1024维）- BGE-M3 模型：约 2GB RAM### 1. 内存需求## ⚠️ 注意事项| Faiss (GPU) | 100万条 | ~10ms || Faiss | 10万条 | ~5ms || ChromaDB | 10万条 | ~50ms ||--------|----------|----------------|| 数据库 | 索引大小 | 检索速度(Top 5) |### 检索速度| BGE-M3 | GPU | ~3s || BGE-M3 | CPU | ~20s || 智谱 embedding-3 | API | ~60s ||------|------|------|| 模型 | 设备 | 速度 |### 批量嵌入速度（1000条）| BGE-M3 | GPU | ~5ms || BGE-M3 | CPU | ~50ms || 智谱 embedding-3 | API | ~100ms ||------|------|------|| 模型 | 设备 | 速度 |### 嵌入速度（单条文本）## 📊 性能对比```}    "batch_size": 64  # 增加批次大小（需要更多内存）    "normalize_embeddings": True,encode_kwargs = {```python在 `rag_engine.py` 中：### 调整批处理大小```export EMBEDDING_DEVICE=cuda```bash或设置环境变量：```device = os.getenv("EMBEDDING_DEVICE", "cuda")  # 改为 cuda```python编辑 `rag_engine.py`，修改设备设置：### 使用 GPU 加速## 🔧 配置选项```  -d '{"question": "什么是心率变异性？", "k": 3}'  -H "Content-Type: application/json" \curl -X POST "http://localhost:8000/chat" \```bash### 7. 测试 API```python app.pycd SmartMedChain/backend```bash### 6. 启动后端服务按提示输入数据量（建议先测试 1000 条）。```python import_chimed_to_rag.pycd ../..```bash### 5. 导入 ChiMed 数据（如果使用）```RAG 引擎已准备就绪...✅ 已创建新的 Faiss 索引，添加 5 份文档ℹ️  尚未创建 Faiss 索引，将在添加文档时自动创建✅ 已使用 BGE-M3 嵌入模型（设备: cpu，维度: 1024）```预期输出：```python rag_engine.py# 测试 RAG 引擎```bash### 4. 测试新配置```cp -r chroma_db_embedding-3 chroma_db_embedding-3.backup# 备份 ChromaDB 数据```bash### 3. 备份旧数据（可选）模型会自动下载到 `~/.cache/huggingface/`，大小约 2GB。```python -c "from FlagEmbedding import BGEM3FlagModel; model = BGEM3FlagModel('BAAI/bge-m3'); print('✅ BGE-M3 模型已下载')"```bash### 2. 下载 BGE-M3 模型（首次运行自动下载）```pip install faiss-gpu```bash**注意：** 如果有 NVIDIA GPU，可安装 `faiss-gpu` 以获得更快速度：```pip install faiss-cpu sentence-transformers FlagEmbedding torch numpy# 或手动安装pip install -r requirements.txt# 安装新依赖cd SmartMedChain/backend```bash### 1. 安装新依赖## 🚀 迁移步骤| 成本 | 按量付费 | 完全免费 | 节省100% || API调用 | 需要 | 不需要 | 离线可用 || 向量数据库 | ChromaDB | Faiss | 5-10倍检索速度提升 || 嵌入维度 | 2048 | 1024 | 更快的检索速度 || 嵌入模型 | 智谱 embedding-3 | BGE-M3 | 本地运行，无API费用 ||------|--------|--------|------|| 项目 | 旧方案 | 新方案 | 改进 |## 🎯 迁移优势本指南说明如何将 SmartMedChain 从智谱 AI embedding-3 + ChromaDB 迁移到 BGE-M3 + Faiss。## 📋 概述使用 LangChain + Faiss + BGE-M3 Embeddings
"""

import os
import pickle
from typing import List, Tuple, Dict, Any
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

# 初始化 BGE-M3 嵌入模型
try:
    model_name = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
    device = os.getenv("EMBEDDING_DEVICE", "cpu")  # 可选: "cuda" 如果有GPU

    model_kwargs = {"device": device}
    encode_kwargs = {
        "normalize_embeddings": True,
        "batch_size": 32  # 批处理加速
    }

    embeddings = HuggingFaceEmbeddings(
        model_name=model_name,
        model_kwargs=model_kwargs,
        encode_kwargs=encode_kwargs
    )
    print(f"✅ 已使用 BGE-M3 嵌入模型（设备: {device}，维度: 1024）")
except Exception as e:
    print(f"❌ 错误: {e}")
    raise

# 初始化 Faiss 向量存储
DB_PATH = "./faiss_db"
INDEX_FILE = os.path.join(DB_PATH, "medical_knowledge.faiss")
DOCSTORE_FILE = os.path.join(DB_PATH, "medical_knowledge.pkl")
os.makedirs(DB_PATH, exist_ok=True)

# 加载或创建向量存储
try:
    if os.path.exists(INDEX_FILE) and os.path.exists(DOCSTORE_FILE):
        vector_store = FAISS.load_local(
            DB_PATH,
            embeddings,
            "medical_knowledge",
            allow_dangerous_deserialization=True
        )
        print(f"✅ 已加载现有 Faiss 索引")
    else:
        # 创建空的向量存储
        vector_store = None
        print("ℹ️  尚未创建 Faiss 索引，将在添加文档时自动创建")
except Exception as e:
    print(f"⚠️  加载索引失败: {e}，将创建新索引")
    vector_store = None

def reset_vector_store() -> None:
    """删除旧向量库并重建"""
    import shutil
    try:
        if os.path.exists(DB_PATH):
            shutil.rmtree(DB_PATH)
        os.makedirs(DB_PATH, exist_ok=True)
        global vector_store
        vector_store = None
        print("✅ 已重建向量库目录")
    except Exception as e:
        print(f"❌ 重建向量库失败: {e}")


def retrieve_with_scores(query: str, k: int = 5, similarity_threshold: float = 60.0) -> Tuple[str, List[Dict[str, Any]]]:
    """
    执行相似度搜索并返回证据清单

    Args:
        query: 用户查询
        k: 返回结果数量
        similarity_threshold: 相似度阈值（0-100），低于此值的结果将被过滤

    Returns:
        (context_text, evidence_list)
        - context_text: 合并的文档内容，用于 Prompt
        - evidence_list: 元数据列表（含相似度分数、来源等）
    """
    global vector_store

    if vector_store is None:
        print("⚠️ 向量存储未初始化，请先上传文档")
        return "", []

    try:
        print(f"🔍 开始检索: '{query}', Top-{k}, 阈值: {similarity_threshold}%")
        results = vector_store.similarity_search_with_score(query, k=k)
        print(f"✅ 检索完成，找到 {len(results)} 条结果")
    except Exception as e:
        print(f"❌ 检索失败: {e}")
        import traceback
        traceback.print_exc()
        return "", []

    evidence_list = []
    context_text = ""
    filtered_count = 0

    for doc, score in results:
        # Faiss 返回 L2 距离，值越小越相似
        # BGE-M3 嵌入已经归一化，L2距离范围在 [0, 2]
        # 转换为相似度百分比: similarity = (1 - distance/2) * 100
        # 这样 distance=0 时 similarity=100%, distance=2 时 similarity=0%
        normalized_distance = min(score / 2.0, 1.0)  # 限制在 [0, 1]
        similarity = float((1 - normalized_distance) * 100)

        # 打印调试信息
        print(f"🔍 检索结果: L2距离={score:.4f}, 相似度={similarity:.2f}%, 来源={doc.metadata.get('source', '未知')}")

        # 相似度过滤
        if similarity < similarity_threshold:
            filtered_count += 1
            print(f"   ⚠️ 相似度过低({similarity:.2f}% < {similarity_threshold}%)，已过滤")
            continue

        evidence = {
            "content": doc.page_content[:200],
            "source": doc.metadata.get("source", "未知来源"),
            "page": doc.metadata.get("page", 1),
            "score": round(similarity, 2),
            "full_content": doc.page_content
        }
        evidence_list.append(evidence)
        context_text += f"[来源: {evidence['source']} 第{evidence['page']}页 | 相似度: {similarity:.1f}%]\n{doc.page_content}\n\n"

    if filtered_count > 0:
        print(f"✂️ 已过滤 {filtered_count} 条低相似度结果，保留 {len(evidence_list)} 条")

    return context_text, evidence_list


def add_documents(documents: List[Dict[str, Any]]) -> None:
    """
    将文档添加到向量数据库

    Args:
        documents: 文档列表，每项包含 'content' 和可选的 'source', 'page'
    """
    global vector_store

    docs_to_add = [
        Document(
            page_content=doc["content"],
            metadata={
                "source": doc.get("source", "unknown"),
                "page": doc.get("page", 1)
            }
        )
        for doc in documents
    ]

    if docs_to_add:
        try:
            if vector_store is None:
                # 首次创建索引
                vector_store = FAISS.from_documents(docs_to_add, embeddings)
                print(f"✅ 已创建新的 Faiss 索引，添加 {len(docs_to_add)} 份文档")
            else:
                # 添加到现有索引
                vector_store.add_documents(docs_to_add)
                print(f"✅ 已添加 {len(docs_to_add)} 份文档到现有索引")

            # 保存索引
            vector_store.save_local(DB_PATH, "medical_knowledge")
            print(f"✅ 已保存索引到 {DB_PATH}")
        except Exception as e:
            print(f"❌ 添加文档失败: {e}")


def get_indexed_documents() -> List[Dict[str, Any]]:
    """获取所有已索引的文档列表"""
    global vector_store

    if vector_store is None:
        return []

    try:
        # Faiss 通过 docstore 获取所有文档
        docstore = vector_store.docstore
        docs_map = {}

        for doc_id in vector_store.index_to_docstore_id.values():
            doc = docstore.search(doc_id)
            if doc:
                source = doc.metadata.get("source", "unknown")
                if source not in docs_map:
                    docs_map[source] = {"source": source, "chunks": 0}
                docs_map[source]["chunks"] += 1

        return list(docs_map.values())
    except Exception as e:
        print(f"获取文档列表失败: {e}")
        return []


def delete_document(source: str) -> bool:
    """根据文件名删除文档（优化版：批量处理）"""
    global vector_store

    if vector_store is None:
        print(f"⚠️ 向量库未初始化，无需删除")
        return True

    try:
        import time
        start_time = time.time()

        # Faiss 不支持直接删除，需要重建索引
        # 获取所有文档，过滤掉要删除的，然后重建
        docstore = vector_store.docstore
        remaining_docs = []
        total_docs = len(vector_store.index_to_docstore_id)
        deleted_count = 0

        print(f"🔍 开始扫描向量库，总文档数: {total_docs}")

        # 批量处理，避免内存溢出
        for idx, doc_id in enumerate(vector_store.index_to_docstore_id.values()):
            doc = docstore.search(doc_id)
            if doc:
                if doc.metadata.get("source") == source:
                    deleted_count += 1
                else:
                    remaining_docs.append(doc)

            # 每处理1000条打印一次进度
            if (idx + 1) % 1000 == 0:
                print(f"📊 已扫描: {idx + 1}/{total_docs} ({(idx+1)/total_docs*100:.1f}%)")

        print(f"✅ 扫描完成，匹配到 {deleted_count} 条待删除记录")

        if remaining_docs:
            print(f"🔄 开始重建索引，剩余文档: {len(remaining_docs)}")
            # 重建索引
            vector_store = FAISS.from_documents(remaining_docs, embeddings)
            vector_store.save_local(DB_PATH, "medical_knowledge")
            elapsed = time.time() - start_time
            print(f"✅ 索引重建完成，耗时: {elapsed:.2f}秒，已删除 {deleted_count} 条记录")
            return True
        else:
            # 所有文档都被删除，重置索引
            print(f"🗑️ 所有文档已清空，重置向量库")
            vector_store = None
            import shutil
            if os.path.exists(DB_PATH):
                shutil.rmtree(DB_PATH)
            os.makedirs(DB_PATH, exist_ok=True)
            elapsed = time.time() - start_time
            print(f"✅ 向量库已重置，耗时: {elapsed:.2f}秒")
            return True
    except Exception as e:
        print(f"❌ 删除文档失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def get_document_chunks(source: str) -> List[Dict[str, Any]]:
    """获取指定文档的所有切片"""
    global vector_store

    if vector_store is None:
        return []

    try:
        docstore = vector_store.docstore
        chunks = []

        for doc_id in vector_store.index_to_docstore_id.values():
            doc = docstore.search(doc_id)
            if doc and doc.metadata.get("source") == source:
                chunks.append({
                    "id": doc_id,
                    "content": doc.page_content,
                    "metadata": doc.metadata
                })

        return chunks
    except Exception as e:
        print(f"获取文档切片失败: {e}")
        return []

def init_sample_data() -> None:
    """初始化示例医学知识文档"""
    sample_docs = [
        {
            "content": "心率变异性(HRV)是指相邻心拍之间时间间隔的变化。正常成人静息时心率为60-100次/分钟。心率变异性反映了自主神经系统的功能状态，可用于评估交感和副交感神经的平衡。",
            "source": "临床心脏病学指南.txt",
            "page": 42
        },
        {
            "content": "高血压是指收缩压≥140 mmHg和/或舒张压≥90 mmHg。原发性高血压占95%，继发性高血压占5%。高血压的危险因素包括年龄、性别、家族史、肥胖、高钠饮食等。",
            "source": "内科学第14版.txt",
            "page": 156
        },
        {
            "content": "心肌梗死后，患者需要进行长期的预防性药物治疗，包括他汀类药物、β受体阻滞剂、ACE抑制剂等。康复训练应在医生监督下进行，逐步恢复体力。",
            "source": "心脏康复指南2023.txt",
            "page": 78
        },
        {
            "content": "糖尿病患者的血糖管理目标：空腹血糖90-130 mg/dL，餐后血糖<180 mg/dL，HbA1c <7%。长期血糖控制不良会导致微血管和大血管并发症。",
            "source": "糖尿病管理手册.txt",
            "page": 34
        },
        {
            "content": "肺功能检查包括FEV1(一秒钟用力呼气容积)、FVC(用力肺活量)等指标。FEV1/FVC<70%提示气流阻塞，常见于COPD和哮喘患者。",
            "source": "呼吸系统疾病诊疗手册.txt",
            "page": 89
        }
    ]
    try:
        add_documents(sample_docs)
        print("示例医学知识库已初始化")
    except Exception as e:
        print(f"初始化知识库失败: {e}")

def check_and_init_db() -> None:
    """检查数据库并在必要时初始化示例数据"""
    global vector_store

    try:
        if vector_store is None:
            init_sample_data()
        else:
            result = vector_store.similarity_search("心率", k=1)
            if not result:
                init_sample_data()
    except Exception as e:
        print(f"数据库检查失败: {e}")
        init_sample_data()


def search_with_evidence(query: str, k: int = 5, similarity_threshold: float = 60.0) -> Tuple[str, List[Dict[str, Any]]]:
    """
    兼容性函数：调用 retrieve_with_scores
    用于保持与现有 API 的兼容性

    Args:
        query: 查询字符串
        k: 返回结果数量
        similarity_threshold: 相似度阈值（默认60%）
    """
    return retrieve_with_scores(query, k, similarity_threshold)


def get_embedding_analysis(query: str, k: int = 5, similarity_threshold: float = 60.0) -> Dict[str, Any]:
    """
    为前端可视化返回嵌入空间分析数据。

    返回字段:
      - query_embedding: 用户问题的向量
      - doc_embeddings: 所有已索引文档的向量列表
      - doc_metadatas: 对应文档的 metadata 列表
      - doc_contents: 对应文档的文本内容列表
      - topk_embeddings / topk_metadatas / topk_contents / topk_similarities: Top-k 检索结果
      - similarities: 所有文档相对于 query 的相似度列表 (cosine, -1..1)
      - similarity_hist: 直方图数据 {hist, bin_edges}
      - doc_coords_2d / query_coord_2d: PCA 降维后的二维坐标
    """
    global vector_store, embeddings
    result: Dict[str, Any] = {}

    if vector_store is None:
        return result

    # 局部导入以避免额外的全局依赖问题
    import numpy as np
    from sklearn.decomposition import PCA

    # 从 docstore 收集所有文档文本与元数据
    docstore = vector_store.docstore
    doc_ids = list(vector_store.index_to_docstore_id.values())
    doc_contents: List[str] = []
    doc_metadatas: List[Dict[str, Any]] = []

    for doc_id in doc_ids:
        doc = docstore.search(doc_id)
        if doc:
            doc_contents.append(doc.page_content)
            doc_metadatas.append(doc.metadata)

    if not doc_contents:
        return result

    # 计算嵌入（批量）
    try:
        doc_embeddings = embeddings.embed_documents(doc_contents)
    except Exception:
        # 退回到逐条计算（更慢）
        doc_embeddings = [embeddings.embed_query(c) for c in doc_contents]

    doc_embeddings = np.array(doc_embeddings)

    # 用户问题 embedding
    query_emb = np.array(embeddings.embed_query(query))

    # 计算余弦相似度（范围 -1..1）
    def cosine_similarity_matrix(q: np.ndarray, M: np.ndarray) -> np.ndarray:
        q_norm = np.linalg.norm(q)
        M_norm = np.linalg.norm(M, axis=1)
        # 防止除零
        M_norm[M_norm == 0] = 1e-12
        if q_norm == 0:
            q_norm = 1e-12
        sims = (M @ q) / (M_norm * q_norm)
        return sims

    similarities = cosine_similarity_matrix(query_emb, doc_embeddings)

    # top-k 索引
    topk_idx = np.argsort(similarities)[::-1][:k]
    topk_embeddings = doc_embeddings[topk_idx].tolist()
    topk_metadatas = [doc_metadatas[i] for i in topk_idx]
    topk_contents = [doc_contents[i] for i in topk_idx]
    topk_similarities = [float(similarities[i]) for i in topk_idx]

    # 直方图（使用 -1..1 范围）
    hist, bin_edges = np.histogram(similarities, bins=20, range=(-1.0, 1.0))

    # PCA 降维到 2D（包含 query）
    try:
        pca = PCA(n_components=2)
        stacked = np.vstack([doc_embeddings, query_emb])
        coords_2d = pca.fit_transform(stacked)
        doc_coords_2d = coords_2d[:-1].tolist()
        query_coord_2d = coords_2d[-1].tolist()
    except Exception:
        doc_coords_2d = []
        query_coord_2d = []

    result = {
        "query_embedding": query_emb.tolist(),
        "doc_embeddings": doc_embeddings.tolist(),
        "doc_metadatas": doc_metadatas,
        "doc_contents": doc_contents,
        "topk_embeddings": topk_embeddings,
        "topk_metadatas": topk_metadatas,
        "topk_contents": topk_contents,
        "topk_similarities": topk_similarities,
        "similarities": [float(x) for x in similarities.tolist()],
        "similarity_hist": {"hist": hist.tolist(), "bin_edges": bin_edges.tolist()},
        "doc_coords_2d": doc_coords_2d,
        "query_coord_2d": query_coord_2d,
        "doc_ids": doc_ids,
    }

    return result


if __name__ == "__main__":
    check_and_init_db()
    print("RAG 引擎已准备就绪")

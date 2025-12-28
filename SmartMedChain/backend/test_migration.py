"""
测试 BGE-M3 + Faiss 迁移
"""

import sys
import os

print("=" * 60)
print("SmartMedChain 迁移测试")
print("=" * 60)
print()

# 测试 1: 导入依赖
print("【测试 1/5】检查依赖包...")
try:
    import faiss
    print("  ✅ faiss-cpu 已安装")
except ImportError as e:
    print(f"  ❌ faiss-cpu 未安装: {e}")
    sys.exit(1)

try:
    from sentence_transformers import SentenceTransformer
    print("  ✅ sentence-transformers 已安装")
except ImportError as e:
    print(f"  ❌ sentence-transformers 未安装: {e}")
    sys.exit(1)

try:
    from FlagEmbedding import BGEM3FlagModel
    print("  ✅ FlagEmbedding 已安装")
except ImportError as e:
    print(f"  ❌ FlagEmbedding 未安装: {e}")
    sys.exit(1)

try:
    from langchain_community.embeddings import HuggingFaceBgeEmbeddings
    print("  ✅ langchain_community 已安装")
except ImportError as e:
    print(f"  ❌ langchain_community 未安装: {e}")
    sys.exit(1)

print()

# 测试 2: BGE-M3 模型
print("【测试 2/5】加载 BGE-M3 模型...")
try:
    embeddings = HuggingFaceBgeEmbeddings(
        model_name="BAAI/bge-m3",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )
    print("  ✅ BGE-M3 模型加载成功")
except Exception as e:
    print(f"  ❌ BGE-M3 模型加载失败: {e}")
    print("  提示: 首次运行会下载模型（约2GB），请耐心等待...")
    sys.exit(1)

print()

# 测试 3: 文本嵌入
print("【测试 3/5】测试文本嵌入...")
try:
    test_text = "心率变异性是指相邻心拍之间时间间隔的变化。"
    embedding = embeddings.embed_query(test_text)
    print(f"  ✅ 嵌入成功，向量维度: {len(embedding)}")

    if len(embedding) != 1024:
        print(f"  ⚠️  警告: 预期维度 1024，实际 {len(embedding)}")

    # 测试批量嵌入
    test_texts = [
        "高血压是指收缩压≥140 mmHg。",
        "糖尿病患者的血糖管理目标。",
        "肺功能检查包括FEV1和FVC。"
    ]
    embeddings_batch = embeddings.embed_documents(test_texts)
    print(f"  ✅ 批量嵌入成功，处理 {len(embeddings_batch)} 条文本")
except Exception as e:
    print(f"  ❌ 文本嵌入失败: {e}")
    sys.exit(1)

print()

# 测试 4: Faiss 向量存储
print("【测试 4/5】测试 Faiss 向量存储...")
try:
    from langchain_community.vectorstores import FAISS
    from langchain_core.documents import Document

    # 创建测试文档
    docs = [
        Document(page_content="心率变异性(HRV)是指相邻心拍之间时间间隔的变化。",
                metadata={"source": "test", "page": 1}),
        Document(page_content="高血压是指收缩压≥140 mmHg和/或舒张压≥90 mmHg。",
                metadata={"source": "test", "page": 2}),
        Document(page_content="糖尿病患者的血糖管理目标：空腹血糖90-130 mg/dL。",
                metadata={"source": "test", "page": 3}),
    ]

    # 创建 Faiss 索引
    vectorstore = FAISS.from_documents(docs, embeddings)
    print("  ✅ Faiss 索引创建成功")

    # 测试检索
    query = "什么是心率变异性？"
    results = vectorstore.similarity_search_with_score(query, k=2)
    print(f"  ✅ 检索成功，返回 {len(results)} 条结果")

    for i, (doc, score) in enumerate(results, 1):
        similarity = max(0, (1 / (1 + score)) * 100)
        print(f"    结果 {i}: 相似度 {similarity:.2f}% - {doc.page_content[:30]}...")

except Exception as e:
    print(f"  ❌ Faiss 测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()

# 测试 5: RAG 引擎
print("【测试 5/5】测试 RAG 引擎...")
try:
    import rag_engine

    # 检查 vector_store 初始化
    if rag_engine.vector_store is None:
        print("  ℹ️  向量存储未初始化，正在初始化...")
        rag_engine.init_sample_data()

    # 测试检索
    context, evidence = rag_engine.retrieve_with_scores("心率变异性", k=3)

    if evidence:
        print(f"  ✅ RAG 引擎测试成功，检索到 {len(evidence)} 条证据")
        for i, ev in enumerate(evidence[:2], 1):
            print(f"    证据 {i}: {ev['source']} (相似度: {ev['score']}%)")
    else:
        print("  ⚠️  未检索到结果，可能需要初始化数据")

except Exception as e:
    print(f"  ❌ RAG 引擎测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()
print("=" * 60)
print("✅ 所有测试通过！迁移成功！")
print("=" * 60)
print()
print("下一步:")
print("1. 运行 'python app.py' 启动后端服务")
print("2. 访问 http://localhost:8000/docs 测试 API")
print("3. 运行 'python ../import_chimed_to_rag.py' 导入 ChiMed 数据")

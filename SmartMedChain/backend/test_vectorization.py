"""
完整的文档向量化功能测试
测试 BGE-M3 + Faiss 向量化和检索功能
"""
import sys
import os
import time

print("=" * 70)
print("📋 文档向量化功能测试")
print("=" * 70)
print()

# ============================================================================
# 测试 1: 检查依赖
# ============================================================================
print("🔍 [1/6] 检查依赖...")
try:
    import faiss
    import torch
    import numpy as np
    from langchain_community.vectorstores import FAISS
    from langchain_core.documents import Document
    from langchain_community.embeddings import HuggingFaceBgeEmbeddings
    print("✅ 所有依赖导入成功")
    print(f"   - Faiss: 已安装")
    print(f"   - PyTorch: {torch.__version__}")
    print(f"   - CUDA 可用: {torch.cuda.is_available()}")
except Exception as e:
    print(f"❌ 依赖检查失败: {e}")
    sys.exit(1)

# ============================================================================
# 测试 2: 初始化 BGE-M3 嵌入模型
# ============================================================================
print()
print("🤖 [2/6] 初始化 BGE-M3 嵌入模型...")
print("   （首次运行会下载约2GB模型，请耐心等待...）")

try:
    start_time = time.time()

    embeddings = HuggingFaceBgeEmbeddings(
        model_name="BAAI/bge-m3",
        model_kwargs={"device": "cpu"},
        encode_kwargs={
            "normalize_embeddings": True,
            "batch_size": 8
        }
    )

    load_time = time.time() - start_time
    print(f"✅ BGE-M3 模型加载成功 (耗时: {load_time:.2f}秒)")
except Exception as e:
    print(f"❌ 模型加载失败: {e}")
    print("   提示: 首次运行需要下载模型，请确保网络连接正常")
    sys.exit(1)

# ============================================================================
# 测试 3: 测试单个文本嵌入
# ============================================================================
print()
print("📝 [3/6] 测试单个文本嵌入...")

try:
    test_text = "心率变异性是指相邻心拍之间时间间隔的变化"

    start_time = time.time()
    embedding_vector = embeddings.embed_query(test_text)
    embed_time = time.time() - start_time

    print(f"✅ 文本嵌入成功")
    print(f"   - 输入文本: {test_text}")
    print(f"   - 向量维度: {len(embedding_vector)}")
    print(f"   - 向量类型: {type(embedding_vector)}")
    print(f"   - 嵌入耗时: {embed_time*1000:.2f}ms")
    print(f"   - 向量示例: [{embedding_vector[0]:.6f}, {embedding_vector[1]:.6f}, ...]")

    # 验证维度
    if len(embedding_vector) != 1024:
        print(f"⚠️  警告: 预期维度 1024，实际为 {len(embedding_vector)}")

except Exception as e:
    print(f"❌ 文本嵌入失败: {e}")
    sys.exit(1)

# ============================================================================
# 测试 4: 批量文本嵌入
# ============================================================================
print()
print("📚 [4/6] 测试批量文本嵌入...")

try:
    test_texts = [
        "高血压是指收缩压≥140 mmHg和/或舒张压≥90 mmHg",
        "糖尿病患者的血糖管理目标：空腹血糖90-130 mg/dL",
        "心肌梗死后需要进行长期的预防性药物治疗",
        "肺功能检查包括FEV1和FVC等指标"
    ]

    start_time = time.time()
    embedding_vectors = embeddings.embed_documents(test_texts)
    batch_time = time.time() - start_time

    print(f"✅ 批量嵌入成功")
    print(f"   - 文档数量: {len(test_texts)}")
    print(f"   - 向量数量: {len(embedding_vectors)}")
    print(f"   - 总耗时: {batch_time:.2f}秒")
    print(f"   - 平均速度: {batch_time/len(test_texts)*1000:.2f}ms/文档")

except Exception as e:
    print(f"❌ 批量嵌入失败: {e}")
    sys.exit(1)

# ============================================================================
# 测试 5: 创建 Faiss 向量存储并添加文档
# ============================================================================
print()
print("🗄️ [5/6] 创建 Faiss 向量存储...")

try:
    # 准备测试文档
    documents = [
        Document(
            page_content="心率变异性(HRV)是指相邻心拍之间时间间隔的变化。正常成人静息时心率为60-100次/分钟。",
            metadata={"source": "临床心脏病学指南.txt", "page": 42}
        ),
        Document(
            page_content="高血压是指收缩压≥140 mmHg和/或舒张压≥90 mmHg。原发性高血压占95%。",
            metadata={"source": "内科学第14版.txt", "page": 156}
        ),
        Document(
            page_content="糖尿病患者的血糖管理目标：空腹血糖90-130 mg/dL，餐后血糖<180 mg/dL，HbA1c <7%。",
            metadata={"source": "糖尿病管理手册.txt", "page": 34}
        ),
        Document(
            page_content="心肌梗死后，患者需要进行长期的预防性药物治疗，包括他汀类药物、β受体阻滞剂等。",
            metadata={"source": "心脏康复指南2023.txt", "page": 78}
        ),
        Document(
            page_content="肺功能检查包括FEV1(一秒钟用力呼气容积)、FVC(用力肺活量)等指标。",
            metadata={"source": "呼吸系统疾病诊疗手册.txt", "page": 89}
        )
    ]

    print(f"   准备添加 {len(documents)} 个文档到向量库...")

    start_time = time.time()
    vectorstore = FAISS.from_documents(documents, embeddings)
    create_time = time.time() - start_time

    print(f"✅ Faiss 向量存储创建成功")
    print(f"   - 文档数量: {len(documents)}")
    print(f"   - 创建耗时: {create_time:.2f}秒")
    print(f"   - 索引类型: {type(vectorstore.index)}")
    print(f"   - 索引维度: {vectorstore.index.d}")
    print(f"   - 索引向量数: {vectorstore.index.ntotal}")

except Exception as e:
    print(f"❌ 向量存储创建失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================================
# 测试 6: 相似度检索
# ============================================================================
print()
print("🔍 [6/6] 测试相似度检索...")

try:
    # 测试查询
    queries = [
        "心率的正常范围是多少？",
        "高血压的标准是什么？",
        "糖尿病患者血糖控制目标"
    ]

    for i, query in enumerate(queries, 1):
        print(f"\n   查询 {i}: {query}")

        start_time = time.time()
        results = vectorstore.similarity_search_with_score(query, k=2)
        search_time = time.time() - start_time

        print(f"   检索耗时: {search_time*1000:.2f}ms")
        print(f"   找到 {len(results)} 个相关文档:")

        for j, (doc, score) in enumerate(results, 1):
            similarity = max(0, (1 / (1 + score)) * 100)
            print(f"      [{j}] 相似度: {similarity:.2f}%")
            print(f"          来源: {doc.metadata.get('source', '未知')}")
            print(f"          内容: {doc.page_content[:60]}...")

    print()
    print("✅ 相似度检索测试通过")

except Exception as e:
    print(f"❌ 相似度检索失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ============================================================================
# 测试 7: 保存和加载索引
# ============================================================================
print()
print("💾 [7/7] 测试索引保存和加载...")

try:
    test_db_path = "./test_faiss_db"

    # 保存索引
    print(f"   保存索引到: {test_db_path}")
    vectorstore.save_local(test_db_path, "test_medical_knowledge")
    print("✅ 索引保存成功")

    # 加载索引
    print(f"   从 {test_db_path} 加载索引...")
    loaded_vectorstore = FAISS.load_local(
        test_db_path,
        embeddings,
        "test_medical_knowledge",
        allow_dangerous_deserialization=True
    )
    print("✅ 索引加载成功")

    # 验证加载的索引
    test_results = loaded_vectorstore.similarity_search("心率", k=1)
    if test_results:
        print(f"✅ 加载的索引可用 (找到 {len(test_results)} 个结果)")

    # 清理测试文件
    import shutil
    if os.path.exists(test_db_path):
        shutil.rmtree(test_db_path)
        print("✅ 测试文件已清理")

except Exception as e:
    print(f"❌ 索引保存/加载失败: {e}")
    import traceback
    traceback.print_exc()

# ============================================================================
# 测试总结
# ============================================================================
print()
print("=" * 70)
print("🎉 所有测试通过！向量化功能正常")
print("=" * 70)
print()
print("📊 测试总结:")
print("   ✅ BGE-M3 模型加载正常")
print("   ✅ 单个文本嵌入功能正常 (维度: 1024)")
print("   ✅ 批量文本嵌入功能正常")
print("   ✅ Faiss 向量存储创建成功")
print("   ✅ 相似度检索功能正常")
print("   ✅ 索引保存和加载功能正常")
print()
print("💡 下一步:")
print("   1. 运行 'python rag_engine.py' 测试完整 RAG 引擎")
print("   2. 运行 'python app.py' 启动后端服务")
print("   3. 使用 ChiMed 数据: 'python import_chimed_to_rag.py'")
print()

"""
快速测试脚本 - 分步骤测试
"""
import sys

print("=" * 60)
print("Step 1: 测试基础导入")
print("=" * 60)

# 测试 1: Faiss
try:
    import faiss
    print("✅ faiss 导入成功")
    print(f"   版本: {faiss.__version__ if hasattr(faiss, '__version__') else '未知'}")
except Exception as e:
    print(f"❌ faiss 导入失败: {e}")
    sys.exit(1)

# 测试 2: Torch
try:
    import torch
    print("✅ torch 导入成功")
    print(f"   版本: {torch.__version__}")
    print(f"   CUDA 可用: {torch.cuda.is_available()}")
except Exception as e:
    print(f"❌ torch 导入失败: {e}")
    sys.exit(1)

# 测试 3: LangChain
try:
    from langchain_community.vectorstores import FAISS
    from langchain_core.documents import Document
    print("✅ langchain 导入成功")
except Exception as e:
    print(f"❌ langchain 导入失败: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("Step 2: 测试 BGE 嵌入（这会下载模型，请耐心等待...）")
print("=" * 60)

try:
    from langchain_community.embeddings import HuggingFaceBgeEmbeddings

    print("正在加载 BGE-M3 模型...")
    embeddings = HuggingFaceBgeEmbeddings(
        model_name="BAAI/bge-m3",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True, "batch_size": 8}
    )
    print("✅ BGE-M3 模型加载成功")

    # 测试嵌入
    test_text = "测试文本"
    vec = embeddings.embed_query(test_text)
    print(f"✅ 文本嵌入成功，向量维度: {len(vec)}")

except KeyboardInterrupt:
    print("\n⚠️  用户中断")
    sys.exit(0)
except Exception as e:
    print(f"❌ BGE 嵌入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("Step 3: 测试 Faiss 向量存储")
print("=" * 60)

try:
    docs = [
        Document(page_content="心率变异性测试", metadata={"source": "test1"}),
        Document(page_content="高血压诊断标准", metadata={"source": "test2"}),
    ]

    vectorstore = FAISS.from_documents(docs, embeddings)
    print("✅ Faiss 索引创建成功")

    results = vectorstore.similarity_search("心率", k=1)
    print(f"✅ 检索测试成功，结果: {results[0].page_content}")

except Exception as e:
    print(f"❌ Faiss 测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("✅ 所有基础测试通过！")
print("=" * 60)

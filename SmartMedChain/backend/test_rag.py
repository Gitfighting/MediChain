#!/usr/bin/env python3
"""
测试 RAG 检索功能
验证向量库是否正常工作
"""

from rag_engine import retrieve_with_scores, check_and_init_db, vector_store

def test_rag():
    print("=" * 60)
    print("🧪 RAG 功能测试")
    print("=" * 60)

    # 1. 检查向量库状态
    print("\n1️⃣ 检查向量库状态...")
    if vector_store is None:
        print("⚠️ 向量库未初始化，尝试初始化...")
        check_and_init_db()

    if vector_store is None:
        print("❌ 向量库仍然为空，请先上传文档")
        return

    # 2. 统计向量库信息
    try:
        total_docs = len(vector_store.index_to_docstore_id)
        print(f"✅ 向量库已加载")
        print(f"   📊 总向量数: {total_docs}")
        print(f"   📐 向量维度: {vector_store.index.d}")
    except Exception as e:
        print(f"❌ 获取向量库信息失败: {e}")
        return

    # 3. 测试检索
    test_queries = [
        "什么是心率变异性？",
        "高血压如何治疗？",
        "糖尿病的症状有哪些？",
        "如何预防心血管疾病？"
    ]

    print(f"\n2️⃣ 测试检索功能（共 {len(test_queries)} 个问题）...")
    for i, query in enumerate(test_queries, 1):
        print(f"\n📝 问题 {i}: {query}")
        print("-" * 60)

        context, evidence_list = retrieve_with_scores(query, k=3)

        if not evidence_list:
            print("   ❌ 未检索到相关文档")
            continue

        print(f"   ✅ 检索到 {len(evidence_list)} 条结果")

        for j, ev in enumerate(evidence_list, 1):
            print(f"\n   结果 {j}:")
            print(f"      相似度: {ev['score']:.2f}%")
            print(f"      来源: {ev['source']}")
            print(f"      页码: {ev['page']}")
            print(f"      内容预览: {ev['content'][:100]}...")

    print("\n" + "=" * 60)
    print("✅ 测试完成")
    print("=" * 60)

if __name__ == "__main__":
    test_rag()

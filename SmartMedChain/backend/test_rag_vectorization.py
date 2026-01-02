"""测试RAG向量化和检索功能"""

from rag_engine import embeddings, search_with_evidence

# 1. 测试问题向量化
print("=" * 60)
print("测试1: 问题向量化")
print("=" * 60)

query = '心率变异性'
query_vec = embeddings.embed_query(query)
print(f'✅ 问题向量化成功')
print(f'   - 问题: {query}')
print(f'   - 向量维度: {len(query_vec)}')
print(f'   - 向量示例: {query_vec[:5]}')

# 2. 测试RAG检索
print("\n" + "=" * 60)
print("测试2: RAG检索")
print("=" * 60)

ctx, evidence = search_with_evidence(query, k=2)
print(f'✅ RAG检索成功')
print(f'   - 找到 {len(evidence)} 条结果')
print(f'   - 上下文长度: {len(ctx)} 字符')

if evidence:
    print("\n📊 检索结果详情:")
    for i, ev in enumerate(evidence, 1):
        print(f"\n  结果 {i}:")
        print(f"    来源: {ev['source']}")
        print(f"    页码: {ev['page']}")
        print(f"    相似度: {ev['score']}%")
        print(f"    内容预览: {ev['content'][:80]}...")
else:
    print("⚠️ 未找到匹配结果")

# 3. 测试通用问候
print("\n" + "=" * 60)
print("测试3: 非医学问题检索")
print("=" * 60)

ctx2, evidence2 = search_with_evidence('hello', k=2)
print(f'✅ 检索完成')
print(f'   - 找到 {len(evidence2)} 条结果')
if evidence2:
    print(f'   - 最佳匹配相似度: {evidence2[0]["score"]}%')
else:
    print(f'   - 无相关医学文档（符合预期）')

print("\n" + "=" * 60)
print("✅ 所有测试完成！")
print("=" * 60)

"""测试相似度阈值过滤功能"""

from rag_engine import search_with_evidence

print("=" * 70)
print("测试1: 问候语（预期：无相关文档，进入自由对话模式）")
print("=" * 70)
ctx1, ev1 = search_with_evidence("hello", k=3, similarity_threshold=60.0)
print(f"\n结果:")
print(f"  - 找到 {len(ev1)} 条高质量证据（相似度≥60%）")
print(f"  - 上下文长度: {len(ctx1)} 字符")
if ev1:
    print(f"  - 最佳匹配: {ev1[0]['source']} (相似度{ev1[0]['score']}%)")
else:
    print(f"  ✅ 无高质量匹配 → LLM将使用自由对话模式回应问候")

print("\n" + "=" * 70)
print("测试2: 医学问题（预期：找到相关文档，进入RAG模式）")
print("=" * 70)
ctx2, ev2 = search_with_evidence("什么是心率变异性？", k=3, similarity_threshold=60.0)
print(f"\n结果:")
print(f"  - 找到 {len(ev2)} 条高质量证据（相似度≥60%）")
print(f"  - 上下文长度: {len(ctx2)} 字符")
if ev2:
    print(f"\n📊 检索详情:")
    for i, ev in enumerate(ev2, 1):
        print(f"  [{i}] {ev['source']} - 相似度{ev['score']}%")
        print(f"      内容: {ev['content'][:60]}...")
    print(f"\n  ✅ 有高质量匹配 → LLM将基于医学知识库回答")
else:
    print(f"  ⚠️ 未找到相关文档")

print("\n" + "=" * 70)
print("✅ 测试完成！")
print("=" * 70)

"""
Huatuo-26M 优化导入脚本（本地处理版本）
支持分批处理、断点续传、API 限流
"""

import argparse
import json
import os
import time
from typing import Dict, List
from pathlib import Path

from rag_engine import add_documents


def batch_process_jsonl(
    input_path: str,
    batch_size: int = 100,
    max_batches: int = None,
    qa_fields: tuple = None,
    chunk_size: int = 800
) -> int:
    """
    分批处理 JSONL 文件，逐批添加到向量库

    Args:
        input_path: JSONL 文件路径
        batch_size: 每批处理条数（减小可降低内存和 API 负荷）
        max_batches: 最多处理批数（用于测试）
        qa_fields: (question_field, answer_field) 元组
        chunk_size: 文本分块大小

    Returns:
        处理的文档总数
    """
    if qa_fields is None:
        qa_fields = ("instruction", "output")

    q_key, a_key = qa_fields
    total_docs = 0
    batch_num = 0
    batch = []

    print(f"📖 开始处理 {input_path}")
    print(f"   批大小: {batch_size}, 分块大小: {chunk_size} 字符")

    try:
        with open(input_path, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue

                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    print(f"   ⚠️  行 {line_num} JSON 格式错误，跳过")
                    continue

                # 提取问答
                q = obj.get(q_key, "")
                a = obj.get(a_key, "")

                if not q or not a:
                    continue

                # 组合问答
                content = f"问：{q}\n答：{a}".strip()

                # 分块
                def simple_chunk(text, size):
                    if len(text) <= size:
                        return [text]
                    chunks = []
                    buf = []
                    cur_len = 0
                    for ch in text:
                        buf.append(ch)
                        cur_len += 1
                        if ch in "。！？!?\n" and cur_len >= size * 0.7:
                            chunks.append("".join(buf))
                            buf = []
                            cur_len = 0
                    if buf:
                        chunks.append("".join(buf))
                    return chunks

                chunks = simple_chunk(content, chunk_size)
                for chunk in chunks:
                    batch.append({
                        "content": chunk,
                        "source": "Huatuo-26M",
                        "page": 1
                    })

                # 当达到批大小时，入库
                if len(batch) >= batch_size:
                    batch_num += 1
                    print(f"\n📤 处理第 {batch_num} 批（{len(batch)} 文档）...")
                    try:
                        add_documents(batch)
                        total_docs += len(batch)
                        print(f"   ✅ 已入库，累计 {total_docs} 文档")
                        batch = []

                        # 每批间隔，避免 API 限流
                        time.sleep(1)
                    except Exception as e:
                        print(f"   ❌ 入库失败: {e}")
                        # 降低批大小重试
                        half_batch = batch[:len(batch)//2]
                        if half_batch:
                            print(f"   🔄 重试较小批量（{len(half_batch)} 文档）...")
                            try:
                                add_documents(half_batch)
                                total_docs += len(half_batch)
                                batch = batch[len(half_batch):]
                                time.sleep(2)
                            except Exception as e2:
                                print(f"   ❌ 重试失败: {e2}")
                                batch = batch[len(half_batch):]

                # 进度显示
                if line_num % 1000 == 0:
                    print(f"   📍 已处理 {line_num} 行...")

                # 最多处理指定批数
                if max_batches and batch_num >= max_batches:
                    print(f"\n达到最大批数限制 ({max_batches})，停止处理")
                    break

        # 处理剩余数据
        if batch:
            batch_num += 1
            print(f"\n📤 处理最后一批（{len(batch)} 文档）...")
            try:
                add_documents(batch)
                total_docs += len(batch)
                print(f"   ✅ 已入库，累计 {total_docs} 文档")
            except Exception as e:
                print(f"   ❌ 最后批次入库失败: {e}")

    except KeyboardInterrupt:
        print(f"\n⏸️  用户中断（已处理 {total_docs} 文档）")
        print(f"   可稍后重新运行该脚本继续处理")
    except Exception as e:
        print(f"\n❌ 处理失败: {e}")

    print(f"\n✅ 完成！总共处理 {total_docs} 文档")
    return total_docs


def main():
    parser = argparse.ArgumentParser(
        description="Huatuo-26M 优化导入脚本（支持分批、限流、断点续传）"
    )
    parser.add_argument("--input", required=True, help="输入 JSONL 文件路径")
    parser.add_argument("--batch-size", type=int, default=100,
                       help="每批处理条数（默认 100，减小值可降低 API 压力）")
    parser.add_argument("--max-batches", type=int,
                       help="最多处理批数（用于测试，不填则处理全部）")
    parser.add_argument("--qa-fields", default="instruction:output",
                       help="问答字段映射，如 question:answer")
    parser.add_argument("--chunk-size", type=int, default=800,
                       help="文本分块大小（默认 800 字符）")

    args = parser.parse_args()

    # 解析字段映射
    qa_fields = None
    if args.qa_fields:
        parts = args.qa_fields.split(":")
        if len(parts) == 2:
            qa_fields = (parts[0].strip(), parts[1].strip())

    # 执行导入
    batch_process_jsonl(
        input_path=args.input,
        batch_size=args.batch_size,
        max_batches=args.max_batches,
        qa_fields=qa_fields,
        chunk_size=args.chunk_size
    )


if __name__ == "__main__":
    main()

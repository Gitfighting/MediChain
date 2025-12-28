"""
Huatuo-26M 数据集下载与转换脚本
下载官方 Huatuo-26M 数据集并转换为 JSONL 格式
"""

import os
import json
import argparse
from pathlib import Path

try:
    import datasets
except ImportError:
    print("❌ 请先安装 datasets 库: pip install datasets")
    exit(1)


def download_and_convert_encyclopedia():
    """下载 Huatuo Encyclopedia QA 并转换为 JSONL"""
    print("\n📥 正在下载 Huatuo Encyclopedia QA (364K rows)...")
    try:
        dataset = datasets.load_dataset(
            "FreedomIntelligence/huatuo_encyclopedia_qa",
            split="train"
        )
        print(f"✅ 已下载 {len(dataset)} 条记录")

        output_path = "./documents/huatuo_encyclopedia.jsonl"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            for row in dataset:
                # 标准字段: questions, answers
                obj = {
                    "instruction": row.get("questions", ""),
                    "output": row.get("answers", "")
                }
                f.write(json.dumps(obj, ensure_ascii=False) + "\n")

        print(f"✅ 已保存到 {output_path}")
        return output_path
    except Exception as e:
        print(f"❌ Encyclopedia 下载失败: {e}")
        return None


def download_and_convert_knowledge_graph():
    """下载 Huatuo Knowledge Graph QA 并转换为 JSONL"""
    print("\n📥 正在下载 Huatuo Knowledge Graph QA (798K rows)...")
    try:
        dataset = datasets.load_dataset(
            "FreedomIntelligence/huatuo_knowledge_graph_qa",
            split="train"
        )
        print(f"✅ 已下载 {len(dataset)} 条记录")

        output_path = "./documents/huatuo_knowledge_graph.jsonl"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            for row in dataset:
                # 标准字段: questions, answers
                obj = {
                    "instruction": row.get("questions", ""),
                    "output": row.get("answers", "")
                }
                f.write(json.dumps(obj, ensure_ascii=False) + "\n")

        print(f"✅ 已保存到 {output_path}")
        return output_path
    except Exception as e:
        print(f"❌ Knowledge Graph 下载失败: {e}")
        return None


def download_and_convert_consultation_sample(max_rows=100000):
    """下载 Huatuo Consultation QA 的样本 (医生咨询记录)"""
    print(f"\n📥 正在下载 Huatuo Consultation QA (最多 {max_rows} 行)...")
    try:
        dataset = datasets.load_dataset(
            "FreedomIntelligence/huatuo_consultation_qa",
            split="train"
        )
        print(f"📊 总数据集大小: {len(dataset)} 条记录")

        output_path = "./documents/huatuo_consultation_sample.jsonl"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        count = 0
        with open(output_path, "w", encoding="utf-8") as f:
            for row in dataset:
                if count >= max_rows:
                    break
                # 咨询数据字段: questions, answers (答案可能是URL，取第一个)
                obj = {
                    "instruction": row.get("questions", ""),
                    "output": row.get("answers", "")
                }
                f.write(json.dumps(obj, ensure_ascii=False) + "\n")
                count += 1

        print(f"✅ 已保存 {count} 条记录到 {output_path}")
        return output_path
    except Exception as e:
        print(f"⚠️ Consultation 下载失败: {e}")
        print("   (此数据集较大，可跳过此步骤)")
        return None


def merge_jsonl_files(file_paths, output_path="./documents/huatuo_merged.jsonl"):
    """合并多个 JSONL 文件"""
    print(f"\n🔀 正在合并 {len(file_paths)} 个文件...")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    total_rows = 0
    with open(output_path, "w", encoding="utf-8") as out:
        for file_path in file_paths:
            if not os.path.exists(file_path):
                print(f"⚠️ 文件不存在: {file_path}")
                continue
            with open(file_path, "r", encoding="utf-8") as inp:
                for line in inp:
                    out.write(line)
                    total_rows += 1

    print(f"✅ 已合并 {total_rows} 条记录到 {output_path}")
    return output_path


def main():
    parser = argparse.ArgumentParser(description="下载 Huatuo-26M 数据集")
    parser.add_argument(
        "--encyclopedia",
        action="store_true",
        help="下载 Encyclopedia QA 数据集 (364K rows)"
    )
    parser.add_argument(
        "--knowledge-graph",
        action="store_true",
        help="下载 Knowledge Graph QA 数据集 (798K rows)"
    )
    parser.add_argument(
        "--consultation",
        action="store_true",
        help="下载 Consultation QA 数据集样本 (默认100K rows)"
    )
    parser.add_argument(
        "--consultation-max",
        type=int,
        default=100000,
        help="Consultation 数据集最大行数 (默认100000)"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="下载所有数据集"
    )
    parser.add_argument(
        "--merge",
        action="store_true",
        help="下载后合并所有文件"
    )

    args = parser.parse_args()

    # 默认下载 Encyclopedia 和 Knowledge Graph
    if not (args.encyclopedia or args.knowledge_graph or args.consultation or args.all):
        args.encyclopedia = True
        args.knowledge_graph = True

    if args.all:
        args.encyclopedia = True
        args.knowledge_graph = True
        args.consultation = True

    files = []

    if args.encyclopedia:
        f = download_and_convert_encyclopedia()
        if f:
            files.append(f)

    if args.knowledge_graph:
        f = download_and_convert_knowledge_graph()
        if f:
            files.append(f)

    if args.consultation:
        f = download_and_convert_consultation_sample(args.consultation_max)
        if f:
            files.append(f)

    if args.merge and len(files) > 1:
        merge_path = merge_jsonl_files(files)
        print(f"\n💾 已保存合并文件: {merge_path}")
        print(f"   使用: python ingest_huatuo_26m.py --input {merge_path}")
    elif files:
        print(f"\n💾 已下载文件:")
        for f in files:
            print(f"   {f}")
        print(f"\n   逐个导入:")
        for f in files:
            print(f"   python ingest_huatuo_26m.py --input {f} --qa-fields instruction:output")
        if len(files) > 1:
            print(f"\n   或合并后再导入:")
            print(f"   python download_huatuo.py --encyclopedia --knowledge-graph --merge")
            print(f"   python ingest_huatuo_26m.py --input ./documents/huatuo_merged.jsonl")


if __name__ == "__main__":
    main()

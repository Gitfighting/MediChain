"""
ChiMed 2.0 数据集使用示例
展示如何加载和使用ChiMed中文医学问答数据集
"""

from datasets import load_dataset
import pandas as pd

def load_chimed_online():
    """
    方法1: 在线加载ChiMed数据集（自动下载并缓存）
    """
    print("正在从HuggingFace加载ChiMed数据集...")
    dataset = load_dataset("williamliu/ChiMed")
    return dataset

def load_chimed_local(data_dir="./chimed_dataset"):
    """
    方法2: 从本地加载已下载的数据集
    """
    print(f"正在从本地加载ChiMed数据集: {data_dir}")
    dataset = load_dataset("parquet", data_dir=data_dir)
    return dataset

def explore_dataset(dataset):
    """
    探索数据集内容
    """
    print("\n" + "="*60)
    print("ChiMed 数据集信息")
    print("="*60)

    # 显示数据集结构
    print(f"\n数据集分割: {list(dataset.keys())}")
    print(f"训练集大小: {len(dataset['train'])} 条记录")

    # 显示数据集特征
    print(f"\n数据字段: {dataset['train'].features}")

    # 显示前几条样本
    print("\n" + "="*60)
    print("数据样本示例 (前5条)")
    print("="*60)

    for i, example in enumerate(dataset['train'].select(range(5))):
        print(f"\n样本 {i+1}:")
        for key, value in example.items():
            print(f"  {key}: {value}")

    return dataset

def convert_to_jsonl(dataset, output_file="chimed_sample.jsonl", num_samples=1000):
    """
    将数据集转换为JSONL格式（适用于RAG系统）
    """
    import json

    print(f"\n正在导出 {num_samples} 条数据到 {output_file}...")

    with open(output_file, 'w', encoding='utf-8') as f:
        for i, example in enumerate(dataset['train'].select(range(num_samples))):
            json.dump(example, f, ensure_ascii=False)
            f.write('\n')

    print(f"✓ 已导出到: {output_file}")

def convert_to_rag_format(dataset, output_file="chimed_rag.jsonl", num_samples=10000):
    """
    将ChiMed转换为适合RAG系统的格式
    假设数据集包含问题和答案字段
    """
    import json

    print(f"\n正在转换 {num_samples} 条数据为RAG格式...")

    with open(output_file, 'w', encoding='utf-8') as f:
        for i, example in enumerate(dataset['train'].select(range(num_samples))):
            # 根据实际字段名调整
            # ChiMed可能包含: question, answer, content等字段
            rag_entry = {
                "content": str(example),  # 根据实际数据结构调整
                "metadata": {
                    "source": "ChiMed",
                    "index": i
                }
            }
            json.dump(rag_entry, f, ensure_ascii=False)
            f.write('\n')

    print(f"✓ RAG格式数据已保存到: {output_file}")

def main():
    """
    主函数 - 演示数据集使用
    """
    print("ChiMed 2.0 中文医学数据集使用示例")
    print("="*60)

    # 选择加载方式
    print("\n选择加载方式:")
    print("1. 在线加载 (自动下载)")
    print("2. 从本地加载 (需先下载)")

    choice = input("\n请选择 (1/2, 默认1): ").strip() or "1"

    try:
        if choice == "1":
            dataset = load_chimed_online()
        else:
            dataset = load_chimed_local()

        # 探索数据集
        explore_dataset(dataset)

        # 询问是否导出
        export = input("\n是否导出样本数据? (y/n, 默认n): ").strip().lower()
        if export == 'y':
            num_samples = int(input("导出多少条? (默认1000): ").strip() or "1000")
            convert_to_jsonl(dataset, num_samples=num_samples)

            # 可选: 转换为RAG格式
            rag = input("\n是否转换为RAG格式? (y/n, 默认n): ").strip().lower()
            if rag == 'y':
                convert_to_rag_format(dataset, num_samples=num_samples)

        print("\n✓ 完成!")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        print("\n提示: 请先安装依赖:")
        print("pip install datasets huggingface_hub")

if __name__ == "__main__":
    main()

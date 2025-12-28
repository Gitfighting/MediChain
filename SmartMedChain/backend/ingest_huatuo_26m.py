"""
Huatuo-26M 数据集导入脚本

功能：
- 支持 JSONL/CSV 格式（常见的问答数据格式）
- 自动适配常见字段：instruction/output、query/response、question/answer
- 简单分块，写入 Chroma 向量库（与当前 zhipuai 嵌入模型一致）

用法示例：
  python ingest_huatuo_26m.py --input ./documents/huatuo-26m.jsonl --format jsonl --qa-fields instruction:output --source Huatuo-26M

参数说明：
- --input: 数据文件路径（.jsonl 或 .csv）
- --format: 文件格式（jsonl/csv），不填则按扩展名自动判断
- --qa-fields: 问答字段名映射，例如 question:answer 或 instruction:output
- --chunk-size: 文本分块大小（字符数，默认 1000）
- --batch-size: 每次入库的文档条数（默认 200）
- --source: 元数据来源名称（默认文件名）
"""

import argparse
import csv
import json
import os
from typing import Dict, Iterable, List, Tuple

from rag_engine import add_documents


def detect_format(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".jsonl":
        return "jsonl"
    if ext == ".csv":
        return "csv"
    raise ValueError(f"无法识别的数据格式: {ext}")


def simple_chunk(text: str, chunk_size: int = 1000) -> List[str]:
    """按字符数简单分块，尽量在句子边界断开"""
    if not text:
        return []
    # 先按常见中文标点分句
    sentences = []
    buf = []
    for ch in text:
        buf.append(ch)
        if ch in "。！？!?\n":
            sentences.append("".join(buf))
            buf = []
    if buf:
        sentences.append("".join(buf))

    chunks = []
    cur = []
    cur_len = 0
    for s in sentences:
        if cur_len + len(s) > chunk_size and cur:
            chunks.append("".join(cur))
            cur = [s]
            cur_len = len(s)
        else:
            cur.append(s)
            cur_len += len(s)
    if cur:
        chunks.append("".join(cur))
    return chunks


def extract_qa(record: Dict[str, str], qa_fields: Tuple[str, str] | None) -> Tuple[str, str] | None:
    """从一条记录中提取问答，支持多种键名"""
    if qa_fields:
        q_key, a_key = qa_fields
        q = record.get(q_key)
        a = record.get(a_key)
        if q and a:
            return q, a

    # 常见备选键名
    pairs = [
        ("instruction", "output"),
        ("query", "response"),
        ("question", "answer"),
        ("prompt", "completion"),
        ("input", "output"),
    ]
    for q_key, a_key in pairs:
        q = record.get(q_key)
        a = record.get(a_key)
        if q and a:
            return q, a
    # 某些数据只有一个文本字段
    text = record.get("text") or record.get("content")
    if text:
        return text, ""
    return None


def iter_jsonl(path: str, qa_fields: Tuple[str, str] | None) -> Iterable[Dict[str, str]]:
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            qa = extract_qa(obj, qa_fields)
            if qa is None:
                continue
            q, a = qa
            yield {"content": f"问：{q}\n答：{a}".strip()}


def iter_csv(path: str, qa_fields: Tuple[str, str] | None) -> Iterable[Dict[str, str]]:
    with open(path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for obj in reader:
            qa = extract_qa(obj, qa_fields)
            if qa is None:
                continue
            q, a = qa
            yield {"content": f"问：{q}\n答：{a}".strip()}


def ingest(path: str, fmt: str | None, qa_fields: Tuple[str, str] | None, source: str, chunk_size: int, batch_size: int) -> None:
    fmt = fmt or detect_format(path)
    print(f"开始导入: {path} (format={fmt})")

    records = iter_jsonl(path, qa_fields) if fmt == "jsonl" else iter_csv(path, qa_fields)

    batch: List[Dict[str, str]] = []
    total_docs = 0
    total_chunks = 0

    for item in records:
        content = item["content"]
        chunks = simple_chunk(content, chunk_size)
        total_chunks += len(chunks)
        for i, ch in enumerate(chunks, start=1):
            doc = {"content": ch, "source": source, "page": i}
            batch.append(doc)
            if len(batch) >= batch_size:
                add_documents(batch)
                total_docs += len(batch)
                print(f"已入库 {total_docs} 条文档（累计分块 {total_chunks}）")
                batch = []

    if batch:
        add_documents(batch)
        total_docs += len(batch)

    print(f"✅ 导入完成。原始记录分块总数: {total_chunks}，入库文档总数: {total_docs}")


def main():
    parser = argparse.ArgumentParser(description="Huatuo-26M 导入到 Chroma 向量库")
    parser.add_argument("--input", required=True, help="数据文件路径（.jsonl 或 .csv）")
    parser.add_argument("--format", choices=["jsonl", "csv"], help="文件格式，不填则按扩展名自动判断")
    parser.add_argument("--qa-fields", help="问答字段映射，如 question:answer 或 instruction:output")
    parser.add_argument("--chunk-size", type=int, default=1000, help="分块大小（字符数）")
    parser.add_argument("--batch-size", type=int, default=200, help="每批入库条数")
    parser.add_argument("--source", help="来源名称（用于元数据）")
    args = parser.parse_args()

    qa_fields = None
    if args.qa_fields:
        parts = args.qa_fields.split(":")
        if len(parts) == 2:
            qa_fields = (parts[0].strip(), parts[1].strip())
        else:
            raise ValueError("--qa-fields 格式应为 <question_field>:<answer_field>")

    source = args.source or os.path.basename(args.input)

    ingest(
        path=args.input,
        fmt=args.format,
        qa_fields=qa_fields,
        source=source,
        chunk_size=args.chunk_size,
        batch_size=args.batch_size,
    )


if __name__ == "__main__":
    main()

"""
备选方案：使用本地开源模型生成嵌入（无需 API 调用）
支持离线批量导入 Huatuo-26M

使用 sentence-transformers 的中文嵌入模型
"""

import argparse
import json
import os
import time
from typing import List, Dict

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    print("❌ 请先安装 sentence-transformers:")
    print("   pip install sentence-transformers")
    exit(1)

from langchain_core.documents import Document
from langchain_chroma import Chroma


def create_local_embeddings_db(persist_dir: str = "./chroma_db_local"):
    """使用本地开源模型创建嵌入数据库（不调用 API）"""
    print("🔄 初始化本地嵌入模型...")

    # 使用中文 embedding 模型
    model_name = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
    print(f"   模型: {model_name}")
    print("   首次运行会自动下载模型（~200MB）...")

    # 创建本地嵌入函数
    class LocalEmbeddings:
        def __init__(self, model):
            self.model = model

        def embed_documents(self, texts: List[str]) -> List[List[float]]:
            return self.model.encode(texts, show_progress_bar=False)

        def embed_query(self, text: str) -> List[float]:
            return self.model.encode(text)

    try:
        model = SentenceTransformer(model_name)
        embeddings = LocalEmbeddings(model)
        print("✅ 本地嵌入模型已加载")
    except Exception as e:
        print(f"❌ 模型加载失败: {e}")
        raise

    # 初始化 Chroma 数据库
    os.makedirs(persist_dir, exist_ok=True)
    vector_store = Chroma(
        persist_directory=persist_dir,
        embedding_function=embeddings,
        collection_name="huatuo_medical"
    )

    return vector_store, embeddings


def ingest_huatuo_local(
    input_path: str,
    batch_size: int = 50,
    max_batches: int = None,
    qa_fields: tuple = ("instruction", "output"),
    chunk_size: int = 800
):
    """本地导入 Huatuo-26M 到 Chroma（使用本地嵌入）"""

    vector_store, embeddings = create_local_embeddings_db()

    q_key, a_key = qa_fields
    total_docs = 0
    batch_num = 0
    batch = []

    print(f"\n📖 开始处理: {input_path}")
    print(f"   批大小: {batch_size}, 分块大小: {chunk_size}")
    print(f"   💾 数据库: ./chroma_db_local")

    def simple_chunk(text: str, size: int) -> List[str]:
        """简单分块"""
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

    try:
        with open(input_path, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue

                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue

                q = obj.get(q_key, "").strip()
                a = obj.get(a_key, "").strip()

                if not q or not a:
                    continue

                content = f"问：{q}\n答：{a}"
                chunks = simple_chunk(content, chunk_size)

                for chunk in chunks:
                    doc = Document(
                        page_content=chunk,
                        metadata={
                            "source": "Huatuo-26M",
                            "page": 1,
                            "line": line_num
                        }
                    )
                    batch.append(doc)

                # 批量入库
                if len(batch) >= batch_size:
                    batch_num += 1
                    print(f"\n📤 批次 {batch_num}: 添加 {len(batch)} 文档...")

                    try:
                        vector_store.add_documents(batch)
                        total_docs += len(batch)
                        print(f"   ✅ 成功，累计 {total_docs} 文档")
                        batch = []
                        time.sleep(0.5)  # 简单延迟
                    except Exception as e:
                        print(f"   ❌ 失败: {e}")

                if line_num % 2000 == 0:
                    print(f"   📍 已处理 {line_num} 行...")

                if max_batches and batch_num >= max_batches:
                    break

        # 处理剩余
        if batch:
            batch_num += 1
            print(f"\n📤 最后批次: 添加 {len(batch)} 文档...")
            try:
                vector_store.add_documents(batch)
                total_docs += len(batch)
                print(f"   ✅ 成功，累计 {total_docs} 文档")
            except Exception as e:
                print(f"   ❌ 失败: {e}")

    except KeyboardInterrupt:
        print(f"\n⏸️  中断（已处理 {total_docs} 文档）")
    except Exception as e:
        print(f"\n❌ 错误: {e}")

    print(f"\n✅ 完成！")
    print(f"   - 总文档数: {total_docs}")
    print(f"   - 数据库路径: ./chroma_db_local/")
    print(f"\n💡 提示: 如需更新 rag_engine.py 以使用此数据库，请参考项目文档")

    return total_docs


def main():
    parser = argparse.ArgumentParser(description="Huatuo-26M 本地导入（使用开源模型）")
    parser.add_argument("--input", required=True, help="输入 JSONL 文件")
    parser.add_argument("--batch-size", type=int, default=50)
    parser.add_argument("--max-batches", type=int)
    parser.add_argument("--qa-fields", default="instruction:output")
    parser.add_argument("--chunk-size", type=int, default=800)

    args = parser.parse_args()

    qa_fields = tuple(args.qa_fields.split(":"))

    ingest_huatuo_local(
        input_path=args.input,
        batch_size=args.batch_size,
        max_batches=args.max_batches,
        qa_fields=qa_fields,
        chunk_size=args.chunk_size
    )


if __name__ == "__main__":
    main()

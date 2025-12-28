import os
import hashlib
from typing import List, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed
from langchain_core.embeddings import Embeddings


class ZhipuAIEmbeddings(Embeddings):
    def __init__(self, api_key: str = None, model: str = "embedding-3"):
        self.api_key = api_key or os.getenv("ZHIPUAI_API_KEY")
        self.model = model or os.getenv("ZHIPUAI_EMBEDDING_MODEL", "embedding-3")
        if not self.api_key:
            raise ValueError("ZHIPUAI_API_KEY 未设置")
        try:
            from zhipuai import ZhipuAI
            self.client = ZhipuAI(api_key=self.api_key)
        except ImportError as e:
            raise ImportError("请安装 zhipuai: pip install zhipuai") from e
        self.batch_size = int(os.getenv("ZHIPUAI_EMBED_BATCH_SIZE", "32"))
        self.max_workers = int(os.getenv("ZHIPUAI_EMBED_MAX_WORKERS", "8"))
        self._cache: Dict[str, List[float]] = {}

    def _hash(self, text: str) -> str:
        return hashlib.sha1((self.model + "|" + text).encode("utf-8")).hexdigest()

    def _embed_single(self, text: str) -> List[float]:
        response = self.client.embeddings.create(model=self.model, input=text)
        if hasattr(response, "data") and isinstance(response.data, list):
            item = response.data[0]
            if hasattr(item, "embedding"):
                return item.embedding
            if isinstance(item, dict) and "embedding" in item:
                return item["embedding"]
            return item
        if isinstance(response, dict) and "data" in response:
            return response["data"][0]["embedding"]
        return response

    def _embed_batch(self, texts: List[str]) -> List[List[float]]:
        response = self.client.embeddings.create(model=self.model, input=texts)
        if hasattr(response, "data") and isinstance(response.data, list):
            result = []
            for item in response.data:
                if hasattr(item, "embedding"):
                    result.append(item.embedding)
                elif isinstance(item, dict) and "embedding" in item:
                    result.append(item["embedding"])
                else:
                    result.append(item)
            return result
        if isinstance(response, dict) and "data" in response:
            return [d["embedding"] for d in response["data"]]
        raise RuntimeError("批量嵌入响应格式不支持")

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        indices = []
        to_embed = []
        for i, t in enumerate(texts):
            key = self._hash(t)
            if key in self._cache:
                continue
            indices.append(i)
            to_embed.append(t)
        if to_embed:
            try:
                for start in range(0, len(to_embed), self.batch_size):
                    batch = to_embed[start : start + self.batch_size]
                    vecs = self._embed_batch(batch)
                    for text, vec in zip(batch, vecs):
                        self._cache[self._hash(text)] = vec
            except Exception:
                with ThreadPoolExecutor(max_workers=self.max_workers) as ex:
                    futs = {ex.submit(self._embed_single, t): t for t in to_embed}
                    for fut in as_completed(futs):
                        text = futs[fut]
                        vec = fut.result()
                        self._cache[self._hash(text)] = vec
        result = []
        for t in texts:
            result.append(self._cache[self._hash(t)])
        return result

    def embed_query(self, text: str) -> List[float]:
        key = self._hash(text)
        if key in self._cache:
            return self._cache[key]
        vec = self._embed_single(text)
        self._cache[key] = vec
        return vec

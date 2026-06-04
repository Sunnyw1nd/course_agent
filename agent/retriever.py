import os
import re
import pickle
from typing import Dict, List, Tuple, Any, Optional
import faiss
from sentence_transformers import SentenceTransformer
import numpy as np

# =========================
# 基础路径与配置
# =========================
PROFILE_NAME = "kb_profile.npy"
BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # lecture_agent/
DATA_DIR = os.path.join(BASE_DIR, "data")
VECTOR_STORE_DIR = os.path.join(BASE_DIR, "vector_store")

CHAPTER_PATTERN = re.compile(r"^ch\d{2}$")  # ch01, ch02, ...
EMBEDDING_MODEL = "BAAI/bge-base-zh-v1.5"

INDEX_NAME = "index.faiss"
DOCS_NAME = "docs.pkl"

# =========================
# 工具：发现章节
# =========================

def list_chapters() -> List[str]:
    """返回 data/ 下所有章节目录名（如 ch01/ch02），按字典序排序。"""
    if not os.path.isdir(DATA_DIR):
        return []
    chapters = []
    for name in os.listdir(DATA_DIR):
        if CHAPTER_PATTERN.match(name) and os.path.isdir(os.path.join(DATA_DIR, name)):
            chapters.append(name)
    chapters.sort()
    return chapters


def chapter_data_dir(ch: str) -> str:
    return os.path.join(DATA_DIR, ch)


def chapter_store_dir(ch: str) -> str:
    return os.path.join(VECTOR_STORE_DIR, ch)


# =========================
# 文档读取与切分
# =========================

def load_chapter_documents(ch: str) -> List[Dict[str, str]]:
    """
    读取 data/chXX/ 下所有 txt，返回：
    [{"source": "ch01/xxx.txt", "content": "..."}]
    """
    ddir = chapter_data_dir(ch)
    docs: List[Dict[str, str]] = []
    for fn in os.listdir(ddir):
        if not fn.lower().endswith(".txt"):
            continue
        fp = os.path.join(ddir, fn)
        with open(fp, "r", encoding="utf-8") as f:
            docs.append({"source": f"{ch}/{fn}", "content": f.read()})
    return docs


def split_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be > 0")
    overlap = max(0, min(overlap, chunk_size - 1))
    step = chunk_size - overlap

    chunks: List[str] = []
    for start in range(0, len(text), step):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
    return chunks


def build_chunks(docs: List[Dict[str, str]]) -> Tuple[List[str], List[str]]:
    """
    将一个章节的 docs 切分成 chunks
    返回 texts, metadatas(source)
    """
    texts: List[str] = []
    metas: List[str] = []
    for d in docs:
        for c in split_text(d["content"]):
            texts.append(c)
            metas.append(d["source"])
    return texts, metas


# =========================
# 构建：每章一个向量库
# =========================

def build_vector_store_for_chapter(ch: str, model: SentenceTransformer) -> None:
    docs = load_chapter_documents(ch)
    texts, metas = build_chunks(docs)

    if not texts:
        raise RuntimeError(f"No texts found under data/{ch}. Please add .txt files.")

    store_dir = chapter_store_dir(ch)
    os.makedirs(store_dir, exist_ok=True)

    embeddings = model.encode(texts, show_progress_bar=True)
    embeddings = np.asarray(embeddings, dtype=np.float32)
    # 计算并保存章节 profile（中心向量）
    profile = embeddings.mean(axis=0)
    profile = profile / (np.linalg.norm(profile) + 1e-12)  # 归一化，便于余弦相似度
    np.save(os.path.join(store_dir, PROFILE_NAME), profile)

    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    # 保存 index.faiss
    faiss.write_index(index, os.path.join(store_dir, INDEX_NAME))

    # 保存 docs.pkl
    with open(os.path.join(store_dir, DOCS_NAME), "wb") as f:
        pickle.dump({"texts": texts, "metadatas": metas}, f)


def build_all_vector_stores() -> None:
    chapters = list_chapters()
    if not chapters:
        raise RuntimeError("No chapter dirs found under data/. Expected: data/ch01, data/ch02, ...")

    os.makedirs(VECTOR_STORE_DIR, exist_ok=True)

    # 模型只加载一次，避免重复开销
    model = SentenceTransformer(EMBEDDING_MODEL)

    for ch in chapters:
        print(f"\n=== Building vector store for {ch} ===")
        build_vector_store_for_chapter(ch, model)

    print("\nAll vector stores built successfully.")


# =========================
# 检索：章节级加载缓存 + mtime 热更新
# =========================

_MODEL: Optional[SentenceTransformer] = None
_CACHE: Dict[str, Dict[str, Any]] = {}
# _CACHE[ch] = {"index": faiss.Index, "texts": [...], "metas":[...], "mtime": float}


def _ensure_model() -> SentenceTransformer:
    global _MODEL
    if _MODEL is None:
        _MODEL = SentenceTransformer(EMBEDDING_MODEL)
    return _MODEL


def _store_mtime(ch: str) -> Optional[float]:
    store_dir = chapter_store_dir(ch)
    idx = os.path.join(store_dir, INDEX_NAME)
    docs = os.path.join(store_dir, DOCS_NAME)
    try:
        return max(os.path.getmtime(idx), os.path.getmtime(docs))
    except FileNotFoundError:
        return None


def load_chapter_store_cached(ch: str, force_reload: bool = False):
    """
    加载某一章的向量库（带缓存 + mtime 热更新）
    """
    mtime = _store_mtime(ch)
    if mtime is None:
        raise FileNotFoundError(
            f"Vector store for {ch} not found. Build it first: python agent/retriever.py"
        )

    entry = _CACHE.get(ch)
    if (not force_reload) and entry is not None and entry.get("mtime") == mtime:
        return entry["index"], entry["texts"], entry["metas"]

    store_dir = chapter_store_dir(ch)
    index = faiss.read_index(os.path.join(store_dir, INDEX_NAME))
    with open(os.path.join(store_dir, DOCS_NAME), "rb") as f:
        data = pickle.load(f)

    _CACHE[ch] = {
        "index": index,
        "texts": data["texts"],
        "metas": data["metadatas"],
        "mtime": mtime,
    }
    return index, data["texts"], data["metadatas"]


def retrieve(query: str, *, kb: str, top_k: int = 3) -> List[Dict[str, str]]:
    """
    在指定章节 kb（如 ch03）中检索
    """
    model = _ensure_model()
    index, texts, metas = load_chapter_store_cached(kb)

    q_emb = model.encode([query])
    q_emb = np.asarray(q_emb, dtype=np.float32)
    distances, indices = index.search(q_emb, top_k)

    results: List[Dict[str, str]] = []
    for idx in indices[0]:
        if idx < 0:
            continue
        results.append({"content": texts[idx], "source": metas[idx]})
    return results


def retrieve_multi(
    query: str,
    *,
    kbs: List[str],
    top_k_each: int = 3,
    top_k_total: int = 5,
) -> List[Dict[str, str]]:
    """
    在多个章节分别检索，然后按 distance 全局重排，返回全局 Top-N。
    适配 FAISS IndexFlatL2（distance 越小越相关）。

    优化点：每个 kb 只加载一次 texts/metas（命中缓存），避免在结果循环中重复调用。
    """
    if not kbs:
        return []

    model = _ensure_model()
    q_emb = model.encode([query])
    q_emb = np.asarray(q_emb, dtype=np.float32)

    # 预取每个 KB 的 index/texts/metas，一次性缓存到本地 dict
    stores: Dict[str, Tuple[faiss.Index, List[str], List[str]]] = {}
    for kb in kbs:
        index, texts, metas = load_chapter_store_cached(kb)
        stores[kb] = (index, texts, metas)

    # 收集候选 (distance, kb, idx)
    candidates: List[Tuple[float, str, int]] = []
    for kb, (index, _texts, _metas) in stores.items():
        distances, indices = index.search(q_emb, top_k_each)
        for dist, idx in zip(distances[0], indices[0]):
            if idx < 0:
                continue
            candidates.append((float(dist), kb, int(idx)))

    # 全局排序（越小越好）
    candidates.sort(key=lambda x: x[0])

    # 去重：按 (kb, idx) 去重
    results: List[Dict[str, str]] = []
    seen = set()

    for _dist, kb, idx in candidates:
        key = (kb, idx)
        if key in seen:
            continue
        seen.add(key)

        _index, texts, metas = stores[kb]
        results.append({"content": texts[idx], "source": metas[idx]})

        if len(results) >= top_k_total:
            break

    return results


if __name__ == "__main__":
    build_all_vector_stores()

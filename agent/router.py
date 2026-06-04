import os
from typing import List, Tuple
import numpy as np

from agent.retriever import list_chapters, chapter_store_dir, _ensure_model

PROFILE_NAME = "kb_profile.npy"

# 缓存：启动后加载一次
_PROFILES = None  # type: ignore
_CHAPTERS = None  # type: ignore

def _load_profiles() -> Tuple[List[str], np.ndarray]:
    chapters = list_chapters()
    vecs = []
    kept = []
    for ch in chapters:
        p = os.path.join(chapter_store_dir(ch), PROFILE_NAME)
        if os.path.exists(p):
            vecs.append(np.load(p))
            kept.append(ch)
    if not vecs:
        raise RuntimeError("No kb_profile.npy found. Please rebuild vector stores.")
    mat = np.vstack(vecs)  # (num_kb, dim)
    mat = mat / (np.linalg.norm(mat, axis=1, keepdims=True) + 1e-12)
    return kept, mat

def route(query: str, top_n: int = 2) -> List[str]:
    """
    返回最相关的章节列表（默认 Top-2）。
    """
    global _PROFILES, _CHAPTERS
    if _PROFILES is None or _CHAPTERS is None:
        _CHAPTERS, _PROFILES = _load_profiles()

    model = _ensure_model()
    q = model.encode([query])[0]
    q = q / (np.linalg.norm(q) + 1e-12)

    # 余弦相似度：profiles 已归一化
    sims = _PROFILES @ q  # (num_kb,)
    top_idx = np.argsort(-sims)[: max(1, top_n)]
    return [_CHAPTERS[i] for i in top_idx]

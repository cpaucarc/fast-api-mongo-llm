# app/services/embeddings.py
import os
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from sentence_transformers import SentenceTransformer
import torch

MODEL_NAME = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")
_EXECUTOR = ThreadPoolExecutor(max_workers=2)

_model: SentenceTransformer | None = None

def _load_model() -> SentenceTransformer:
    global _model
    if _model is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        _model = SentenceTransformer(MODEL_NAME, device=device)
    return _model

def embed_texts(texts: list[str]) -> np.ndarray:
    """
    Sincronous embedding (numpy array normalizado).
    """
    model = _load_model()
    emb = model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
    # normalizar para similitud coseno
    norms = np.linalg.norm(emb, axis=1, keepdims=True)
    print('-- norms', norms)
    norms[norms == 0] = 1.0
    return emb / norms

async def embed_texts_async(texts: list[str]) -> np.ndarray:
    """
    Async wrapper.
    """
    import asyncio
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(_EXECUTOR, embed_texts, texts)

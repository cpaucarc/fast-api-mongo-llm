# app/services/search.py
import numpy as np

def cosine_similarity(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """
    Calcula similitud coseno entre dos matrices (a: [m, d], b: [n, d]).
    Retorna matriz [m, n].
    """
    return np.dot(a, b.T)

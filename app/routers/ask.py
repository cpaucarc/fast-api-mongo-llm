# app/routers/ask.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import numpy as np
from app.services.embeddings import embed_texts_async
from app.services.search import cosine_similarity
from app.database import get_db

router = APIRouter()


class AskIn(BaseModel):
    question: str


@router.post("/ask")
async def ask(payload: AskIn):
    q = payload.question

    print('--- q', q)

    # 1. Embedding de la pregunta
    q_emb = await embed_texts_async([q])  # shape (1, d)

    # 2. Recuperar docs desde Mongo
    db = get_db()
    docs = await db["tickets"].find().to_list(1000)
    if not docs:
        raise HTTPException(status_code=404, detail="No hay datos indexados")

    embeddings = np.array([doc["embedding"] for doc in docs])

    print('-- embeddings', embeddings)

    sims = cosine_similarity(q_emb, embeddings)[0]

    # 3. Top k resultados
    top_k = 3
    top_idx = sims.argsort()[-top_k:][::-1]
    top_docs = [docs[i] for i in top_idx]

    # 4. Construir respuesta (sin LLM aún, solo devolvemos los docs)
    return {
        "question": q,
        "most_similar": [
            {"_id": str(doc["_id"]), "descripcion": doc.get("descripcion", "")}
            for doc in top_docs
        ],
    }

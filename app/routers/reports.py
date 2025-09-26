import pandas as pd
import logging
import io
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.database import get_db
from app.services.embeddings import embed_texts_async

router = APIRouter()

logger = logging.getLogger(__name__)


@router.get("/")
def get_report():
    df = pd.read_csv("data/data.csv")
    total = len(df)
    incidencias = df[df["tipo"] == "incidencia"].shape[0]
    solicitudes = df[df["tipo"] == "solicitud"].shape[0]
    pendientes = df[df["estado"] == "pendiente"].shape[0]
    resueltos = df[df["estado"] == "resuelto"].shape[0]
    tiempo_prom = df["tiempo_resolucion"].dropna().mean()

    return {
        "total_registros": int(total),
        "incidencias": int(incidencias),
        "solicitudes": int(solicitudes),
        "pendientes": int(pendientes),
        "resueltos": int(resueltos),
        "tiempo_promedio_resolucion": round(tiempo_prom, 2) if not pd.isna(tiempo_prom) else None
    }


#
# @router.post("/upload")
# async def upload_csv(file: UploadFile = File(...)):
#     print('-----------------------------------')
#     logger.info('-----------------------------------')
#     logger.info(f"Uploading {file}")
#     print("Uploading ", file)
#
#     if not file.filename.endswith(".csv"):
#         raise HTTPException(status_code=400, detail="Solo se permiten archivos CSV")
#
#     # Leer CSV con pandas
#     contents = await file.read()
#     df = pd.read_csv(pd.io.common.BytesIO(contents))
#
#     if df.empty:
#         raise HTTPException(status_code=400, detail="El CSV está vacío")
#
#     # Convertir a dicts y guardar en Mongo
#     records = df.to_dict(orient="records")
#
#     print('-- records', records)
#
#     result = await db["tickets"].insert_many(records)
#
#     print('-- result', result)
#     ids = [str(_id) for _id in result.inserted_ids]
#     print('- ids', ids)
#
#     records = records[:2]
#     print('-- records', records)
#
#     return {
#         "inserted_count": len(ids),
#         "sample": ids[:5]  # devolver un ejemplo de lo insertado
#     }

@router.post("/upload")
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Solo se permiten archivos CSV")

    contents = await file.read()
    df = pd.read_csv(io.BytesIO(contents))

    if df.empty:
        raise HTTPException(status_code=400, detail="El CSV está vacío")

    records = df.to_dict(orient="records")

    # Generar embeddings de cada fila (ejemplo con campo "descripcion")
    textos = [str(r.get("descripcion", "")) for r in records]
    embeddings = await embed_texts_async(textos)

    # Guardar en Mongo con embeddings
    db = get_db()
    for rec, emb in zip(records, embeddings):
        rec["embedding"] = emb.tolist()
    result = await db["tickets"].insert_many(records)

    return {"inserted_count": len(result.inserted_ids)}

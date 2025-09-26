from fastapi import APIRouter, HTTPException
from app.database import get_db

router = APIRouter()


@router.get("/health")
async def check_mongo_connection():
    print('--------------- check_mongo_connection ---------------')
    try:
        db = get_db()
        # fuerza una consulta mínima al servidor
        await db.command("ping")
        return {"status": "ok", "message": f"Conectado a Mongo"}
    except Exception as e:
        print('-- init 5')
        raise HTTPException(status_code=500, detail=f"Error de conexión: {str(e)}")

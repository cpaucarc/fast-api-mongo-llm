# app/db.py
import motor.motor_asyncio
import os

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("MONGO_DB", "eleccia")


_client: motor.motor_asyncio.AsyncIOMotorClient | None = None

def get_db():
    print('-- MONGO_URI', MONGO_URI)
    print('-- DB_NAME', DB_NAME)
    global _client
    if _client is None:
        _client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI)
    return _client[DB_NAME]
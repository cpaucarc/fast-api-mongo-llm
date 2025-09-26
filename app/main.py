from fastapi import FastAPI
from app.routers import reports
from app.routers import ask
from app.routers import mongo

app = FastAPI(title="EleccIA Reporting API")

app.include_router(reports.router, prefix="/reports", tags=["Reports"])
app.include_router(ask.router, prefix="/ai", tags=["AI"])
app.include_router(mongo.router, prefix="/mongo", tags=["Mongo"])


@app.get("/")
def root():
    return {"message": "EleccIA Reporting API is running 🚀"}

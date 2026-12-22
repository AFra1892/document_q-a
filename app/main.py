from fastapi import FastAPI

from app.routers import documents, health

app = FastAPI(title="DocQA", version="0.1.0")

app.include_router(health.router)
app.include_router(documents.router)

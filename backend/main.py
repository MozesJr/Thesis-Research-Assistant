"""FastAPI application entrypoint."""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import settings
from database import init_db
from routers import chat, literature_review, papers

logging.basicConfig(level=logging.INFO if not settings.debug else logging.DEBUG)

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()
    import os
    os.makedirs(settings.image_storage_dir, exist_ok=True)


@app.include_router(papers.router)
@app.include_router(chat.router)
@app.include_router(literature_review.router)

app.mount(
    "/storage/images",
    StaticFiles(directory=settings.image_storage_dir),
    name="images",
)


@app.get("/health")
def health_check():
    return {"status": "ok", "app": settings.app_name}
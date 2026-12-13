import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .database import demo, init_local, local, storage_key
from .routers import car_router, listing_router, user_router
from .seed import seed
from .services.image_service import root


@asynccontextmanager
async def lifespan(app):
    if local:
        init_local()
        if demo:
            seed()
    elif not storage_key or not os.getenv("SUPABASE_URL", "").startswith("https://"):
        raise RuntimeError("Configure Supabase Storage in backend/.env")
    yield


app = FastAPI(lifespan=lifespan, title="Buy It Now")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
for module in (car_router, user_router, listing_router):
    app.include_router(module.router, prefix="/api")
if local:
    app.mount("/uploads", StaticFiles(directory=root))
    app.mount("/demo", StaticFiles(directory="demo"))

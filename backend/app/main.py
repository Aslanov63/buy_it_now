from fastapi.middleware.gzip import GZipMiddleware
import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from postgrest.exceptions import APIError
from storage3.exceptions import StorageApiError

from .routers import car_router, listing_router, user_router

app = FastAPI(title="Buy It Now")
app.add_middleware(GZipMiddleware, minimum_size=1500, compresslevel=4)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
for module in (car_router, user_router, listing_router):
    app.include_router(module.router, prefix="/api")


@app.exception_handler(APIError)
async def data_error(request, exc):
    if exc.code == "23505":
        return JSONResponse({"detail": "This record already exists."}, 409)
    code = str(exc.code or "")
    message = "Check the Supabase secret key and Data API permissions."
    if code.startswith(("42P01", "42703", "PGRST2")):
        message = "Check the Supabase tables, columns and relationships."
    elif code.startswith("23"):
        return JSONResponse({"detail": "Supabase rejected the submitted data."}, 422)
    return JSONResponse({"detail": f"Supabase Data API error ({code}). {message}"}, 502)


@app.exception_handler(StorageApiError)
async def storage_error(request, exc):
    return JSONResponse(
        {"detail": "Check access to the Supabase car-images bucket."}, 502
    )


@app.exception_handler(httpx.HTTPError)
async def network_error(request, exc):
    return JSONResponse(
        {"detail": "Cannot reach Supabase. Check the project URL and network."}, 503
    )

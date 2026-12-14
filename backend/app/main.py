from fastapi.middleware.gzip import GZipMiddleware
import httpx
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from postgrest.exceptions import APIError
from storage3.exceptions import StorageApiError

from .routers import car_router, listing_router, user_router

app = FastAPI(title="Buy It Now")
app.add_middleware(GZipMiddleware, minimum_size=1500, compresslevel=4)


@app.middleware("http")
async def protect_api(request, call_next):
    # Same-origin frontend via /api. Cross-origin scripts cannot set this
    # header without a successful CORS preflight.
    if request.method not in {"GET", "HEAD", "OPTIONS"} and (
        request.headers.get("x-buy-it-now") != "1"
        or request.headers.get("sec-fetch-site") == "cross-site"
    ):
        result = JSONResponse({"detail": "Invalid request origin"}, 403)
    else:
        result = await call_next(request)
    result.headers["X-Content-Type-Options"] = "nosniff"
    result.headers["X-Frame-Options"] = "DENY"
    result.headers["Referrer-Policy"] = "no-referrer"
    result.headers["Cache-Control"] = "no-store"
    return result


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    # Never echo passwords or request bodies in validation responses.
    return JSONResponse({"detail": [
        {"loc": e["loc"], "msg": e["msg"], "type": e["type"]}
        for e in exc.errors()
    ]}, 422)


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

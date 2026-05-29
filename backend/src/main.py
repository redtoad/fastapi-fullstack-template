from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes.weather import router as weather_router
from core.config import settings

app = FastAPI(
    title="My FastAPI App",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(weather_router, prefix=settings.API_V1_STR)


@app.get("/health", include_in_schema=False)
def health() -> dict:
    return {"status": "ok"}
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from app.api.routes.health import router as health_router
from app.api.routes.admin import router as admin_router
from app.api.routes.players import router as players_router
from app.services.riot_provider import riot_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await riot_client.close()
app = FastAPI(
    title="Riot Stats Backend",
    description="Backend service for collecting player stats from Riot API.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(admin_router)
app.include_router(players_router)

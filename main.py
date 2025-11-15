from fastapi import FastAPI
from contextlib import asynccontextmanager
import uvicorn

from app.db import init_db, close_db
from app.config import settings
from app.views import router as auth_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(
    title="HHTask API",
    description="Система аутентификации и авторизации с RBAC",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(auth_router)


@app.get("/")
async def root():
    return {
        "message": "Welcome to HHTask API",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


def main():
    uvicorn.run(
        "main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.DEBUG
    )


if __name__ == "__main__":
    main()

from fastapi import FastAPI

from src.api.users import router as users_router

app = FastAPI(
    title="FastAPI Template",
    description="FastAPI template with SQLAlchemy and Alembic",
    version="0.1.0",
)

app.include_router(users_router)


@app.get("/")
async def root():
    return {"message": "FastAPI Template is running!"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}

from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import engine, Base
from app.api.v1.routes import auth_router
from app.api.v1.routes import link_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="URL Shortener API", lifespan=lifespan)

app.include_router(auth_router)
app.include_router(link_router)

@app.get("/health")
def check_health():
    return {"status":"Ok"}


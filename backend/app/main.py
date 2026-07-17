from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import close_db, init_db
from app.routers import analysis_router, auth_router, dashboard_router, interview_router, resume_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: connect to MongoDB and register Beanie document models
    await init_db()
    yield
    # Shutdown: release the connection cleanly
    await close_db()


app = FastAPI(
    title="AI Resume Analyzer & Interview Assistant",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your frontend's origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(resume_router.router)
app.include_router(analysis_router.router)
app.include_router(interview_router.router)
app.include_router(dashboard_router.router)


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}

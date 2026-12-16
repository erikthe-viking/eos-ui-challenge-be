from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.database import create_tables, engine
from app.routers import jobs
from app.services.jobs import InvalidStatusChangeError, JobNotFoundError


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables(engine)
    yield
    await engine.dispose()


app = FastAPI(title="EOS Job Summary API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count"],
)

app.include_router(jobs.router, prefix="/api")


@app.exception_handler(JobNotFoundError)
async def job_not_found(request: Request, exc: JobNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(InvalidStatusChangeError)
async def invalid_status_change(request: Request, exc: InvalidStatusChangeError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

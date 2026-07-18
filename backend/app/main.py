from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.core.logger import logger
from app.core.database import engine, Base
from app.api.contact import router as contact_router

app = FastAPI(
    title="Landing Developer API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Error {request.url.path}: {str(exc)}")

    return JSONResponse(
        status_code=500,
        content={"detail": "Error. Try later"}
    )

Base.metadata.create_all(bind=engine)

app.include_router(contact_router)

@app.get("/api/health")
async def health_check():
    logger.info("Health check")
    return {"status": "ok"}
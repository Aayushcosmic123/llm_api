from fastapi import FastAPI

from src.core.config import get_settings

from src.routers.chat import router as chat_router

from src.core.exception_handlers import (
    register_exception_handlers
)


settings = get_settings()


app = FastAPI(

    title=settings.app_name,

    version=settings.app_version,

    debug=settings.debug,

    description="Provider-independent GenAI API"
)


register_exception_handlers(app)

app.include_router(chat_router)


@app.get("/")
def root():

    return {
        "message": "GenAI Backend is running"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }
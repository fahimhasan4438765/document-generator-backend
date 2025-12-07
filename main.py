from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from tortoise.contrib.fastapi import register_tortoise
import logging
import os
from db_config import TORTOISE_ORM

# Check for debug environment variable to enable verbose logging
DEBUG_LOGGING = os.getenv("DEBUG_LOGGING", "false").lower() == "true"

# Configure logging - warnings/errors by default, debug if DEBUG_LOGGING is set
LOG_LEVEL = logging.DEBUG if DEBUG_LOGGING else logging.WARNING
logging.basicConfig(
    level=LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)

if DEBUG_LOGGING:
    print("🔍 DEBUG LOGGING ENABLED - Set DEBUG_LOGGING=false to reduce log output")

# Set log levels for specific loggers based on DEBUG_LOGGING setting
LOGGER_LEVEL = logging.DEBUG if DEBUG_LOGGING else logging.WARNING
logging.getLogger("pdf_renderer").setLevel(LOGGER_LEVEL)
logging.getLogger("conversation").setLevel(LOGGER_LEVEL)
logging.getLogger("pdfgen").setLevel(LOGGER_LEVEL)
logging.getLogger("uvicorn").setLevel(logging.INFO if DEBUG_LOGGING else logging.WARNING)  # Keep uvicorn at INFO when debugging
logging.getLogger("file_upload").setLevel(LOGGER_LEVEL)
logging.getLogger("upload").setLevel(LOGGER_LEVEL)
logging.getLogger("auth").setLevel(LOGGER_LEVEL)
logging.getLogger("projects").setLevel(LOGGER_LEVEL)
logging.getLogger("cover_page").setLevel(LOGGER_LEVEL)
logging.getLogger("openai_optimized").setLevel(LOGGER_LEVEL)
logging.getLogger("validation").setLevel(LOGGER_LEVEL)
logging.getLogger("config").setLevel(LOGGER_LEVEL)

# Keep database-related logs at WARNING level
logging.getLogger("tortoise").setLevel(logging.WARNING)
logging.getLogger("tortoise.db_client").setLevel(logging.WARNING)
logging.getLogger("db").setLevel(logging.WARNING)
logging.getLogger("asyncpg").setLevel(logging.WARNING)
logging.getLogger("tortoise.backends").setLevel(logging.WARNING)

app = FastAPI(
    title="Erdbaron Document Generator",
    description="API for AI-guided document creation with persistence",
    version="0.1.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
from routers import upload, conversation, pdfgen, projects, auth, cover_page
app.include_router(upload.router, prefix="/upload", tags=["upload"])
app.include_router(conversation.router, prefix="/conversation", tags=["conversation"])
app.include_router(pdfgen.router, prefix="/documents", tags=["pdf"])
app.include_router(projects.router, prefix="/projects", tags=["projects"])
app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(cover_page.router, prefix="/cover-page", tags=["cover-page"])

# Register Tortoise ORM using the config from db_config.py
register_tortoise(
    app,
    config=TORTOISE_ORM,
    generate_schemas=False,  # Don't generate schemas - let Aerich handle migrations
    add_exception_handlers=True,
)

@app.get("/ping")
async def ping():
    return {"status": "ok"}
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import youtube, posts, n8n, social
from app.core.config import settings
from app.core.database import create_tables

app = FastAPI(
    title="Social Media Poster API",
    description="AI-powered YouTube video repurposing for social media",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(youtube.router, prefix="/api/v1/youtube", tags=["youtube"])
app.include_router(posts.router, prefix="/api/v1", tags=["posts"])
app.include_router(n8n.router, prefix="/api/v1/n8n", tags=["n8n"])
app.include_router(social.router, prefix="/api/v1/social", tags=["social"])

@app.on_event("startup")
async def startup_event():
    """Initialize database and validate API keys on startup"""
    create_tables()
    # Validate API keys are present
    required_keys = [
        "OPENROUTER_API_KEY",
        "HUGGINGFACE_API_KEY",
        "YOUTUBE_API_KEY",
        "N8N_WEBHOOK_URL"
    ]
    missing_keys = [key for key in required_keys if not getattr(settings, key.lower(), None)]
    if missing_keys:
        raise ValueError(f"Missing required environment variables: {', '.join(missing_keys)}")

@app.get("/")
async def root():
    return {"message": "Social Media Poster API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, links, analytics, redirect
from app.config import settings

app = FastAPI(title="LinkVault", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.CORS_ORIGINS.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routers first (more specific paths)
app.include_router(auth.router)
app.include_router(links.router)
app.include_router(analytics.router)

# Redirect router last (catches /{slug})
app.include_router(redirect.router)


@app.get("/health")
def health():
    return {"status": "ok"}

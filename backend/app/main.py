# backend/app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.chat_routes import router as chat_router
from backend.app.files_routes import router as file_router

app = FastAPI(
    title="AI Data Chat API",
    description="Backend for AI-powered dataframe analytics",
    version="1.0.0"
)

# -----------------------------------
# CORS
# -----------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change later in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------------
# INCLUDE ROUTES
# -----------------------------------


app.include_router(
    file_router,
    prefix="/api",
    tags=["Files"]
)

app.include_router(
    chat_router,
    prefix="/api",
    tags=["Chat"]
)



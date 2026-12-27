from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.review import router as review_router
from app.api.testgen import router as testgen_router
from app.api.github import router as github_router
from app.api.history import router as history_router

load_dotenv()

app = FastAPI(title="CodeSensei API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(review_router)
app.include_router(testgen_router)
app.include_router(github_router)
app.include_router(history_router)


@app.get("/api/health")
def health():
    return {"status": "ok"}

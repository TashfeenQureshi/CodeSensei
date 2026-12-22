from fastapi import FastAPI

app = FastAPI(title="CodeSensei API")


@app.get("/api/health")
def health():
    return {"status": "ok"}


from fastapi import FastAPI
from api import router

app = FastAPI(title="Dynamic Pricing Engine (Real Data)")
app.include_router(router, prefix="/api")

@app.get("/")
def health():
    return {"status": "Running with REAL dataset"}

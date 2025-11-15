from fastapi import FastAPI, Response
from models import HealthResponse

app = FastAPI(title="catalog")

@app.get("/health", response_model=HealthResponse)
async def health():
    payload = HealthResponse(service="catalog", status="healthy", dependencies={})
    return Response(content=payload.model_dump_json(), media_type="application/json", status_code=200)

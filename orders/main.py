import time
from typing import Dict
import httpx
from fastapi import FastAPI, Response
from models import HealthResponse, DependencyStatus

# Using Docker Compose service names so containers can talk over the internal network.
CATALOG_URL = "http://catalog:8001/health"
CART_URL = "http://cart:8002/health"
# Fail fast if a dependency hangs; any timeout => unhealthy
TIMEOUT_SECONDS = 2.0

app = FastAPI(title="orders")

async def check_dep(name: str, url: str) -> DependencyStatus:
    """
    Call a dependency's /health endpoint and measure latency.
    Any exception or non-200 response marks the dependency as 'unhealthy'.
    """
    start = time.perf_counter()
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
            r = await client.get(url)
        elapsed = (time.perf_counter() - start) * 1000.0
        if r.status_code == 200:
            return DependencyStatus(status="healthy", response_time_ms=elapsed)
        else:
            return DependencyStatus(status="unhealthy", response_time_ms=elapsed)
    except Exception:
        elapsed = (time.perf_counter() - start) * 1000.0
        return DependencyStatus(status="unhealthy", response_time_ms=elapsed)

@app.get("/health", response_model=HealthResponse)
async def health():
    """
    Aggregated health:
    - Compute self status based on dependencies (catalog, cart).
    - HTTP 200 if all deps healthy; otherwise HTTP 503 with details.
    """
    deps: Dict[str, DependencyStatus] = {}
    catalog = await check_dep("catalog", CATALOG_URL)
    cart = await check_dep("cart", CART_URL)

    deps["catalog"] = catalog
    deps["cart"] = cart

    all_healthy = all(d.status == "healthy" for d in deps.values())
    status = "healthy" if all_healthy else "unhealthy"
    http_status = 200 if all_healthy else 503

    payload = HealthResponse(service="orders", status=status, dependencies=deps)
    return Response(content=payload.model_dump_json(), media_type="application/json", status_code=http_status)

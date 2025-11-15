# Milestone 1 — E-commerce Health-Monitored Microservices (FastAPI + Docker)

## Project Title and Description
A minimal e-commerce skeleton composed of three FastAPI services:
- catalog — exposes product catalog health
- cart — represents user carts
- orders — orchestrator that depends on catalog and cart; its /health aggregates downstream health

This project focuses on service health monitoring and container orchestration rather than business logic.

## Architecture Overview
- Service boundaries: each service owns only its own health and concerns; orders knows only the public /health of catalog and cart.
- Communication pattern for health: orders calls http://catalog:8001/health and http://cart:8002/health over the Docker network using service names.
- Health flow: a client hits orders:/health -> orders checks its own status -> queries dependencies -> returns 200 if all are healthy, otherwise 503 with dependency details.
- Technology stack: FastAPI, Uvicorn, Pydantic, HTTPX (for inter-service calls), Docker, Docker Compose.

See the Mermaid diagram in `architecture-diagram.mmd` (export to PNG/PDF via any Mermaid tool).

## Prerequisites
- Docker & Docker Compose
- (Optional) Python 3.11+ if you want to run services locally without Docker

## Installation & Setup (Docker)
```bash
docker compose up --build
# Services:
#   orders  -> http://localhost:8000
#   catalog -> http://localhost:8001
#   cart    -> http://localhost:8002

Usage Instructions (Health Checks): 
# Aggregated (orders)
curl -s http://localhost:8000/health | jq

# Individual services
curl -s http://localhost:8001/health | jq
curl -s http://localhost:8002/health | jq


orders:/health returns 200 if catalog and cart are healthy; 503 otherwise.

catalog:/health and cart:/health return 200 in this milestone (no dependencies).

API Documentation:

All services - 

GET /health → JSON:

{
  "service": "service-name",
  "status": "healthy",
  "dependencies": {
    "other-service": { "status": "healthy", "response_time_ms": 12.3 }
  }
}

Status codes:

200 OK: self (and dependencies, if any) are healthy

503 Service Unavailable: any dependency unhealthy or timed out

Testing:

1. Bring the stack up:

docker compose up --build

2. Hit each endpoint (see “Usage”).

3. Negative test (simulate failure):

docker stop catalog
curl -s http://localhost:8000/health | jq   # expect status: "unhealthy" and HTTP 503
docker start catalog

4. Logs:

docker compose ps
docker logs orders --tail 100
docker logs catalog --tail 100
docker logs cart --tail 100

Project Structure - 

milestone1/
├── README.md
├── CODE_PROVENANCE.md
├── architecture-diagram.png
├── architecture-diagram.mmd
├── docker-compose.yml
├── .gitignore
├── catalog/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py
│   └── models.py
├── cart/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py
│   └── models.py
└── orders/
    ├── Dockerfile
    ├── requirements.txt
    ├── main.py
    └── models.py

Architectural Notes:

- Service boundaries: catalog and cart own their health; orders only calls their public /health.

- Communication: synchronous HTTP calls over Docker network using service names (catalog, cart).

- Health flow: client → orders:/health → parallel checks of deps → aggregate response (200/503).

- Resilience: HTTPX timeout (2s). Any non-200 or exception marks a dependency “unhealthy.”

Docker & Orchestration: 

- Exposed ports:

orders: 8000, catalog: 8001, cart: 8002

- Healthchecks (All services expose GET /health):

    - catalog/cart use container-internal checks.

    - Orders service (aggregated health):

        The orders service depends on catalog and cart. On GET /health, it:

        1. Makes HTTP requests to each dependency’s /health endpoint.

        2. Measures response time.

        3. Aggregates results and returns:

            - 200 OK if all dependencies are healthy

            - 503 Service Unavailable if any dependency is unhealthy or times out

        Example response (healthy):

        {
        "service": "orders",
        "status": "healthy",
        "dependencies": {
            "catalog": { "status": "healthy", "response_time_ms": 18.7 },
            "cart":    { "status": "healthy", "response_time_ms": 12.5 }
        }
        }

License:
Educational use.
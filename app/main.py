import os
import time
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

app = FastAPI(
    title="Order Inventory Service",
    description="Cloud-native microservice for DevOps CI/CD & Kubernetes reference",
    version="1.0.0",
)

# Prometheus Metrics
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "http_status"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
)

class Item(BaseModel):
    id: int
    name: str
    sku: str
    quantity: int
    price: float

# In-memory store (backed by RDS PostgreSQL in production via DATABASE_URL)
INVENTORY_DB: dict[int, Item] = {
    1: Item(id=1, name="Server Rack 42U", sku="HW-RACK-42", quantity=12, price=899.99),
    2: Item(id=2, name="NVMe Enterprise SSD 4TB", sku="HW-SSD-4T", quantity=45, price=420.50),
}

@app.middleware("http")
async def prometheus_middleware(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time

    if request.url.path != "/metrics":
        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=request.url.path,
            http_status=response.status_code,
        ).inc()
        REQUEST_LATENCY.labels(
            method=request.method,
            endpoint=request.url.path,
        ).observe(duration)

    return response

@app.get("/health", tags=["Probes"])
def health_check():
    return {"status": "healthy", "environment": os.getenv("APP_ENV", "local")}

@app.get("/ready", tags=["Probes"])
def readiness_check():
    # In production, verify database connection pool here
    return {"status": "ready"}

@app.get("/metrics", tags=["Observability"])
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.get("/api/v1/items", response_model=List[Item], tags=["Inventory"])
def list_items():
    return list(INVENTORY_DB.values())

@app.get("/api/v1/items/{item_id}", response_model=Item, tags=["Inventory"])
def get_item(item_id: int):
    if item_id not in INVENTORY_DB:
        raise HTTPException(status_code=404, detail="Item not found")
    return INVENTORY_DB[item_id]

@app.post("/api/v1/items", response_model=Item, status_code=201, tags=["Inventory"])
def create_item(item: Item):
    if item.id in INVENTORY_DB:
        raise HTTPException(status_code=409, detail="Item ID already exists")
    INVENTORY_DB[item.id] = item
    return item

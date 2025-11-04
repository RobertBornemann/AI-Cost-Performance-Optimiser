from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from ..models import RequestProfile, CostBreakdown, CacheSimInput, CacheSimResult, PricingEntry
from ..pricing import load_pricing, build_index, get_price
from ..cost_engine import estimate_cost
from ..cache_sim import simulate_cache
import os

PRICING_PATH = os.getenv("PRICING_PATH", "data/pricing.yml")

app = FastAPI(title="AI Cost Optimizer")

# CORS for local Next.js (http://localhost:3000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

entries: list[PricingEntry] = load_pricing(PRICING_PATH)
INDEX = build_index(entries)

@app.get("/pricing", response_model=list[PricingEntry])
def list_pricing():
    return entries

@app.post("/estimate", response_model=CostBreakdown)
def estimate(profile: RequestProfile):
    try:
        price = get_price(INDEX, profile.provider, profile.model)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return estimate_cost(profile, price)

@app.post("/simulate_cache", response_model=CacheSimResult)
def cache_sim(body: CacheSimInput):
    try:
        price = get_price(INDEX, body.profile.provider, body.profile.model)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return simulate_cache(body.profile, price, body.infra_cost_per_day)

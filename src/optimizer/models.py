from typing import Literal, List, Tuple
from pydantic import BaseModel, Field

Provider = Literal["openai", "anthropic", "meta", "mistral"]

class PricingEntry(BaseModel):
    provider: Provider
    model: str
    input_per_1k: float = Field(ge=0)
    output_per_1k: float = Field(ge=0)
    latency_ms: int = Field(ge=0)

class RequestProfile(BaseModel):
    provider: Provider
    model: str
    requests_per_day: int = Field(ge=1, le=1_000_000)
    avg_input_tokens: int = Field(ge=0, le=200_000)
    avg_output_tokens: int = Field(ge=0, le=200_000)
    cache_hit_rate: float = Field(0.0, ge=0.0, le=1.0)
    streaming: bool = False  # reserved for later

class CostBreakdown(BaseModel):
    cost_per_request: float
    daily_cost: float
    monthly_cost: float
    yearly_cost: float
    tokens_in_per_req: int
    tokens_out_per_req: int

class CacheSimInput(BaseModel):
    profile: RequestProfile
    infra_cost_per_day: float = Field(ge=0)

class CacheSimResult(BaseModel):
    baseline_daily_cost: float
    cached_daily_cost: float
    api_savings_per_day: float
    infra_cost_per_day: float
    net_savings_per_day: float

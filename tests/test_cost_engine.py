from src.optimizer.models import RequestProfile, PricingEntry
from src.optimizer.cost_engine import cost_per_request, estimate_cost

def test_cost_math_simple():
    price = PricingEntry(provider="openai", model="x", input_per_1k=1.0, output_per_1k=2.0, latency_ms=100)
    profile = RequestProfile(
        provider="openai", model="x", requests_per_day=100,
        avg_input_tokens=300, avg_output_tokens=500, cache_hit_rate=0.0
    )
    cpr = cost_per_request(profile, price)
    # (300/1000)*1.0 + (500/1000)*2.0 = 0.3 + 1.0 = 1.3
    assert abs(cpr - 1.3) < 1e-9

    br = estimate_cost(profile, price)
    assert abs(br.daily_cost - 130.0) < 1e-9

def test_estimate_cost_rounding():
    price = PricingEntry(provider="openai", model="x", input_per_1k=0.15, output_per_1k=0.60, latency_ms=100)
    prof = RequestProfile(provider="openai", model="x", requests_per_day=5000, avg_input_tokens=300, avg_output_tokens=500, cache_hit_rate=0.2)
    res = estimate_cost(prof, price)
    assert res.cost_per_request == 0.28  # 0.276 → 0.28
    assert res.daily_cost == 1380.00

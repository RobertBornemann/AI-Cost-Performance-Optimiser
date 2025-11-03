from .models import RequestProfile, PricingEntry, CacheSimResult
from .cost_engine import estimate_cost

def r2(x: float) -> float: return float(f"{x:.2f}")

def simulate_cache(profile: RequestProfile, price: PricingEntry, infra_cost_per_day: float) -> CacheSimResult:
    # baseline (no cache)
    p0 = profile.model_copy(update={"cache_hit_rate": 0.0})
    baseline = estimate_cost(p0, price)

    # with cache
    pc = profile  # profile already carries desired cache_hit_rate
    cached = estimate_cost(pc, price)

    api_savings = baseline.daily_cost - cached.daily_cost
    net = api_savings - infra_cost_per_day

    return CacheSimResult(
        baseline_daily_cost=r2(baseline.daily_cost),
        cached_daily_cost=r2(cached.daily_cost),
        api_savings_per_day=r2(api_savings),
        infra_cost_per_day=r2(infra_cost_per_day),
        net_savings_per_day=r2(net),
    )

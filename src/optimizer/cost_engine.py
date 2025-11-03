from .models import RequestProfile, PricingEntry, CostBreakdown

def cost_per_request(profile: RequestProfile, price: PricingEntry) -> float:
    eff_in = profile.avg_input_tokens * (1.0 - profile.cache_hit_rate)
    eff_out = profile.avg_output_tokens * (1.0 - profile.cache_hit_rate)
    return (eff_in/1000.0) * price.input_per_1k + (eff_out/1000.0) * price.output_per_1k

def r2(x: float) -> float: return float(f"{x:.2f}")

def estimate_cost(profile: RequestProfile, price: PricingEntry) -> CostBreakdown:
    cpr = cost_per_request(profile, price)
    daily = cpr * profile.requests_per_day
    return CostBreakdown(
        cost_per_request=r2(cpr),
        daily_cost=r2(daily),
        monthly_cost=r2(daily * 30.0),
        yearly_cost=r2(daily * 365.0),
        tokens_in_per_req=int(round(profile.avg_input_tokens * (1.0 - profile.cache_hit_rate))),
        tokens_out_per_req=int(round(profile.avg_output_tokens * (1.0 - profile.cache_hit_rate))),
    )

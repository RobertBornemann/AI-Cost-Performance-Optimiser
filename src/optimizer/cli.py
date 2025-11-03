# src/optimizer/cli.py
import json
from typing import Optional
import typer

from .models import RequestProfile
from .pricing import load_pricing, build_index, get_price
from .cost_engine import estimate_cost
from .cache_sim import simulate_cache

app = typer.Typer(help="AI Cost Optimizer CLI")

def _load_index(pricing_path: str):
    entries = load_pricing(pricing_path)
    return build_index(entries), entries

@app.command()
def estimate(
    *,
    provider: str = typer.Option(..., "--provider", "-p", help="Provider id (e.g., openai)"),
    model: str = typer.Option(..., "--model", "-m", help="Model name as in pricing file"),
    rpd: int = typer.Option(..., "--rpd", help="Requests per day"),
    inp: int = typer.Option(..., "--inp", help="Avg input tokens"),
    out: int = typer.Option(..., "--out", help="Avg output tokens"),
    cache: float = typer.Option(0.0, "--cache", help="Cache hit rate 0..1"),
    pricing_path: str = typer.Option("data/pricing.yml", "--pricing-path", help="Path to pricing file"),
):
    """Estimate costs for a workload profile."""
    idx, _ = _load_index(pricing_path)
    price = get_price(idx, provider, model)
    prof = RequestProfile(
        provider=provider, model=model, requests_per_day=rpd,
        avg_input_tokens=inp, avg_output_tokens=out, cache_hit_rate=cache
    )
    res = estimate_cost(prof, price)
    typer.echo(res.model_dump_json(indent=2))

@app.command("cache-sim")
def cache_sim(
    *,
    provider: str = typer.Option(..., "--provider", "-p"),
    model: str = typer.Option(..., "--model", "-m"),
    rpd: int = typer.Option(..., "--rpd"),
    inp: int = typer.Option(..., "--inp"),
    out: int = typer.Option(..., "--out"),
    cache: float = typer.Option(..., "--cache", help="Cache hit rate 0..1"),
    infra: float = typer.Option(..., "--infra", help="Infra cost per day (e.g., Redis)"),
    pricing_path: str = typer.Option("data/pricing.yml", "--pricing-path"),
):
    """Simulate net savings from caching."""
    idx, _ = _load_index(pricing_path)
    price = get_price(idx, provider, model)
    prof = RequestProfile(
        provider=provider, model=model, requests_per_day=rpd,
        avg_input_tokens=inp, avg_output_tokens=out, cache_hit_rate=cache
    )
    res = simulate_cache(prof, price, infra_cost_per_day=infra)
    typer.echo(res.model_dump_json(indent=2))

@app.command("list-pricing")
def list_pricing(
    *,
    pricing_path: str = typer.Option("data/pricing.yml", "--pricing-path"),
    provider: Optional[str] = typer.Option(None, "--provider", "-p"),
):
    """List available provider/model entries."""
    _, entries = _load_index(pricing_path)
    rows = [e.model_dump() for e in entries if (provider is None or e.provider == provider)]
    typer.echo(json.dumps(rows, indent=2))

if __name__ == "__main__":
    app()

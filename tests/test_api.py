from fastapi.testclient import TestClient
from src.optimizer.api.main import app

client = TestClient(app)

def test_estimate_endpoint():
    payload = {
        "provider":"openai","model":"gpt-4o-mini",
        "requests_per_day":5000,"avg_input_tokens":300,"avg_output_tokens":500,
        "cache_hit_rate":0.2,"streaming":False
    }
    r = client.post("/estimate", json=payload)
    assert r.status_code == 200
    body = r.json()
    assert body["daily_cost"] == 1380.00

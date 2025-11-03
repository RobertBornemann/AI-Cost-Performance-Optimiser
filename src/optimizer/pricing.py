import yaml
from typing import Dict, List, Tuple
from .models import PricingEntry

def load_pricing(path: str) -> List[PricingEntry]:
    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    return [PricingEntry.model_validate(x) for x in raw]

def build_index(entries: List[PricingEntry]) -> Dict[Tuple[str, str], PricingEntry]:
    idx = {}
    for e in entries:
        key = (e.provider, e.model)
        if key in idx:
            raise ValueError(f"Duplicate pricing entry for {e.provider}/{e.model}")
        idx[key] = e
    return idx

def get_price(index: Dict[Tuple[str, str], PricingEntry], provider: str, model: str) -> PricingEntry:
    key = (provider, model)
    if key not in index:
        raise KeyError(f"Unknown provider/model {provider}/{model}")
    return index[key]
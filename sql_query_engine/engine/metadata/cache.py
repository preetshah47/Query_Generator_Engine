from typing import Dict, Any

_CACHE: Dict[str, Any] = {}


def get_cache() -> Dict[str, Any]:
    """
    Returns the in-memory metadata cache.
    """
    return _CACHE


def seed_cache(data: Dict[str, Any]):
    """
    Seed the in-memory cache with a dict structure:
    {
      "sale_order": {...},
      "res_partner": {...}
    }
    """
    _CACHE.update(data)

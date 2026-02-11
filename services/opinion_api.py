# services/opinion_api.py
import aiohttp
from typing import List, Dict

class OpinionAPI:
    def __init__(self, api_key: str, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.headers = {"apikey": api_key}

    async def get_recent_markets(self, limit: int = 20):
    url = f"{self.base_url}/market"
    params = {
        "page": 1,
        "limit": limit,
        "marketType": 2,
        "sortBy": 1,
    }

    try:
        async with self.session.get(url, params=params, timeout=15) as r:
            if r.status != 200:
                # ❗ НЕ роняем трекер из-за 5xx
                return []

            data = await r.json()
            return data.get("data", [])

    except Exception:
        # ❗ Любая сеть = просто "нет данных"
        return []


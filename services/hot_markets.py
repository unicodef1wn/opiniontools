# services/hot_markets.py

import aiohttp
from typing import List, Dict, Optional

from config import OPINION_API_KEY, OPINION_BASE_URL


class OpinionHotMarkets:
    """
    Получение горячих маркетов (топ по объёму за 24ч)
    через Opinion OpenAPI
    """

    def __init__(self):
        self.headers = {
            "apikey": OPINION_API_KEY,
            "Content-Type": "application/json",
        }

    async def get_top_markets(self, limit: int = 20) -> List[Dict]:
        url = f"{OPINION_BASE_URL}/market"
        params = {
            "limit": limit,
            "page": 1,
            "sortBy": 5,        # volume24h desc
            "marketType": 2,    # all markets
            "status": "activated",
        }

        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=self.headers, params=params) as r:
                if r.status != 200:
                    return []

                data = await r.json()
                return data.get("result", {}).get("list", []) or []

    @staticmethod
    def market_url(market: Dict) -> Optional[str]:
        """
        Универсально достаём id маркета
        """
        topic_id = (
            market.get("topicId")
            or market.get("marketId")
            or market.get("id")
        )
        if not topic_id:
            return None

        return f"https://app.opinion.trade/detail?topicId={topic_id}&type=multi"

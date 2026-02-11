import requests
from bs4 import BeautifulSoup

BASE_URL = "https://opinionanalytics.xyz/markets"


def get_latest_markets(limit: int = 20) -> list[dict]:
    """
    Возвращает список последних маркетов
    """
    resp = requests.get(BASE_URL, timeout=20)
    if resp.status_code != 200:
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    table = soup.find("table")
    if not table:
        return []

    markets = []
    rows = table.find_all("tr")[1:limit + 1]

    for row in rows:
        cols = row.find_all("td")
        if len(cols) < 6:
            continue

        try:
            # Название маркета
            market = cols[1].get_text(strip=True)

            # Event + topicId
            event_elem = cols[2].find("a", href=True)
            topic_id = None
            if event_elem and "topicId=" in event_elem["href"]:
                topic_id = event_elem["href"].split("topicId=")[1].split("&")[0]

            # Category
            category = cols[3].get_text(strip=True)

            if topic_id:
                markets.append({
                    "topic_id": topic_id,
                    "market": market,
                    "category": category,
                })
        except Exception:
            continue

    return markets

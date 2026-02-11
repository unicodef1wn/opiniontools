import re
import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


BASE_URL = "https://opinionanalytics.xyz"
OPINION_APP_URL = "https://app.opinion.trade"


def create_session() -> requests.Session:
    session = requests.Session()
    retry_strategy = Retry(
        total=3,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        backoff_factor=1,
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


_session = create_session()


def get_wallet_bets(wallet_address: str, page: int = 1, page_size: int = 5) -> list[dict]:
    """
    Возвращает список последних сделок кошелька
    """
    url = (
        f"{BASE_URL}/user?"
        f"makerAddress={wallet_address}"
        f"&page={page}"
        f"&pageSize={page_size}"
    )

    headers = {
        "User-Agent": "Mozilla/5.0 (OpinionTools Bot)"
    }

    resp = _session.get(url, headers=headers, timeout=30)
    if resp.status_code != 200:
        return []

    return parse_html_table(resp.text)


def parse_html_table(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table")
    if not table:
        return []

    rows = table.find_all("tr")[1:]
    bets: list[dict] = []

    for row in rows:
        cols = row.find_all("td")
        if len(cols) < 9:
            continue

        # SIDE (BUY / SELL)
        side_elem = cols[2].find("span")
        side = side_elem.text.strip() if side_elem else None

        # ASSET (YES / NO)
        asset_elem = cols[3].find("span")
        asset = asset_elem.text.strip() if asset_elem else None

        # 🔥 MARKET TITLE (title attr)
        market_title = None
        market_span = cols[5].find(
            "span",
            class_="text-gray-700"
        )
        if market_span and market_span.has_attr("title"):
            market_title = market_span["title"].strip()

        # TOPIC ID
        topic_id = None
        event_link = cols[5].find("a", href=True)
        if event_link:
            m = re.search(r"topicId=(\d+)", event_link["href"])
            if m:
                topic_id = m.group(1)

        # PRICE
        try:
            price = float(cols[6].text.strip())
        except Exception:
            price = 0.0

        # SHARES
        try:
            shares = float(cols[7].text.strip().replace(",", ""))
        except Exception:
            shares = 0.0

        # AMOUNT
        try:
            amount = float(
                cols[8]
                .text.strip()
                .replace("$", "")
                .replace(",", "")
            )
        except Exception:
            amount = 0.0

        if not (side and asset and market_title):
            continue

        bets.append({
            "side": side.upper(),
            "asset": asset.upper(),
            "market_title": market_title,
            "price": price,
            "shares": shares,
            "amount": amount,
            "topic_id": topic_id,
        })

    return bets

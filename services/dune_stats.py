from dune_client.client import DuneClient

DUNE_API_KEY = "c7nDu7pLnzilRNrIZT3ZisvWYLAYGgw2"

# Your working forked queries
Q_VOLUME_24H = 6334159
Q_TRADES_24H = 6334181
Q_TVL = 6334191

dune = DuneClient(api_key=DUNE_API_KEY)


# --------------------------
# Universal query runner
# --------------------------
def run_query(qid: int):
    """Executes get_latest_result and prints debug output."""
    try:
        resp = dune.get_latest_result(qid)
        rows = resp.result.rows or []

        print("\n" + "=" * 80)
        print(f"[DUNE] Query {qid}")
        print(f"Rows count: {len(rows)}")
        if rows:
            print("Sample row keys:", list(rows[0].keys()))
            print("Sample row:", rows[0])
        print("=" * 80 + "\n")

        return rows

    except Exception as e:
        print(f"[DUNE] ERROR {qid}: {e}")
        return []


# --------------------------
# 24h Volume
# --------------------------
def get_volume_24h() -> float:
    rows = run_query(Q_VOLUME_24H)
    if not rows:
        return 0.0

    # Sort by Day → take most recent
    rows_sorted = sorted(rows, key=lambda x: x["Day"])
    last = rows_sorted[-1]

    return float(last.get("Volume", 0.0))


# --------------------------
# 24h Trades
# --------------------------
def get_trades_24h() -> int:
    rows = run_query(Q_TRADES_24H)
    if not rows:
        return 0

    rows_sorted = sorted(rows, key=lambda x: x["Day"])
    last = rows_sorted[-1]

    return int(last.get("Transactions", 0))


# --------------------------
# TVL
# --------------------------
def get_tvl() -> float:
    rows = run_query(Q_TVL)
    if not rows:
        return 0.0

    rows_sorted = sorted(rows, key=lambda x: x["hour"])
    last = rows_sorted[-1]

    return float(last.get("TVL", 0.0))


# --------------------------
# Final merged stats
# --------------------------
def fetch_daily_stats():
    return {
        "volume": get_volume_24h(),
        "trades": get_trades_24h(),
        "tvl": get_tvl(),
    }

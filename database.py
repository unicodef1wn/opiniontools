import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "bot.db"



# =========================
# CONNECTION
# =========================

def get_conn():
    return sqlite3.connect(DB_PATH)


# =========================
# INIT / MIGRATIONS
# =========================

def init_db():
    conn = get_conn()
    c = conn.cursor()

    # -------- USERS --------
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            chat_id INTEGER PRIMARY KEY,
            language TEXT DEFAULT 'en'
        )
    """)

    # auto-migration: track_markets
    try:
        c.execute("ALTER TABLE users ADD COLUMN track_markets INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass  # column already exists

    # -------- WALLETS --------
    c.execute("""
        CREATE TABLE IF NOT EXISTS wallets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER NOT NULL,
            external_addr TEXT NOT NULL,
            internal_addr TEXT,
            track_buy INTEGER DEFAULT 1,
            track_sell INTEGER DEFAULT 1,
            UNIQUE(chat_id, external_addr)
        )
    """)

    # -------- KNOWN ORDERS --------
    c.execute("""
        CREATE TABLE IF NOT EXISTS known_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            wallet_id INTEGER NOT NULL,
            order_hash TEXT NOT NULL,
            last_fill_time INTEGER DEFAULT 0,
            UNIQUE(wallet_id, order_hash)
        )
    """)

    # -------- KNOWN MARKETS --------
    c.execute("""
        CREATE TABLE IF NOT EXISTS known_markets (
            market_id INTEGER PRIMARY KEY
        )
    """)

    conn.commit()
    conn.close()


# =========================
# USERS
# =========================

def db_set_user_language(chat_id: int, lang: str):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT OR IGNORE INTO users (chat_id, language) VALUES (?, ?)",
        (chat_id, lang),
    )
    c.execute(
        "UPDATE users SET language=? WHERE chat_id=?",
        (lang, chat_id),
    )
    conn.commit()
    conn.close()


def db_get_user_language(chat_id: int) -> str:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT language FROM users WHERE chat_id=?", (chat_id,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else "en"


def db_toggle_market_tracking(chat_id: int) -> bool:
    conn = get_conn()
    c = conn.cursor()

    c.execute(
        "INSERT OR IGNORE INTO users (chat_id) VALUES (?)",
        (chat_id,),
    )

    c.execute(
        "UPDATE users SET track_markets = 1 - track_markets WHERE chat_id=?",
        (chat_id,),
    )
    conn.commit()

    c.execute(
        "SELECT track_markets FROM users WHERE chat_id=?",
        (chat_id,),
    )
    value = c.fetchone()[0]
    conn.close()
    return bool(value)


def db_get_market_tracking(chat_id: int) -> bool:
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "SELECT track_markets FROM users WHERE chat_id=?",
        (chat_id,),
    )
    row = c.fetchone()
    conn.close()
    return bool(row[0]) if row else False


# =========================
# WALLETS
# =========================

def db_add_wallet(
    chat_id: int,
    external_addr: str,
    internal_addr: str | None,
    track_buy: int,
    track_sell: int,
):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        INSERT INTO wallets
        (chat_id, external_addr, internal_addr, track_buy, track_sell)
        VALUES (?, ?, ?, ?, ?)
    """, (chat_id, external_addr, internal_addr, track_buy, track_sell))
    conn.commit()
    conn.close()


def db_add_wallet_safe(
    chat_id: int,
    external_addr: str,
    track_buy: int,
    track_sell: int,
):
    try:
        db_add_wallet(
            chat_id=chat_id,
            external_addr=external_addr,
            internal_addr=None,
            track_buy=track_buy,
            track_sell=track_sell,
        )
    except sqlite3.IntegrityError:
        # wallet already exists — silently ignore
        pass


def db_get_wallets(chat_id: int) -> list[dict]:
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT id, external_addr, track_buy, track_sell
        FROM wallets
        WHERE chat_id=?
    """, (chat_id,))
    rows = c.fetchall()
    conn.close()

    return [
        {
            "id": r[0],
            "external_addr": r[1],
            "track_buy": r[2],
            "track_sell": r[3],
        }
        for r in rows
    ]


def db_update_wallet_mode(wallet_id: int, track_buy: int, track_sell: int):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        UPDATE wallets
        SET track_buy=?, track_sell=?
        WHERE id=?
    """, (track_buy, track_sell, wallet_id))
    conn.commit()
    conn.close()


def db_delete_wallet(wallet_id: int):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM wallets WHERE id=?", (wallet_id,))
    conn.commit()
    conn.close()


def db_delete_all_wallets(chat_id: int):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM wallets WHERE chat_id=?", (chat_id,))
    conn.commit()
    conn.close()

def db_count_users() -> int:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users")
    count = c.fetchone()[0]
    conn.close()
    return count


def db_count_wallets() -> int:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM wallets")
    count = c.fetchone()[0]
    conn.close()
    return count


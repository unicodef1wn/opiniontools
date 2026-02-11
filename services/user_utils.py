from database import get_conn

def get_user_language(chat_id: int) -> str:
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT language FROM users WHERE chat_id=?", (chat_id,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else "ru"

import sqlite3

conn = sqlite3.connect("bot.db")
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS users (
    chat_id INTEGER PRIMARY KEY,
    language TEXT DEFAULT 'ru',
    track_new_markets INTEGER DEFAULT 0
)
""")

conn.commit()
conn.close()

print("DB INIT COMPLETED")

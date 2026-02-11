import sqlite3

conn = sqlite3.connect("bot.db")
c = conn.cursor()

c.execute("PRAGMA table_info(users)")
print("Users table columns:")
for row in c.fetchall():
    print(row)

conn.close()

import sqlite3

def init_db():
    conn = sqlite3.connect("bot.db")
    cursor = conn.cursor()

    cursor.execute("CREATE TABLE IF NOT EXISTS users ( user_id INTEGER PRIMARY KEY,"
                   "name TEXT)"
                   "")

    cursor.execute("CREATE TABLE IF NOT EXISTS log"
                   "(log_id INTEGER PRIMARY KEY,"
                   "user_id INTEGER,"
                   "user_text TEXT,"
                   "bot_text TEXT)"
                   "")

    conn.commit()
    conn.close()

def save_user(user_id, name):
    conn = sqlite3.connect("bot.db")
    cursor = conn.cursor()

    cursor.execute("INSERT OR REPLACE INTO users (user_id, name) VALUES (?, ?)",
                   (user_id, name))

    conn.commit()
    conn.close()


def get_user(user_id):
    conn = sqlite3.connect("bot.db")
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM users WHERE user_id=?", (user_id,))
    result = cursor.fetchone()
    conn.close()

    return result[0] if result else None

def log(user_id, user_text, bot_text):
    conn = sqlite3.connect("bot.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM log")
    count = cursor.fetchone()[0]

    cursor.execute("INSERT INTO log (log_id, user_id, user_text, bot_text) VALUES (?, ?, ?, ?)",
                   (count, user_id, user_text, bot_text))
    conn.commit()
    conn.close()
import sqlite3

def get_connection():
    return sqlite3.connect("supply_chain.db", check_same_thread=False)

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Buffer table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS buffer (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item TEXT
    )
    """)

    # Warehouse table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS warehouse (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        item TEXT
    )
    """)

    # Logs
    cur.execute("""
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        message TEXT
    )
    """)

    conn.commit()
    conn.close()
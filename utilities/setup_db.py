import sqlite3

def setup_database(db_file="world_state.db"):
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    # Agents table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS agents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        role TEXT,
        personality TEXT,
        goals TEXT,
        ethics TEXT,
        color TEXT
    )
    """)

    # Memories table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS memories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        agent_name TEXT,
        memory TEXT,
        embedding BLOB,
        FOREIGN KEY (agent_name) REFERENCES agents(name)
    )
    """)

    # Events table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event TEXT
    )
    """)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    setup_database()

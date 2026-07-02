
import sqlite3
import os

DB_FILE = "metrics.db"

def main():
    # Connect to (or create) the database file
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # --- CPU metrics table ---
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cpu_metrics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        cpu_usage REAL NOT NULL
    );
    """)

    # --- Memory metrics table ---
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS memory_metrics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        total_memory INTEGER NOT NULL,
        used_memory INTEGER NOT NULL,
        available_memory INTEGER NOT NULL,
        memory_percent REAL NOT NULL
    );
    """)

    # --- Disk metrics table ---
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS disk_metrics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        drive_letter TEXT NOT NULL,
        total_space INTEGER NOT NULL,
        used_space INTEGER NOT NULL,
        free_space INTEGER NOT NULL,
        usage_percent REAL NOT NULL
    );
    """)

    # --- Process metrics table ---
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS process_metrics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        process_id INTEGER NOT NULL,
        process_name TEXT NOT NULL,
        cpu_usage REAL NOT NULL,
        memory_usage INTEGER NOT NULL,
        runtime_seconds INTEGER NOT NULL,
        user_name TEXT
    );
    """)

    conn.commit()
    conn.close()
    print(f" SQLite database and tables created successfully at: {os.path.abspath(DB_FILE)}")

if __name__ == "__main__":
    main()


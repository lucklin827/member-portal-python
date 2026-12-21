import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NEW_DB_PATH = os.path.join(BASE_DIR, "app_extra.db")


def create_new_database():
    conn = sqlite3.connect(NEW_DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )

    conn.commit()
    conn.close()
    print("已建立新資料庫：", NEW_DB_PATH)


if __name__ == "__main__":
    create_new_database()
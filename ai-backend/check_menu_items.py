
import sys
import os
import mysql.connector

# Ensure app module can be found
sys.path.append(os.getcwd())

def check_db():
    try:
        conn = mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password="",
            database="floating_flavors_db",
            port=3306
        )
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id, name FROM menu_items")
        rows = cur.fetchall()
        print("REAL DB ITEMS:")
        for r in rows:
            print(f"- {r['name']}")
        conn.close()
    except Exception as e:
        print(f"DB Error: {e}")

if __name__ == "__main__":
    check_db()


import socket
import mysql.connector
from app.db.db_loader import get_connection

def check_port(host, port):
    print(f"Checking if something is listening on {host}:{port}...")
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(2)
    try:
        s.connect((host, port))
        print(f"✅ Success: Something is listening on port {port}.")
        s.close()
        return True
    except socket.error as e:
        print(f"❌ Failure: Could not connect to port {port}. Error: {e}")
        print("   -> This usually means XAMPP/MySQL is NOT running.")
        return False

def test_mysql_login():
    print("\nAttempting MySQL Login (root/empty execution)...")
    try:
        conn = get_connection()
        print("✅ Success: Logged into MySQL database!")
        print(f"   Server Info: {conn.get_server_info()}")
        
        # Check database existence
        cur = conn.cursor()
        cur.execute("SHOW DATABASES LIKE 'floating_flavors_db'")
        result = cur.fetchone()
        if result:
            print("✅ Success: Database 'floating_flavors_db' exists.")
            
            # Check table existence
            cur.execute("SHOW TABLES LIKE 'menu_items'")
            tbl = cur.fetchone()
            if tbl:
                print("✅ Success: Table 'menu_items' exists.")
            else:
                print("❌ Failure: Table 'menu_items' NOT found. You may need to run migration/SQL script.")
        else:
            print("❌ Failure: Database 'floating_flavors_db' NOT found.")
        
        conn.close()
    except mysql.connector.Error as err:
        print(f"❌ Login Failed: {err}")

if __name__ == "__main__":
    print("="*50)
    print("   DATABASE DIAGNOSTIC TOOL")
    print("="*50)
    
    port_open = check_port("127.0.0.1", 3306)
    
    if port_open:
        test_mysql_login()
    else:
        print("\n⚠️  SOLUTION:")
        print("1. Open XAMPP Control Panel.")
        print("2. Look for 'MySQL' in the list.")
        print("3. Click the 'Start' button next to MySQL.")
        print("4. Wait for it to turn green and show port 3306.")
        print("5. Come back here and ask me to try again.")
    print("="*50)

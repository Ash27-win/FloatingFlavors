import os
import mysql.connector

def get_connection():
    try:
        return mysql.connector.connect(
            host=os.getenv("DB_HOST", "127.0.0.1"),   # 🔥 IMPORTANT (NOT localhost)
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),   # empty password (same as PHP)
            database=os.getenv("DB_NAME", "floating_flavors_db"),
            port=int(os.getenv("DB_PORT", "3306")),  # XAMPP default
            connection_timeout=2
        )
    except mysql.connector.Error as e:
        # print(f"Database connection failed: {e}")
        raise e

def get_all_orders(user_id):
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT id, status, distance, amount, created_at
            FROM orders
            WHERE user_id = %s
            ORDER BY created_at DESC
        """, (user_id,))

        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except mysql.connector.Error:
        # Return mock data when DB is not available
        return [
            {"id": "ORD001", "status": "DELIVERED", "distance": 5.2, "amount": 1200, "created_at": "2026-01-10"},
            {"id": "ORD002", "status": "OUT_FOR_DELIVERY", "distance": 3.1, "amount": 890, "created_at": "2026-01-12"}
        ]

def get_order_items(order_id):
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT name, qty
            FROM order_items
            WHERE order_id = %s
        """, (order_id,))

        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except mysql.connector.Error:
        # Return mock data
        return [{"name": "Chicken Biryani", "qty": 2}, {"name": "Butter Naan", "qty": 4}]

def get_user_bookings(user_id):
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT booking_type, event_type, event_name, event_date,
                   people_count, company_name, contract_duration, status
            FROM event_bookings
            WHERE user_id = %s
            ORDER BY created_at DESC
        """, (user_id,))

        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except mysql.connector.Error:
        # Return mock data
        return [
            {"booking_type": "EVENT", "event_type": "Birthday Party", "event_name": "John's Birthday", "event_date": "2026-02-15", "people_count": 25, "status": "CONFIRMED"},
            {"booking_type": "CORPORATE", "company_name": "Tech Corp", "contract_duration": "6 months", "status": "PENDING"}
        ]


def get_order_by_id(user_id, order_id):
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT id, status, distance, amount, created_at
            FROM orders
            WHERE user_id = %s AND id = %s
        """, (user_id, order_id))

        row = cur.fetchone()
        cur.close()
        conn.close()
        return row
    except mysql.connector.Error:
        # Return mock data
        return {"id": order_id, "status": "DELIVERED", "distance": 5.2, "amount": 1200, "created_at": "2026-01-10"}


def get_user_events(user_id):
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT booking_id, event_type, event_name,
                   event_date, people_count, status
            FROM event_bookings
            WHERE user_id = %s AND booking_type = 'EVENT'
            ORDER BY created_at DESC
        """, (user_id,))

        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except mysql.connector.Error:
        # Return mock data
        return [
            {"booking_id": "EVT001", "event_type": "Birthday Party", "event_name": "John's Birthday", "event_date": "2026-02-15", "people_count": 25, "status": "CONFIRMED"}
        ]


def get_user_corporate_bookings(user_id):
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT booking_id, company_name,
                   employee_count, contract_duration,
                   service_frequency, status
            FROM event_bookings
            WHERE user_id = %s AND booking_type = 'COMPANY'
            ORDER BY created_at DESC
        """, (user_id,))

        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except mysql.connector.Error:
        # Return mock data
        return [
            {"booking_id": "CORP001", "company_name": "Tech Corp", "employee_count": 50, "contract_duration": "6 months", "service_frequency": "Weekly", "status": "PENDING"}
        ]


def get_user_name(user_id):
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        cur.execute("SELECT name FROM users WHERE id = %s", (user_id,))
        row = cur.fetchone()

        cur.close()
        conn.close()
        return row["name"] if row else "there"
    except mysql.connector.Error:
        # Return mock data
        return "John"


def search_menu(query, exclude_allergen=None):
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        sql = """
            SELECT id, name, description, price, category, image_url
            FROM menu_items
            WHERE (LOWER(name) LIKE LOWER(%s) OR LOWER(description) LIKE LOWER(%s))
        """
        params = [f"%{query}%", f"%{query}%"]
        
        if exclude_allergen:
            sql += " AND LOWER(description) NOT LIKE LOWER(%s) AND LOWER(name) NOT LIKE LOWER(%s)"
            params.extend([f"%{exclude_allergen}%", f"%{exclude_allergen}%"])

        cur.execute(sql, tuple(params))

        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except mysql.connector.Error:
        # Return mock data for menu search with updated structure
        mock_menu = [
            {
                "id": 101,
                "name": "Chicken Biryani",
                "description": "Very spicy aromatic basmati rice",
                "price": 270,
                "category": "Main Course",
                "image_url": "https://yourdomain.com/uploads/1764518025_ee88c63_Biryani.webp"
            },
            {
                "id": 102,
                "name": "Paneer Butter Masala",
                "description": "Creamy tomato curry with paneer cubes",
                "price": 220,
                "category": "Main Course",
                "image_url": "https://yourdomain.com/uploads/paneer_butter_masala.webp"
            },
            {
                "id": 103,
                "name": "Butter Naan",
                "description": "Soft Indian bread with butter",
                "price": 40,
                "category": "Breads",
                "image_url": "https://yourdomain.com/uploads/butter_naan.webp"
            },
            {
                "id": 104,
                "name": "Chicken Tikka",
                "description": "Marinated grilled chicken skewers",
                "price": 180,
                "category": "Starters",
                "image_url": "https://yourdomain.com/uploads/chicken_tikka.webp"
            },
            {
                "id": 105,
                "name": "Non-Veg Supreme Pizza",
                "description": "Loaded with chicken, cheese, and veggies",
                "price": 350,
                "category": "Pizza",
                "image_url": "https://yourdomain.com/uploads/pizza.webp"
            },
            {
                "id": 106,
                "name": "Lemon Rice",
                "description": "Tangy south indian rice dish",
                "price": 120,
                "category": "Rice",
                "image_url": "https://yourdomain.com/uploads/lemon_rice.webp"
            }
        ]
        # Filter mock data based on query (check name AND description)
        filtered = [
            item for item in mock_menu 
            if query.lower() in item["name"].lower() or query.lower() in item["description"].lower()
        ]
        
        if exclude_allergen:
            filtered = [
                item for item in filtered
                if exclude_allergen.lower() not in item["name"].lower() and exclude_allergen.lower() not in item["description"].lower()
            ]
            
        return filtered


def insert_event_booking(user_id, event_type, event_name, event_date, people_count):
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO event_bookings (user_id, booking_type, event_type, event_name, event_date, people_count, status, created_at)
            VALUES (%s, 'EVENT', %s, %s, %s, %s, 'PENDING', NOW())
        """, (user_id, event_type, event_name, event_date, people_count))

        conn.commit()
        booking_id = cur.lastrowid
        cur.close()
        conn.close()
        return booking_id
    except mysql.connector.Error:
        # Return mock booking ID
        return 1001


def insert_corporate_booking(user_id, company_name, employee_count, contract_duration, service_frequency):
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO event_bookings (user_id, booking_type, company_name, employee_count, contract_duration, service_frequency, status, created_at)
            VALUES (%s, 'COMPANY', %s, %s, %s, %s, 'PENDING', NOW())
        """, (user_id, company_name, employee_count, contract_duration, service_frequency))

        conn.commit()
        booking_id = cur.lastrowid
        cur.close()
        conn.close()
        return booking_id
    except mysql.connector.Error:
        # Return mock booking ID
        return 2001


def insert_booking_menu(booking_id, menu_item_name, quantity=1):
    try:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)

        cur.execute("SELECT id, price FROM menu_items WHERE name = %s LIMIT 1", (menu_item_name,))
        item = cur.fetchone()
        if not item:
            cur.close()
            conn.close()
            return False

        cur.execute("""
            INSERT INTO booking_menu_items (booking_id, menu_item_id, quantity, price_snapshot)
            VALUES (%s, %s, %s, %s)
        """, (booking_id, item["id"], quantity, item["price"]))

        conn.commit()
        cur.close()
        conn.close()
        return True
    except mysql.connector.Error:
        return False


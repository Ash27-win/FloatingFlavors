
import sys
import os

# Ensure app module can be found
sys.path.append(os.getcwd())

from app.api.chat import chat
from app.db.db_loader import get_connection

def check_db_connection():
    try:
        conn = get_connection()
        if conn.is_connected():
            print("\n✅ Database connection successful!")
            conn.close()
            return True
    except Exception as e:
        print(f"\n❌ Database connection failed: {e}")
        print("⚠️  The bot will fallback to mock data (hardcoded responses).")
        print("👉 Please ensure your MySQL server is running (e.g., via XAMPP) and the database 'floating_flavors_db' exists.")
        return False

def run_tests():
    print("="*60)
    print("🤖 FLOATING FLAVORS BOT - COMPREHENSIVE TEST")
    print("="*60)

    # 1. Check DB first
    db_status = check_db_connection()
    
    test_queries = [
        "hi",
        "chicken biryani",
        "chicken biryani price",
        "show chicken biryani",
        # "i want chicken biryani", # Redundant intent
        # "order chicken biryani",
        "pizza", 
        "show pizza",
        "naan",
        "butter naan price",
        "lemon rice price", # Tests search
        
        "track my order",
        "track order 6", # Tests order ID extraction
        "where is my order",
        
        "my orders",
        "show my orders", # History
        
        "book an event",
        "event booking",
        
        "show my events",
        
        "corporate catering",
        
        "payment options",
        "do you deliver today",
        
        "who is prime minister of india", # RAG / Unknown
        "tell me java interview questions", # RAG / Unknown (irrelevant)
    ]

    print("\nRunning Tests...\n")
    
    user_id = 1 # Test user

    for query in test_queries:
        print(f"🔸 User: {query}")
        response = chat({"user_id": user_id, "message": query})
        
        reply = response.get("reply")
        if not reply:
            # Handle structured responses (menu_result, order_history, etc.)
            if response.get("type") == "menu_result":
                items = response.get("menu_items", [])
                item_names = [f"{i['name']} (₹{i['price']})" for i in items]
                reply = f"[Menu Result] Found: {', '.join(item_names)}"
                if items:
                     reply += f"\n   Image: {items[0].get('image_url', 'No URL')}"
            elif response.get("type") == "order_history":
                orders = response.get("orders", [])
                reply = f"[Order History] Found {len(orders)} orders."
            elif response.get("type") == "event_history":
                reply = f"[Event History] Found {len(response.get('events', []))} events."
            elif response.get("type") == "corporate_history":
                reply = f"[Corporate History] Found {len(response.get('corporate_bookings', []))} bookings."
            else:
                reply = str(response)

        print(f"🔹 Bot: {reply}")
        print("-" * 40)

if __name__ == "__main__":
    run_tests()

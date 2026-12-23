"""
Real Chatbot API Test with Database Queries
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

# Test user ID
USER_ID = "test_user_123"

# Test queries from user (first 20 for quick test)
test_queries = [
    # Greetings
    "hi", "hello", "hey", "good evening",
    # Menu Search
    "chicken biryani", "veg biryani", "pizza", "butter naan", "gulab jamun",
    # Tracking
    "track my order", "where is my order", "order status", "delivery status",
    # Order History
    "my orders", "order history",
    # Event Booking
    "book an event", "birthday catering",
    # Corporate Booking
    "corporate catering", "office lunch",
    # Payment
    "how can i pay", "payment options",
    # Delivery Info
    "what are your delivery hours", "delivery charges",
    # Support
    "contact support", "help",
    # Nonsense
    "asdfghjkl",
    # Out of Scope
    "who is prime minister of india"
]

print("🧪 REAL CHATBOT API TEST WITH DATABASE")
print("=" * 80)
print()

results = []

for i, query in enumerate(test_queries, 1):
    print(f"{i:2d}. Testing: \"{query}\"")
    try:
        payload = {
            "user_id": USER_ID,
            "message": query
        }

        response = requests.post(f"{BASE_URL}/chat", json=payload, timeout=10)
        response.raise_for_status()

        result = response.json()
        results.append({
            "query": query,
            "response": result,
            "status": "SUCCESS"
        })

        # Print key info
        if "reply" in result:
            print(f"    Reply: {result['reply'][:100]}...")
        elif "type" in result:
            print(f"    Type: {result['type']}")
            if "menu_items" in result:
                print(f"    Menu Items: {len(result['menu_items'])}")
            elif "orders" in result:
                print(f"    Orders: {len(result['orders'])}")
            elif "events" in result:
                print(f"    Events: {len(result['events'])}")
            elif "corporate_bookings" in result:
                print(f"    Corporate: {len(result['corporate_bookings'])}")

    except requests.exceptions.RequestException as e:
        print(f"    ERROR: {str(e)}")
        results.append({
            "query": query,
            "error": str(e),
            "status": "ERROR"
        })
    except Exception as e:
        print(f"    UNEXPECTED ERROR: {str(e)}")
        results.append({
            "query": query,
            "error": str(e),
            "status": "ERROR"
        })

    print()
    time.sleep(0.5)  # Small delay between requests

print("📊 TEST SUMMARY")
print("=" * 80)

success_count = sum(1 for r in results if r["status"] == "SUCCESS")
error_count = len(results) - success_count

print(f"Total queries tested: {len(results)}")
print(f"Successful responses: {success_count}")
print(f"Errors: {error_count}")
print()

if error_count > 0:
    print("🚨 ERRORS FOUND:")
    for result in results:
        if result["status"] == "ERROR":
            print(f"• {result['query']}: {result['error']}")

print()
print("✅ SUCCESSFUL RESPONSES:")
for result in results:
    if result["status"] == "SUCCESS":
        resp = result["response"]
        response_type = resp.get("type", "reply")
        print(f"• {result['query']} → {response_type}")

# Save detailed results
with open("test_results.json", "w") as f:
    json.dump(results, f, indent=2)

print()
print("📄 Detailed results saved to test_results.json")
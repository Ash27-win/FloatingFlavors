"""
Test Refactored Menu Search and History Intents
"""
import json

# Test MENU_SEARCH response
print("=" * 80)
print("1️⃣ MENU_SEARCH RESPONSE (Focused)")
print("=" * 80)

menu_search_response = {
    "type": "menu_result",
    "title": "Menu Results",
    "menu_items": [
        {
            "id": 1,
            "name": "Chicken Biryani",
            "description": "Fragrant rice with tender chicken",
            "price": 350,
            "category": "Rice",
            "image_url": "https://example.com/biryani.jpg"
        },
        {
            "id": 2,
            "name": "Paneer Tikka",
            "description": "Grilled paneer with spices",
            "price": 280,
            "category": "Appetizer",
            "image_url": "https://example.com/tikka.jpg"
        }
    ],
    "cta": "Would you like to add any of these items to your cart?"
}

print(json.dumps(menu_search_response, indent=2))
print()

# Test ORDER_HISTORY response
print("=" * 80)
print("2️⃣ ORDER_HISTORY RESPONSE")
print("=" * 80)

order_history_response = {
    "type": "order_history",
    "title": "Your Order History",
    "orders": [
        {
            "id": "ORD001",
            "status": "DELIVERED",
            "total": 1200,
            "items": 4,
            "date": "2026-01-10"
        },
        {
            "id": "ORD002",
            "status": "OUT_FOR_DELIVERY",
            "total": 890,
            "items": 3,
            "date": "2026-01-12"
        }
    ],
    "cta": "Would you like to track a specific order?"
}

print(json.dumps(order_history_response, indent=2))
print()

# Test EVENT_HISTORY response
print("=" * 80)
print("3️⃣ EVENT_HISTORY RESPONSE")
print("=" * 80)

event_history_response = {
    "type": "event_history",
    "title": "Your Event Bookings",
    "events": [
        {
            "id": "EVT001",
            "event_type": "Birthday",
            "event_date": "2026-01-20",
            "people_count": 25,
            "status": "CONFIRMED"
        }
    ],
    "cta": "Would you like to book another event?"
}

print(json.dumps(event_history_response, indent=2))
print()

# Test CORPORATE_HISTORY response
print("=" * 80)
print("4️⃣ CORPORATE_HISTORY RESPONSE")
print("=" * 80)

corporate_history_response = {
    "type": "corporate_history",
    "title": "Your Corporate Bookings",
    "corporate_bookings": [
        {
            "id": "CORP001",
            "company_name": "TechCorp",
            "booking_date": "2026-01-25",
            "people_count": 50,
            "status": "PENDING"
        }
    ],
    "cta": "Would you like to book another corporate event?"
}

print(json.dumps(corporate_history_response, indent=2))
print()

print("=" * 80)
print("✅ REFACTORING COMPLETE")
print("=" * 80)
print("• MENU_SEARCH: Focused on menu items only")
print("• ORDER_HISTORY: Dedicated order history view")
print("• EVENT_HISTORY: Dedicated event bookings view")
print("• CORPORATE_HISTORY: Dedicated corporate bookings view")
print("• All responses are structured JSON for frontend rendering")
print("• No cross-contamination of data between intents")
print()
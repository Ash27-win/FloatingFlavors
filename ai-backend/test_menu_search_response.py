"""
Test Menu Search Flow with Comprehensive Data Response
"""
import json

# Simulated test to show the enhanced MENU_SEARCH flow
test_queries = [
    "chicken biryani",
    "search for pizza",
    "find butter chicken",
    "i want naan"
]

menu_items_mock = [
    {
        "id": 1,
        "name": "Chicken Biryani",
        "description": "Fragrant rice with tender chicken",
        "price": 350,
        "category": "Rice",
        "image_url": "https://..."
    }
]

user_orders_mock = [
    {
        "id": "ORD001",
        "status": "DELIVERED",
        "total": 1200,
        "items": 4
    },
    {
        "id": "ORD002",
        "status": "OUT_FOR_DELIVERY",
        "total": 890,
        "items": 3
    }
]

user_events_mock = [
    {
        "id": "EVT001",
        "event_type": "Birthday",
        "event_date": "2026-01-20",
        "people_count": 25,
        "status": "CONFIRMED"
    }
]

user_corporate_mock = [
    {
        "id": "CORP001",
        "company_name": "TechCorp",
        "booking_date": "2026-01-25",
        "people_count": 50,
        "status": "PENDING"
    }
]

print("=" * 80)
print("COMPREHENSIVE MENU SEARCH RESPONSE STRUCTURE")
print("=" * 80)
print()

print("📋 INTENT: MENU_SEARCH")
print("Query: 'chicken biryani'")
print()

print("Response Structure:")
response = {
    "reply": "Found 1 menu item(s) matching 'chicken biryani':\n\n**Chicken Biryani**\nDescription: Fragrant rice with tender chicken\nPrice: ₹350\n\n📦 **Your Orders (2)**:\n- Order ORD001: Status: DELIVERED\n- Order ORD002: Status: OUT_FOR_DELIVERY\n\n🎉 **Your Event Bookings (1)**:\n- Birthday: 2026-01-20\n\n🏢 **Your Corporate Bookings (1)**:\n- TechCorp: 2026-01-25\n\nWould you like to add any of these items to your cart or make a new booking?",
    "menu_items": menu_items_mock,
    "user_orders": user_orders_mock,
    "user_events": user_events_mock,
    "user_corporate_bookings": user_corporate_mock
}

print(json.dumps(response, indent=2))
print()

print("=" * 80)
print("KEY FEATURES:")
print("=" * 80)
print("✅ Menu items with full details (name, description, price, image)")
print("✅ User's order history (last 3 orders with status)")
print("✅ User's event bookings (last 3 events with dates)")
print("✅ User's corporate bookings (last 3 with company names)")
print("✅ Friendly reminder to add items or create new bookings")
print("✅ Structured JSON response for API consumption")
print()

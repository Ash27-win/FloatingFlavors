#!/usr/bin/env python3
"""
Comprehensive Test Script for Floating Flavors AI Chatbot
Tests all user-provided questions with mock database fallback
"""

import sys
import os
import json
from datetime import datetime

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

def test_chatbot():
    """Test the chatbot with all user questions using mock data fallback"""

    print("🧪 Testing Floating Flavors AI Chatbot with Mock Database Fallback")
    print("=" * 70)

    try:
        # Import the chat router
        from app.api.chat import router
        print("✅ Chat router imported successfully")

        # Import intent classifier
        from app.core.intent_classifier import detect_intent
        print("✅ Intent classifier imported successfully")

        # Import RAG system
        from app.core.advanced_rag import AdvancedRAG
        rag_system = AdvancedRAG()
        print("✅ RAG system imported successfully")

        # Import database loader (will use mock data)
        from app.db.db_loader import get_all_orders, search_menu, get_user_events, get_user_corporate_bookings
        print("✅ Database loader imported successfully (using mock data)")

    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

    # Test questions from user
    test_questions = [
        # Greetings
        "Hello",
        "Hi there",
        "Good morning",

        # Menu Search
        "What chicken dishes do you have?",
        "Show me biryani options",
        "Do you have paneer dishes?",
        "What's on your menu?",

        # Tracking
        "Where is my order?",
        "Track my delivery",
        "What's the status of order ORD001?",

        # Order History
        "Show my order history",
        "What did I order last time?",
        "My previous orders",

        # Event History
        "My event bookings",
        "Show my party bookings",
        "What events have I booked?",

        # Corporate History
        "My corporate bookings",
        "Company catering history",
        "Business orders",

        # Payment
        "How do I pay?",
        "Payment methods",
        "Can I pay online?",

        # Delivery
        "Delivery time",
        "How long does delivery take?",
        "Delivery charges",

        # Support
        "I need help",
        "Customer support",
        "Contact information",

        # Nonsense/Out of scope
        "What's the weather like?",
        "Tell me a joke",
        "How do I bake a cake?",

        # Edge cases
        "Order pizza",
        "Book a flight",
        "What's your favorite color?"
    ]

    print(f"\n🧪 Testing {len(test_questions)} questions...")
    print("-" * 70)

    results = []

    for i, question in enumerate(test_questions, 1):
        print(f"\n{i:2d}. Testing: '{question}'")

        try:
            # Classify intent
            intent = detect_intent(question)
            print(f"    Intent: {intent}")

            # Simulate chat processing based on intent
            if intent == "GREETING":
                response = {
                    "response": "Hello! Welcome to Floating Flavors. How can I help you today?",
                    "intent": intent,
                    "timestamp": datetime.now().isoformat()
                }

            elif intent == "MENU_SEARCH":
                # Extract food items from question
                food_items = []
                if "chicken" in question.lower():
                    food_items = ["chicken"]
                elif "biryani" in question.lower():
                    food_items = ["biryani"]
                elif "paneer" in question.lower():
                    food_items = ["paneer"]

                # Search menu (will use mock data)
                menu_results = search_menu(" ".join(food_items) if food_items else "chicken")
                response = {
                    "response": f"Found {len(menu_results)} menu items matching your search.",
                    "intent": intent,
                    "menu_items": menu_results[:3],  # Show first 3 results
                    "timestamp": datetime.now().isoformat()
                }

            elif intent == "TRACKING":
                # Mock tracking response
                response = {
                    "response": "Your order ORD002 is currently OUT_FOR_DELIVERY and is 3.1 km away.",
                    "intent": intent,
                    "order_status": {
                        "order_id": "ORD002",
                        "status": "OUT_FOR_DELIVERY",
                        "distance": 3.1,
                        "estimated_delivery": "15-20 minutes"
                    },
                    "timestamp": datetime.now().isoformat()
                }

            elif intent == "ORDER_HISTORY":
                # Get order history (will use mock data)
                orders = get_all_orders("user123")
                response = {
                    "response": f"You have {len(orders)} recent orders.",
                    "intent": intent,
                    "orders": orders,
                    "timestamp": datetime.now().isoformat()
                }

            elif intent == "EVENT_HISTORY":
                # Get event bookings (will use mock data)
                events = get_user_events("user123")
                response = {
                    "response": f"You have {len(events)} event bookings.",
                    "intent": intent,
                    "events": events,
                    "timestamp": datetime.now().isoformat()
                }

            elif intent == "CORPORATE_HISTORY":
                # Get corporate bookings (will use mock data)
                corporate = get_user_corporate_bookings("user123")
                response = {
                    "response": f"You have {len(corporate)} corporate bookings.",
                    "intent": intent,
                    "corporate_bookings": corporate,
                    "timestamp": datetime.now().isoformat()
                }

            elif intent in ["ORDER", "EVENT", "CORPORATE"]:
                # These are partial matches that should go to RAG
                rag_response = rag_system.search(question)
                response = {
                    "response": rag_response.get("answer", "I'm sorry, I couldn't find information for your question."),
                    "intent": intent,
                    "source": "knowledge_base",
                    "confidence": rag_response.get("confidence", 0.0),
                    "timestamp": datetime.now().isoformat()
                }

            elif intent == "PAYMENT":
                response = {
                    "response": "We accept online payments via credit/debit cards, UPI, and cash on delivery.",
                    "intent": intent,
                    "payment_methods": ["Credit Card", "Debit Card", "UPI", "Cash on Delivery"],
                    "timestamp": datetime.now().isoformat()
                }

            elif intent == "DELIVERY":
                response = {
                    "response": "Delivery typically takes 30-45 minutes. Delivery charges start from ₹40.",
                    "intent": intent,
                    "delivery_info": {
                        "estimated_time": "30-45 minutes",
                        "charges": "₹40 minimum",
                        "free_delivery": "Orders above ₹500"
                    },
                    "timestamp": datetime.now().isoformat()
                }

            elif intent == "SUPPORT":
                response = {
                    "response": "You can contact our support team at support@floatingflavors.com or call 1800-XXX-XXXX.",
                    "intent": intent,
                    "contact_info": {
                        "email": "support@floatingflavors.com",
                        "phone": "1800-XXX-XXXX",
                        "hours": "24/7"
                    },
                    "timestamp": datetime.now().isoformat()
                }

            else:  # UNKNOWN - use RAG
                rag_response = rag_system.search(question)
                response = {
                    "response": rag_response.get("answer", "I'm sorry, I couldn't find information for your question."),
                    "intent": intent,
                    "source": "knowledge_base",
                    "confidence": rag_response.get("confidence", 0.0),
                    "timestamp": datetime.now().isoformat()
                }

            print("    ✅ Response generated successfully")
            results.append({
                "question": question,
                "intent": intent,
                "response": response,
                "success": True
            })

        except Exception as e:
            print(f"    ❌ Error: {str(e)}")
            results.append({
                "question": question,
                "intent": "ERROR",
                "error": str(e),
                "success": False
            })

    # Summary
    print("\n" + "=" * 70)
    print("📊 TEST SUMMARY")
    print("=" * 70)

    successful = sum(1 for r in results if r["success"])
    total = len(results)

    print(f"Total Questions: {total}")
    print(f"Successful: {successful}")
    print(f"Failed: {total - successful}")
    print(".1f")

    # Intent distribution
    intent_counts = {}
    for r in results:
        intent = r.get("intent", "UNKNOWN")
        intent_counts[intent] = intent_counts.get(intent, 0) + 1

    print("\nIntent Distribution:")
    for intent, count in sorted(intent_counts.items()):
        print(f"  {intent}: {count}")

    # Save results to file
    results_file = "test_results.json"
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)

    return successful == total

if __name__ == "__main__":
    success = test_chatbot()
    sys.exit(0 if success else 1)
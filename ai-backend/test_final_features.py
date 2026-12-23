
import sys
import os
import unittest
from unittest.mock import patch, MagicMock

# Ensure app module can be found
sys.path.append(os.getcwd())

from app.api.chat import chat, user_session

# Mock Data
MOCK_ORDERS = [
    {"id": 101, "status": "OUT_FOR_DELIVERY", "distance": 2.5, "amount": 500, "created_at": "2023-10-27"},
    {"id": 100, "status": "DELIVERED", "distance": 0, "amount": 450, "created_at": "2023-10-20"}
]

MOCK_MENU = [
    {"id": 1, "name": "Chicken Biryani", "price": 300, "image_url": "http://img.com/biryani.jpg", "description": "Spicy rice"},
    {"id": 2, "name": "Lemon Rice", "price": 150, "image_url": "http://img.com/lemon.jpg", "description": "Tangy rice"}
]

class TestFinalFeatures(unittest.TestCase):
    
    def setUp(self):
        # Reset session
        user_session.clear()
        self.user_id = 999

    @patch('app.api.chat.get_all_orders')
    @patch('app.api.chat.get_order_items')
    def test_smart_order_memory(self, mock_items, mock_orders):
        print("\n[TEST] Smart Order Memory")
        mock_orders.return_value = MOCK_ORDERS
        mock_items.return_value = [{"name": "Chicken Biryani", "qty": 2}]
        
        resp = chat({"user_id": self.user_id, "message": "what was my last order?"})
        print(f"Reply: {resp.get('message', resp.get('reply'))}")
        
        self.assertIn("OUT_FOR_DELIVERY", str(resp))
        self.assertIn("Chicken Biryani", str(resp))
        # Verify NO auto-add, just text/chips
        self.assertEqual(resp['type'], 'text')
        self.assertIn("Repeat This Order", resp['quick_replies'])

    @patch('app.api.chat.get_all_orders')
    def test_delivery_intelligence(self, mock_orders):
        print("\n[TEST] Delivery Intelligence")
        mock_orders.return_value = MOCK_ORDERS
        
        resp = chat({"user_id": self.user_id, "message": "why is likely late?"}) # Trigger DELIVERY_QUERY
        # Note: intent_classifier keywords: "late", "delayed", "slow", "why" + "delivery"
        # Since logic isn't mocked for classifier, we rely on the phrases.
        # Let's use a clear phrase.
        resp = chat({"user_id": self.user_id, "message": "why is the delivery late?"}) 
        print(f"Reply: {resp.get('message', resp.get('reply'))}")
        
        self.assertIn("traffic", str(resp).lower())
        self.assertIn("2.5 km", str(resp)) # Check distance usage

    @patch('app.api.chat.search_menu')
    def test_session_context_add(self, mock_search):
        print("\n[TEST] Session Context Add")
        # Ensure search returns single item so context is saved
        mock_search.return_value = [MOCK_MENU[0]]
        
        # 1. Search
        chat({"user_id": self.user_id, "message": "show chicken biryani"})
        # 2. Add That
        resp = chat({"user_id": self.user_id, "message": "add that"})
        print(f"Type: {resp.get('type')}")
        
        self.assertEqual(resp['type'], 'add_to_cart')
        self.assertEqual(resp['cart_item']['name'], "Chicken Biryani")

    @patch('app.api.chat.AdvancedRAG')
    def test_smart_fallback(self, mock_rag_cls):
        print("\n[TEST] Smart Fallback")
        # Mock RAG failure
        mock_rag = MagicMock()
        mock_rag.search.return_value = "I am sorry, I don't know."
        mock_rag_cls.return_value = mock_rag
        
        resp = chat({"user_id": self.user_id, "message": "random gibberish"})
        print(f"Reply: {resp.get('message', resp.get('reply'))}")
        
        self.assertIn("I can help you with", str(resp))
        self.assertIn("Track Order", resp['quick_replies'])

if __name__ == '__main__':
    unittest.main()

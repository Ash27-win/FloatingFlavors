import os
import sys
import unittest
from unittest.mock import patch, MagicMock

# Add current workspace to path
sys.path.append(os.getcwd())

from app.core.intent_classifier import detect_intent
from app.core.advanced_rag import AdvancedRAG
from app.core.session_manager import RedisSessionManager
from app.core.recommendation_engine import RecommendationEngine
from app.api.chat import chat, ChatResponse

class TestConciergeUpgrades(unittest.TestCase):
    
    def test_intent_classifier_accuracy(self):
        print("\n[TEST] Intent Classifier Accuracy")
        # In-domain intent checks
        self.assertEqual(detect_intent("where is my order"), "TRACKING")
        self.assertEqual(detect_intent("status of my order"), "TRACKING")
        self.assertEqual(detect_intent("order id 13"), "TRACKING")
        self.assertEqual(detect_intent("hello there"), "GREETING")
        self.assertEqual(detect_intent("what did i order last"), "LAST_ORDER")
        self.assertEqual(detect_intent("why is my delivery late"), "DELIVERY_QUERY")
        self.assertEqual(detect_intent("add chicken biryani to cart"), "ADD_TO_CART")
        self.assertEqual(detect_intent("add that"), "ADD_TO_CART")
        self.assertEqual(detect_intent("suggest some popular food"), "RECOMMENDATION")
        self.assertEqual(detect_intent("book an event catering"), "EVENT")
        self.assertEqual(detect_intent("corporate catering contracts"), "CORPORATE")
        
        # Out-of-domain rejection check
        self.assertEqual(detect_intent("how to write code in python"), "UNKNOWN")
        self.assertEqual(detect_intent("who won the match yesterday"), "UNKNOWN")
        self.assertEqual(detect_intent("what is the weather today in New York"), "UNKNOWN")

    @patch('app.core.advanced_rag.SentenceTransformer')
    def test_advanced_rag_faiss(self, mock_transformer):
        print("\n[TEST] Advanced RAG and FAISS Indexing")
        # Mock SentenceTransformer encoding to return dummy vectors
        mock_model = MagicMock()
        mock_model.encode.return_value = [[0.1] * 384]
        mock_transformer.return_value = mock_model
        
        # Instantiate AdvancedRAG
        rag = AdvancedRAG()
        self.assertIsNotNone(rag.documents)
        self.assertTrue(len(rag.documents) > 0)
        
        # Test query search
        res = rag.search("what is the delivery timing?")
        print(f"RAG search output: {res}")
        self.assertTrue(isinstance(res, str))

    def test_redis_session_manager(self):
        print("\n[TEST] Redis Session Manager with Fallback")
        # Instantiate session manager (defaults to local memory fallback if Redis isn't running)
        manager = RedisSessionManager(socket_timeout=0.1)
        user_id = "test_user_999"
        
        # Get session
        session = manager.get_session(user_id)
        self.assertIsNotNone(session)
        self.assertIn("last_menu_item", session)
        
        # Save session updates
        session["last_menu_item"] = "Lemon Rice"
        session["last_order_id"] = 42
        manager.save_session(user_id, session)
        
        # Fetch again and check
        updated_session = manager.get_session(user_id)
        self.assertEqual(updated_session["last_menu_item"], "Lemon Rice")
        self.assertEqual(updated_session["last_order_id"], 42)
        
        # Clean up
        manager.clear_session(user_id)

    @patch('app.core.recommendation_engine.search_menu')
    def test_recommendation_engine(self, mock_search):
        print("\n[TEST] Recommendation Engine")
        # Mock all menu items in the system
        mock_search.return_value = [
            {"id": 1, "name": "Spicy Chicken Biryani", "description": "Highly spiced chicken biryani", "category": "Main Course", "price": 280, "image_url": "biryani.jpg"},
            {"id": 2, "name": "Lemon Rice Combo", "description": "Tangy yellow rice thali meal", "category": "Main Course", "price": 150, "image_url": "rice.jpg"},
            {"id": 3, "name": "Paneer Tikka", "description": "Grilled marinated cottage cheese", "category": "Starters", "price": 220, "image_url": "paneer.jpg"},
            {"id": 4, "name": "Mango Lassi", "description": "Fresh sweet mango yogurt drink", "category": "Beverages", "price": 90, "image_url": "lassi.jpg"}
        ]
        
        engine = RecommendationEngine()
        
        # Test spicy filter
        spicy_recs = engine.get_recommendations("user1", "spicy")
        self.assertTrue(any("biryani" in item["name"].lower() for item in spicy_recs))
        
        # Test veg filter
        veg_recs = engine.get_recommendations("user1", "veg")
        self.assertTrue(all("chicken" not in item["name"].lower() for item in veg_recs))
        
        # Test combo filter
        combo_recs = engine.get_recommendations("user1", "combo")
        self.assertTrue(any("combo" in item["name"].lower() for item in combo_recs))

if __name__ == '__main__':
    unittest.main()

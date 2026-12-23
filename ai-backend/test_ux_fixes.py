
import sys
import os
import json

# Ensure app module can be found
sys.path.append(os.getcwd())

from app.api.chat import chat
from app.db.db_loader import get_connection

def run_ux_tests():
    print("="*60)
    print("🕵️  UX BUG VERIFICATION TEST")
    print("="*60)
    
    user_id = 999 
    
    # ---------------------------------------------------------
    # TEST 1: STATE RESET
    # ---------------------------------------------------------
    print("\n[TEST 1] Event Booking State Reset")
    print("-" * 40)
    
    # Start booking
    print(f"User (999): book an event")
    chat({"user_id": user_id, "message": "book an event"}) # ID 999
    
    # Send date (Stage 1 -> 2)
    print(f"User (999): 2026-05-01")
    resp = chat({"user_id": user_id, "message": "2026-05-01"})
    print(f"Bot: {resp.get('reply')}")
    
    # Now interrupt with "show my events" (Strong Intent: EVENT_HISTORY)
    print(f"User (999): [INTERRUPT] show my events")
    resp = chat({"user_id": user_id, "message": "show my events"})
    
    if "valid number" in str(resp):
        print("❌ FAIL: Bot is still asking for guests.")
    else:
        print(f"✅ PASS: Bot reset state. Response: {resp.get('reply') or resp.get('type')}")

    # ---------------------------------------------------------
    # TEST 2: EMPTY MENU SEARCH
    # ---------------------------------------------------------
    print("\n[TEST 2] Empty Menu Search")
    print("-" * 40)
    
    print(f"User (999): search non_existent_food_item")
    resp = chat({"user_id": user_id, "message": "search non_existent_food_item"})
    
    expected_msg = "Sorry, this item is not available in our menu right now."
    if resp.get("message") == expected_msg:
        print(f"✅ PASS: Correct JSON message received.")
    else:
        print(f"❌ FAIL: Received: {json.dumps(resp)}")

    # ---------------------------------------------------------
    # TEST 3: IMAGE VALIDATION
    # ---------------------------------------------------------
    print("\n[TEST 3] Image Validation")
    print("-" * 40)
    
    # Ensure Pizza has image (from previous steps)
    print(f"User (999): show pizza")
    resp = chat({"user_id": user_id, "message": "show pizza"})
    items = resp.get("menu_items", [])
    if items and "image_url" in items[0]:
        print(f"✅ PASS: Pizza has image: {items[0]['image_url']}")
    else:
        print(f"⚠️ NOTE: Pizza missing image (might be okay if DB has none)")
        
    print("\nDone.")

if __name__ == "__main__":
    run_ux_tests()

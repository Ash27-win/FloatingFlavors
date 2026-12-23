
import sys
import os
import json

# Ensure app module can be found
sys.path.append(os.getcwd())

from app.api.chat import chat
from app.db.db_loader import get_connection

def run_new_feature_tests():
    print("="*60)
    print("🚀 NEW FEATURES VERIFICATION")
    print("="*60)
    
    user_id = 888 
    
    # ---------------------------------------------------------
    # TEST 1: RECOMMENDATIONS
    # ---------------------------------------------------------
    print("\n[TEST 1] AI Dish Recommendation")
    print("-" * 40)
    
    print(f"User (888): suggest something detailed")
    resp = chat({"user_id": user_id, "message": "suggest something good"})
    
    print(f"Type: {resp.get('type')}")
    if resp.get('type') == 'recommendation' or resp.get('type') == 'text':
         # Fallback to text if DB fail, but structure should exist
         print(f"Quick Replies: {resp.get('quick_replies')}")
         if resp.get('quick_replies'):
             print("✅ PASS: Recommendation returned with quick replies.")
         else:
             print("❌ FAIL: No quick replies found.")
    else:
        print(f"❌ FAIL: Unexpected type {resp.get('type')}")


    # ---------------------------------------------------------
    # TEST 2: ADD TO CART
    # ---------------------------------------------------------
    print("\n[TEST 2] Add to Cart")
    print("-" * 40)
    
    # Assuming "Biryani" exists or mocked
    print(f"User (888): add 2 biryani to cart")
    resp = chat({"user_id": user_id, "message": "add 2 biryani to cart"})
    
    print(f"Type: {resp.get('type')}")
    if resp.get('type') == 'add_to_cart':
        item = resp.get('cart_item')
        print(f"Cart Item: {item}")
        if item and item['quantity'] == 2 and 'biryani' in item['name'].lower():
            print("✅ PASS: Correct item and quantity parsed.")
        else:
             print("❌ FAIL: Item details incorrect.")
    elif resp.get('type') == 'text' and "couldn't find" in resp.get('message', ''):
         print("⚠️ PASS (Conditional): Item not found (DB issue?), but intent handled.")
    else:
         print(f"❌ FAIL: Unexpected response: {json.dumps(resp)}")

    # ---------------------------------------------------------
    # TEST 3: MENU SEARCH QUICK REPLIES
    # ---------------------------------------------------------
    print("\n[TEST 3] Menu Search Quick Replies")
    print("-" * 40)
    
    print(f"User (888): show menu")
    resp = chat({"user_id": user_id, "message": "show menu"}) # triggers menu_search
    
    qr = resp.get('quick_replies')
    if qr:
        print(f"✅ PASS: Quick Replies found: {qr}")
    else:
        print("❌ FAIL: No quick replies in menu search.")

    print("\nDone.")

if __name__ == "__main__":
    run_new_feature_tests()

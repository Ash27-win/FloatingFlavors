
import sys
import os
import json

# Ensure app module can be found
sys.path.append(os.getcwd())

from app.api.chat import chat

def run_search_tests():
    print("="*60)
    print("🌶️ SEARCH & RECOMMENDATION VERIFICATION")
    print("="*60)
    
    user_id = 777 
    
    # ---------------------------------------------------------
    # TEST 1: SPICY FOOD SEARCH (Description Search)
    # ---------------------------------------------------------
    print("\n[TEST 1] Spicy Food Search")
    print("-" * 40)
    
    # "Chicken Biryani" description mock has "Very spicy"
    print(f"User (777): find spicy food")
    resp = chat({"user_id": user_id, "message": "find spicy food"}) 
    
    items = resp.get("menu_items", [])
    found_biryani = False
    for item in items:
        if "Biryani" in item["name"]:
            found_biryani = True
            break
            
    if found_biryani:
        print(f"✅ PASS: Found Biryani for 'spicy' query (from description).")
    else:
        print(f"❌ FAIL: Did not find items with 'spicy' in description. Found: {[i['name'] for i in items]}")

    # ---------------------------------------------------------
    # TEST 2: CROSS-SELL RECOMMENDATION
    # ---------------------------------------------------------
    print("\n[TEST 2] Cross-Sell Recommendation")
    print("-" * 40)
    
    # Searching for "Chicken Biryani" should suggest "Coke" (based on logic)
    print(f"User (777): show chicken biryani")
    resp = chat({"user_id": user_id, "message": "show chicken biryani"})
    
    qrs = resp.get("quick_replies", [])
    recommended = resp.get("recommended_item")
    
    print(f"Quick Replies: {qrs}")
    if any("Add + " in q for q in qrs):
        print(f"✅ PASS: Found 'Add + [Side Dish]' recommendation in chips.")
    else:
         print(f"❌ FAIL: No cross-sell chip found.")
         
    if recommended:
        print(f"✅ PASS: Recommended item payload present: {recommended['name']}")
    else:
        print(f"⚠️ NOTE: recommended_item field missing (optional but good to have)")

    print("\nDone.")

if __name__ == "__main__":
    run_search_tests()

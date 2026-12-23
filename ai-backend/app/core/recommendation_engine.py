import logging
from app.db.db_loader import search_menu, get_all_orders, get_order_items

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class RecommendationEngine:
    def __init__(self):
        pass

    def get_all_menu_items(self) -> list:
        try:
            # Querying empty string returns all items from MySQL or the mock menu
            items = search_menu("")
            return items
        except Exception as e:
            logging.error(f"Error fetching all menu items for recommendations: {e}")
            return []

    def classify_veg_nonveg(self, item: dict) -> str:
        name_desc = (item['name'] + " " + item['description']).lower()
        nonveg_keywords = [
            "chicken", "mutton", "fish", "meat", "egg", "non-veg", "beef", "shrimp",
            "prawn", "kabab", "tikka", "wings", "pepperoni", "bacon"
        ]
        if any(kw in name_desc for kw in nonveg_keywords):
            return "NON_VEG"
        return "VEG"

    def get_recommendations(self, user_id: str, category_filter: str = None) -> list:
        all_items = self.get_all_menu_items()
        if not all_items:
            return []

        # 1. Apply category filtering if requested
        filtered_items = []
        
        if category_filter == 'spicy':
            spicy_kws = ["spicy", "chilli", "pepper", "hot", "schezwan", "tikka", "kadai", "fiery"]
            for item in all_items:
                name_desc = (item['name'] + " " + item['description']).lower()
                if any(kw in name_desc for kw in spicy_kws):
                    filtered_items.append(item)
                    
        elif category_filter == 'veg':
            for item in all_items:
                if self.classify_veg_nonveg(item) == "VEG":
                    filtered_items.append(item)
                    
        elif category_filter == 'nonveg':
            for item in all_items:
                if self.classify_veg_nonveg(item) == "NON_VEG":
                    filtered_items.append(item)
                    
        elif category_filter == 'combo':
            combo_kws = ["combo", "thali", "deal", "platter", "set", "pairs well", "combo pack", "special combo"]
            for item in all_items:
                name_desc = (item['name'] + " " + item['description']).lower()
                if any(kw in name_desc for kw in combo_kws):
                    filtered_items.append(item)
            # If no explicit combos in database, return mains as combo anchors
            if not filtered_items:
                mains = [item for item in all_items if item['category'] in ['Main Course', 'Pizza']]
                filtered_items = mains[:3]
                    
        elif category_filter == 'healthy':
            healthy_kws = ["healthy", "salad", "steamed", "mint", "tea", "fresh", "lime", "diet", "green", "soda"]
            for item in all_items:
                name_desc = (item['name'] + " " + item['description']).lower()
                if any(kw in name_desc for kw in healthy_kws):
                    filtered_items.append(item)
                    
        elif category_filter == 'trending':
            trending_kws = ["special", "chef", "popular", "bestseller", "trending", "supreme"]
            for item in all_items:
                name_desc = (item['name'] + " " + item['description']).lower()
                if any(kw in name_desc for kw in trending_kws) or item['name'] in ["Chicken Biryani", "Paneer Butter Masala"]:
                    filtered_items.append(item)
                    
        elif category_filter == 'personal':
            try:
                orders = get_all_orders(user_id)
                if orders:
                    # Collect previously ordered item names
                    ordered_names = set()
                    for order in orders[:3]:
                        items = get_order_items(order['id'])
                        for it in items:
                            ordered_names.add(it['name'].lower())
                    
                    if ordered_names:
                        categories_to_recommend = set()
                        for item in all_items:
                            if item['name'].lower() in ordered_names:
                                categories_to_recommend.add(item['category'])
                        
                        # Find other items in those categories
                        for item in all_items:
                            if item['category'] in categories_to_recommend:
                                filtered_items.append(item)
            except Exception as e:
                logging.error(f"Error compiling personalized suggestions: {e}")
                
        # 2. General recommendation fallback
        if not filtered_items:
            # Return bestselling items / defaults
            filtered_items = [item for item in all_items if item['name'] in ["Chicken Biryani", "Paneer Butter Masala", "Chicken Tikka"]]
            if not filtered_items:
                filtered_items = all_items[:3]
                
        # Deduplicate results
        seen = set()
        unique_results = []
        for item in filtered_items:
            if item['name'] not in seen:
                unique_results.append(item)
                seen.add(item['name'])
                
        return unique_results[:5]

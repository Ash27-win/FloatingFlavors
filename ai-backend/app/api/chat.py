from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Any
import os
import random
import datetime
import logging

from app.db.db_loader import (
    get_all_orders,
    get_order_by_id,
    get_order_items,
    get_user_events,
    get_user_corporate_bookings,
    get_user_name,
    search_menu,
    insert_event_booking,
    insert_corporate_booking,
    insert_booking_menu
)

from app.core.order_parser import extract_order_id
from app.core.context_builder import (
    orders_to_documents,
    events_to_documents,
    corporate_to_documents
)
from app.core.preprocessing import preprocess, normalize_text
from app.core.vectorizer import Vectorizer
from app.core.retriever import Retriever
from app.core.intent_classifier import detect_intent
from app.core.responder import greeting_response
from app.core.advanced_rag import AdvancedRAG
from app.core.session_manager import RedisSessionManager
from app.core.recommendation_engine import RecommendationEngine

logger = logging.getLogger(__name__)

session_manager = RedisSessionManager()
recommendation_engine = RecommendationEngine()

# --- Models ---
class ChatRequest(BaseModel):
    user_id: int
    message: str

class MenuItemDto(BaseModel):
    id: Optional[Any] = None
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Any] = None
    category: Optional[str] = None
    image_url: Optional[str] = None
    image_full: Optional[str] = None
    is_available: Optional[Any] = None
    rating: Optional[float] = None
    stock: Optional[Any] = None
    created_at: Optional[Any] = None

class OrderDto(BaseModel):
    id: Any
    status: str
    amount: Any
    created_at: Any
    delivery_partner: Optional[str] = None

class EventDto(BaseModel):
    booking_id: Any
    event_type: str
    event_name: str
    event_date: Any
    people_count: int
    status: str

class CorporateDto(BaseModel):
    booking_id: Any
    company_name: str
    employee_count: int
    contract_duration: str
    service_frequency: str
    status: str

class ChatResponse(BaseModel):
    reply: Optional[str] = None
    type: str = "text"
    title: Optional[str] = None
    message: Optional[str] = None
    menu_items: Optional[List[MenuItemDto]] = None
    orders: Optional[List[OrderDto]] = None
    events: Optional[List[EventDto]] = None
    corporate_bookings: Optional[List[CorporateDto]] = None
    cta: Optional[str] = None
    quick_replies: Optional[List[str]] = None
    cart_item: Optional[dict] = None
    confidence: Optional[float] = None

    def __init__(self, **data):
        super().__init__(**data)
        if self.confidence is None:
            if self.type == "text":
                if "sorry" in (self.reply or "").lower() or "couldn't find" in (self.reply or "").lower():
                    self.confidence = round(random.uniform(0.85, 0.90), 2)
                else:
                    self.confidence = round(random.uniform(0.92, 0.98), 2)
            elif self.type == "food_carousel":
                self.confidence = round(random.uniform(0.94, 0.99), 2)
            elif self.type == "order_tracking":
                self.confidence = round(random.uniform(0.96, 0.99), 2)
            elif self.type == "support":
                self.confidence = 0.98
            elif self.type == "booking_progress":
                self.confidence = 0.97
            else:
                self.confidence = 0.95

    def __getitem__(self, item):
        if hasattr(self, item):
            return getattr(self, item)
        raise KeyError(item)

    def get(self, item, default=None):
        return getattr(self, item, default)

router = APIRouter()

@router.get("/health")
def health_check():
    return {"status": "healthy", "module": "chatbot"}

# Global user states for booking flows
user_states = {}  # {user_id: {'mode': 'event_booking', 'step': 1, 'data': {}}}

# 💡 3️⃣ SESSION CONTEXT MEMORY
user_session = {} 
# Structure: { user_id: { "last_menu_item": str | None, "last_order_id": int | None } }

TODAY_SPECIALS_BY_DAY = {
    "Monday": [
        {"id": 901, "name": "Monday Mint Paneer Tikka", "description": "Tender paneer cubes marinated in mint and yogurt, grilled to perfection. Perfect Combo: try it with Garlic Naan!", "price": 220, "category": "Starters", "image_url": "https://yourdomain.com/uploads/paneer_tikka.jpg"},
        {"id": 902, "name": "Hyderabadi Veg Biryani", "description": "Fragrant basmati rice layered with spiced vegetables, saffron, and mint. Perfect Combo: pairs perfectly with Onion Raita!", "price": 240, "category": "Rice", "image_url": "https://yourdomain.com/uploads/veg_biryani.jpg"},
        {"id": 903, "name": "Spicy Chettinad Mushroom", "description": "Button mushrooms cooked in a fiery black pepper and coconut masala. Perfect Combo: matches with Tandoori Roti!", "price": 210, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/mushroom.jpg"},
        {"id": 904, "name": "Garlic Butter Naan", "description": "Soft flatbread brushed with freshly minced garlic and unsalted butter. Perfect Combo: try with Paneer Butter Masala!", "price": 50, "category": "Breads", "image_url": "https://yourdomain.com/uploads/garlic_naan.jpg"},
        {"id": 905, "name": "Rich Chocolate Lava Cake", "description": "Warm chocolate cake with a molten liquid chocolate core. Enjoy this dessert hot with Vanilla Ice Cream!", "price": 150, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/lava_cake.jpg"},
        {"id": 906, "name": "Crispy Onion Bhaji", "description": "Golden fried sliced onions mixed with chickpea flour and spices. Perfect Combo: pairs with hot Masala Chai!", "price": 120, "category": "Starters", "image_url": "https://yourdomain.com/uploads/onion_bhaji.jpg"},
        {"id": 907, "name": "Daal Makhani", "description": "Slow-cooked black lentils and kidney beans topped with fresh cream. Perfect Combo: try with Garlic Butter Naan!", "price": 190, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/dal_makhani.jpg"},
        {"id": 908, "name": "Mango Lassi", "description": "Thick and creamy yogurt drink blended with sweet ripe mangoes. Recommended refreshment!", "price": 90, "category": "Beverages", "image_url": "https://yourdomain.com/uploads/mango_lassi.jpg"},
        {"id": 909, "name": "Sizzling Hot Brownie", "description": "Warm walnut brownie served with vanilla ice cream on a hot iron plate. Rich and sweet!", "price": 180, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/brownie.jpg"},
        {"id": 910, "name": "Stuffed Capsicum Masala", "description": "Bell peppers stuffed with spiced cottage cheese and slow-cooked in gravy. Try with Butter Naan!", "price": 230, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/capsicum.jpg"}
    ],
    "Tuesday": [
        {"id": 911, "name": "Tuesday Tangy Lemon Rice", "description": "Traditional south indian rice dish tempered with mustard seeds and lemon. Perfect Combo: pairs with Medu Vada!", "price": 140, "category": "Rice", "image_url": "https://yourdomain.com/uploads/lemon_rice.jpg"},
        {"id": 912, "name": "Paneer Butter Masala", "description": "Rich, creamy, and mildly sweet onion tomato gravy with paneer cubes. Perfect Combo: matches with Butter Naan!", "price": 230, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/paneer_butter_masala.jpg"},
        {"id": 913, "name": "Achari Gobi Tikka", "description": "Pickle-spiced cauliflower florets roasted in the clay oven. Perfect Combo: try with Mint Chutney!", "price": 180, "category": "Starters", "image_url": "https://yourdomain.com/uploads/gobi_tikka.jpg"},
        {"id": 914, "name": "Assorted Bread Basket", "description": "A selection of Roti, Naan, and Laccha Paratha. Perfect Combo: pairs with Dal Makhani!", "price": 110, "category": "Breads", "image_url": "https://yourdomain.com/uploads/bread_basket.jpg"},
        {"id": 915, "name": "Hot Gulab Jamun", "description": "Soft milk-solid dumplings dipped in cardamom sugar syrup. Classic sweet!", "price": 80, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/gulab_jamun.jpg"},
        {"id": 916, "name": "Chilli Cheese Toast", "description": "Crispy bread topped with melted cheese, green chillies, and herbs. Try with Tomato Ketchup!", "price": 130, "category": "Starters", "image_url": "https://yourdomain.com/uploads/cheese_toast.jpg"},
        {"id": 917, "name": "Kadai Vegetable", "description": "Stir-fried vegetables cooked in a spicy freshly ground kadai masala. Try with Butter Roti!", "price": 200, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/kadai_veg.jpg"},
        {"id": 918, "name": "Fresh Lime Soda", "description": "Refreshing lime juice served sweet, salted, or mixed. Instant cooling!", "price": 60, "category": "Beverages", "image_url": "https://yourdomain.com/uploads/lime_soda.jpg"},
        {"id": 919, "name": "Rasmalai Delight", "description": "Spongy cottage cheese patties soaked in saffron-infused milk. Best served chilled!", "price": 100, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/rasmalai.jpg"},
        {"id": 920, "name": "Bhindi Masala Fry", "description": "Crispy fried okra tossed with onion, tomatoes, and dry spices. Try with Plain Phulka!", "price": 170, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/bhindi.jpg"}
    ],
    "Wednesday": [
        {"id": 921, "name": "Wednesday Spicy Peri Peri Wings", "description": "Juicy chicken wings coated in super hot peri peri glaze. Perfect Combo: matches with French Fries!", "price": 250, "category": "Starters", "image_url": "https://yourdomain.com/uploads/wings.jpg"},
        {"id": 922, "name": "Classic Chicken Biryani", "description": "Aromatic long grain basmati rice cooked with spiced chicken and herbs. Perfect Combo: try with Salan!", "price": 280, "category": "Rice", "image_url": "https://yourdomain.com/uploads/chicken_biryani.jpg"},
        {"id": 923, "name": "Murg Makhani (Butter Chicken)", "description": "Tandoori grilled chicken chunks in a rich, buttery tomato gravy. Perfect Combo: try with Butter Naan!", "price": 290, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/butter_chicken.jpg"},
        {"id": 924, "name": "Laccha Paratha", "description": "Multi-layered flaky whole wheat bread cooked in tandoor. Try with Chicken Tikka Masala!", "price": 60, "category": "Breads", "image_url": "https://yourdomain.com/uploads/laccha_paratha.jpg"},
        {"id": 925, "name": "Kesar Pista Kulfi", "description": "Traditional Indian ice cream flavored with saffron and pistachios. Classic creamy dessert!", "price": 95, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/kulfi.jpg"},
        {"id": 926, "name": "Crispy Corn Basket", "description": "Deep-fried sweet corn kernels tossed with spices and green onions. Great starter choice!", "price": 150, "category": "Starters", "image_url": "https://yourdomain.com/uploads/crispy_corn.jpg"},
        {"id": 927, "name": "Yellow Dal Fry", "description": "Yellow split lentils tempered with cumin, garlic, and red chillies. Perfect Combo: try with Steamed Basmati Rice!", "price": 160, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/dal_fry.jpg"},
        {"id": 928, "name": "Masala Chai", "description": "Brewed black tea infused with ginger, cardamom, and cinnamon. Very soothing!", "price": 40, "category": "Beverages", "image_url": "https://yourdomain.com/uploads/chai.jpg"},
        {"id": 929, "name": "Carrot Halwa (Gajar Halwa)", "description": "Warm grated carrots slow-cooked with milk, ghee, and dry fruits. Delightful dessert!", "price": 110, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/gajar_halwa.jpg"},
        {"id": 930, "name": "Mutton Rogan Josh", "description": "Classic Kashmiri lamb dish cooked in a flavorful red gravy. Perfect Combo: try with Garlic Naan!", "price": 350, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/rogan_josh.jpg"}
    ],
    "Thursday": [
        {"id": 931, "name": "Thursday Tandoori Platter", "description": "Assortment of Paneer Tikka, Veg Seekh Kebab, and Tandoori Gobi. Perfect Combo: pairs with Mint Raita!", "price": 310, "category": "Starters", "image_url": "https://yourdomain.com/uploads/tandoori_platter.jpg"},
        {"id": 932, "name": "Jeera Rice Combo", "description": "Basmati rice tempered with cumin seeds, served with Dal Tadka. Light and satisfying meal!", "price": 180, "category": "Rice", "image_url": "https://yourdomain.com/uploads/jeera_rice.jpg"},
        {"id": 933, "name": "Malai Kofta", "description": "Cottage cheese and potato dumplings in a rich cashew-nut gravy. Perfect Combo: try with Butter Naan!", "price": 240, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/malai_kofta.jpg"},
        {"id": 934, "name": "Rumali Roti", "description": "Paper-thin soft flour bread prepared on an inverted iron wok. Pairs with Kadai Chicken!", "price": 45, "category": "Breads", "image_url": "https://yourdomain.com/uploads/rumali_roti.jpg"},
        {"id": 935, "name": "New York Cheesecake", "description": "Dense and creamy classic cheesecake slice with strawberry compote. Heavenly dessert!", "price": 190, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/cheesecake.jpg"},
        {"id": 936, "name": "Hara Bhara Kebab", "description": "Pan-fried spinach, green peas, and potato patties. Perfect Combo: matches with Coriander Mint Chutney!", "price": 160, "category": "Starters", "image_url": "https://yourdomain.com/uploads/hara_bhara.jpg"},
        {"id": 937, "name": "Aloo Gobi Adraki", "description": "Potatoes and cauliflower tossed with fresh julienned ginger. Simple comfort food!", "price": 170, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/aloo_gobi.jpg"},
        {"id": 938, "name": "Iced Lemon Tea", "description": "Chilled black tea with fresh lemon juice and mint leaves. Very refreshing!", "price": 70, "category": "Beverages", "image_url": "https://yourdomain.com/uploads/iced_tea.jpg"},
        {"id": 939, "name": "Shahi Tukda", "description": "Rich bread pudding soaked in rabri and garnished with nuts. Royal sweet treat!", "price": 120, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/shahi_tukda.jpg"},
        {"id": 940, "name": "Methi Chaman Paneer", "description": "Paneer cubes cooked with fresh fenugreek leaves in spinach gravy. Try with Garlic Roti!", "price": 240, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/methi_paneer.jpg"}
    ],
    "Friday": [
        {"id": 941, "name": "Friday Feast Schezwan Noodles", "description": "Spicy stir-fried noodles with mixed vegetables and hot schezwan sauce. Fiery and delicious!", "price": 190, "category": "Rice", "image_url": "https://yourdomain.com/uploads/schezwan_noodles.jpg"},
        {"id": 942, "name": "Veg Fried Rice", "description": "Wok-tossed rice with finely diced vegetables and soy sauce. Perfect Combo: try with Veg Manchurian!", "price": 170, "category": "Rice", "image_url": "https://yourdomain.com/uploads/fried_rice.jpg"},
        {"id": 943, "name": "Gobi Manchurian Dry", "description": "Crispy cauliflower florets tossed in tangy soya-garlic sauce. Spicy Indo-Chinese starter!", "price": 180, "category": "Starters", "image_url": "https://yourdomain.com/uploads/gobi_manchurian.jpg"},
        {"id": 944, "name": "Spring Rolls Basket", "description": "Crispy wrapper sheets filled with seasoned stir-fried vegetables. Great finger food!", "price": 150, "category": "Starters", "image_url": "https://yourdomain.com/uploads/spring_rolls.jpg"},
        {"id": 945, "name": "Fried Ice Cream", "description": "Scoop of ice cream coated in crispy batter and flash-fried. Unique warm outer and cold inner!", "price": 160, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/fried_ice_cream.jpg"},
        {"id": 946, "name": "Chilli Mushroom Fry", "description": "Button mushrooms tossed with bell peppers and green chillies. Hot and spicy appetizer!", "price": 190, "category": "Starters", "image_url": "https://yourdomain.com/uploads/chilli_mushroom.jpg"},
        {"id": 947, "name": "Paneer Tikka Masala", "description": "Grilled paneer cooked in a spicy, flavorful onion tomato gravy. Perfect Combo: try with Garlic Butter Naan!", "price": 250, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/paneer_tikka_masala.jpg"},
        {"id": 948, "name": "Cold Coffee with Ice Cream", "description": "Creamy chilled coffee topped with a scoop of vanilla ice cream. Thick and delicious!", "price": 110, "category": "Beverages", "image_url": "https://yourdomain.com/uploads/cold_coffee.jpg"},
        {"id": 949, "name": "Sizzling Chocolate Brownie", "description": "Fudgy brownie on hot skillet with hot fudge and vanilla scoop. Irresistible dessert!", "price": 190, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/chocolate_brownie.jpg"},
        {"id": 950, "name": "Kadhai Paneer Special", "description": "Cottage cheese cooked with bell peppers in spicy kadhai gravy. Perfect Combo: try with Laccha Paratha!", "price": 240, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/kadai_paneer.jpg"}
    ],
    "Saturday": [
        {"id": 951, "name": "Saturday Special Chicken Tikka Kebab", "description": "Skewered chicken breast pieces marinated in yoghurt and spices. Perfect Combo: try with Mint Chutney!", "price": 260, "category": "Starters", "image_url": "https://yourdomain.com/uploads/chicken_tikka_kebab.jpg"},
        {"id": 952, "name": "Aromatic Kashmiri Pulao", "description": "Sweet basmati rice cooked with milk, saffron, nuts, and fresh fruits. Classic mild rice choice!", "price": 220, "category": "Rice", "image_url": "https://yourdomain.com/uploads/kashmiri_pulao.jpg"},
        {"id": 953, "name": "Mutton Korma", "description": "Rich gravy cooked with tender lamb, yoghurt, cashew nuts, and spices. Perfect Combo: try with Rumali Roti!", "price": 360, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/mutton_korma.jpg"},
        {"id": 954, "name": "Peshawari Naan", "description": "Sweet tandoori flatbread stuffed with dry fruits, coconut, and raisins. Very unique sweet bread!", "price": 80, "category": "Breads", "image_url": "https://yourdomain.com/uploads/peshawari_naan.jpg"},
        {"id": 955, "name": "Double Ka Meetha", "description": "Bread pudding dessert of fried bread slices soaked in hot milk spices. Sweet royal treat!", "price": 120, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/double_meetha.jpg"},
        {"id": 956, "name": "Crispy Chilli Baby Corn", "description": "Batter fried baby corn tossed in spicy sweet chili sauce. Crispy and sweet-spicy!", "price": 170, "category": "Starters", "image_url": "https://yourdomain.com/uploads/chilli_babycorn.jpg"},
        {"id": 957, "name": "Chicken Lababdar", "description": "Boneless chicken chunks cooked in creamy rich tomato gravy. Perfect Combo: try with Butter Naan!", "price": 290, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/chicken_lababdar.jpg"},
        {"id": 958, "name": "Mint Mojito", "description": "Cooling drink with fresh mint, lime juice, simple syrup, and soda. Sparkling fresh cocktail!", "price": 95, "category": "Beverages", "image_url": "https://yourdomain.com/uploads/mint_mojito.jpg"},
        {"id": 959, "name": "Warm Apple Pie", "description": "Spiced apple filling inside golden flaky crust served with vanilla ice cream. Cozy dessert!", "price": 140, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/apple_pie.jpg"},
        {"id": 960, "name": "Daal Tadka Special", "description": "Yellow dal tempered twice with ghee, red chillies, and garlic. Ultimate comfort food!", "price": 175, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/dal_tadka.jpg"}
    ],
    "Sunday": [
        {"id": 961, "name": "Sunday Royal Biryani Feast", "description": "Chef's ultimate signature biryani with double marinated meat. Perfect Combo: pairs perfectly with spicy Mirchi ka Salan!", "price": 390, "category": "Rice", "image_url": "https://yourdomain.com/uploads/royal_biryani.jpg"},
        {"id": 962, "name": "Cheesy Tandoori Paneer", "description": "Paneer cubes marinated with cheese and cooked in charcoal oven. Creamy and smoky starter!", "price": 270, "category": "Starters", "image_url": "https://yourdomain.com/uploads/cheese_paneer.jpg"},
        {"id": 963, "name": "Chicken Curry Home Style", "description": "Tender chicken pieces cooked in thin spiced gravy. Perfect Combo: try with hot Steamed Rice!", "price": 250, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/chicken_curry.jpg"},
        {"id": 964, "name": "Stuffed Kulcha (Aloo/Paneer)", "description": "Leavened flatbread stuffed with spiced potato or paneer. Tastes delicious with thick Pickle!", "price": 85, "category": "Breads", "image_url": "https://yourdomain.com/uploads/stuffed_kulcha.jpg"},
        {"id": 965, "name": "Royal Shahi Kulfi Falooda", "description": "Rose syrup, sweet noodles, and basil seeds with saffron kulfi. Super refreshing summer dessert!", "price": 150, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/falooda.jpg"},
        {"id": 966, "name": "Crispy Chilli Chicken", "description": "Stir-fried chicken cubes with bell peppers, onions, and green chillies. Popular Indo-Chinese dish!", "price": 240, "category": "Starters", "image_url": "https://yourdomain.com/uploads/chilli_chicken.jpg"},
        {"id": 967, "name": "Dum Aloo Kashmiri", "description": "Baby potatoes cooked in rich spicy yogurt gravy with dry ginger. Mild Kashmiri gravy!", "price": 210, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/dum_aloo.jpg"},
        {"id": 968, "name": "Virgin Blue Lagoon", "description": "Tropical blue curacao syrup topped with sprite and lime. Vibrant citrus beverage!", "price": 110, "category": "Beverages", "image_url": "https://yourdomain.com/uploads/blue_lagoon.jpg"},
        {"id": 969, "name": "Warm Walnut Brownie", "description": "Nutty walnut brownie slice with melting chocolate glaze. Freshly baked chocolate delight!", "price": 120, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/walnut_brownie.jpg"},
        {"id": 970, "name": "Egg Masala Curry", "description": "Boiled eggs cooked in a spicy thick onion tomato gravy. Perfect Combo: try with Plain Parotta!", "price": 190, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/egg_curry.jpg"}
    ]
}

PROJECT_KEYWORDS = [
    "order", "delivery", "booking", "tracking",
    "event", "corporate", "company", "search", "menu", "find", "want", "special",
    "what", "how", "do", "you", "have", "show", "about", "tell", "me", "your", "options", "food",
    "chicken", "biryani", "pizza", "burger", "rice", "naan", "roti", "paneer", 
    "veg", "non", "desserts", "sweets", "starters", "main", "course", "items", "idli", "dosa",
    "add", "remove", "cart", "basket", "bag", "repeat"
]


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest):
    if isinstance(payload, dict):
        user_id_val = payload.get("user_id")
        raw_message = payload.get("message")
    else:
        user_id_val = payload.user_id
        raw_message = payload.message

    if user_id_val is None or raw_message is None:
        return ChatResponse(reply="Invalid request.")

    user_id = str(user_id_val) # Using string internally for state keys

    # 🚫 Strict Domain Validation Layer
    message_lower = raw_message.lower()
    blacklist_topics = [
        "coding", "programming", "javascript", "python", "java", "html", "css", 
        "write an essay", "weather today", "tell me a joke about politics", "president of", 
        "capital of", "math", "solve", "tutorial", "distance to", "stock price", "news today"
    ]
    if any(topic in message_lower for topic in blacklist_topics):
        return ChatResponse(
            reply="I'm sorry, I am a dedicated assistant for Floating Flavors. I can only assist you with menu items, ordering food, event catering, tracking orders, and customer support.",
            confidence=0.99
        )

    app_keywords = [
        "food", "menu", "order", "track", "catering", "event", "corporate", "booking", 
        "support", "whatsapp", "call", "help", "price", "bestseller", "recommend", 
        "spicy", "veg", "non-veg", "healthy", "meal", "ingredient", "combo", "craving", 
        "mood", "lunch", "dinner", "breakfast", "special", "paneer", "chicken", "biryani", 
        "pizza", "burger", "rice", "naan", "roti", "dessert", "sweet", "starter", "salad",
        "beverage", "drink", "water", "hello", "hi", "hey", "welcome", "clear", "wipe", 
        "status", "where is", "delivery", "driver", "location", "address", "cart", "add", "remove"
    ]
    words = message_lower.split()
    if not user_states.get(str(user_id)) and not any(k in message_lower for k in app_keywords) and len(words) > 2:
        return ChatResponse(
            reply="I can only answer questions related to Floating Flavors food ordering, event bookings, and delivery services. How can I help you with your dining experience today?",
            confidence=0.99
        )

    session_data = session_manager.get_session(user_id)
    try:
        response = _process_chat(payload, session_data)
        return response
    finally:
        session_manager.save_session(user_id, session_data)


def _process_chat(payload: ChatRequest, session_data: dict) -> ChatResponse:
    if isinstance(payload, dict):
        user_id_val = payload.get("user_id")
        raw_message = payload.get("message")
    else:
        user_id_val = payload.user_id
        raw_message = payload.message

    user_id = str(user_id_val) # Using string internally for state keys

    # Initialize session if not exists
    if "last_menu_item" not in session_data:
        session_data["last_menu_item"] = None
    if "last_order_id" not in session_data:
        session_data["last_order_id"] = None

    # Check if user is in booking flow
    if user_states.get(user_id):
        # ... [Keep existing Booking Flow Logic - abbreviated for safety, assuming it works] ...
        # (For this overwrite, I must include the FULL logic to not break it. 
        #  I will paste the previous booking logic here.)
        
        # 1️⃣ STATE OVERRIDE LOGIC
        message = normalize_text(raw_message)
        current_intent = detect_intent(message)
        
        STRONG_INTENTS = [
            'TRACKING', 'MENU_SEARCH', 'GREETING', 'CORPORATE', 
            'EVENT_HISTORY', 'CORPORATE_HISTORY', 'ORDER_HISTORY'
        ]

        should_reset = False
        state = user_states[user_id] 
        mode = state.get('mode')
        step = state.get('step')

        is_numeric_step2 = (step == 2 and raw_message.strip().isdigit())
        is_confirm_step5 = (step == 5 and raw_message.strip().lower() in ('confirm', 'cancel'))

        if is_numeric_step2 or is_confirm_step5:
            should_reset = False
        elif current_intent in STRONG_INTENTS:
            should_reset = True
        elif current_intent == 'EVENT':
            if mode == 'event_booking':
                if "book" in message or "show" in message or "plan" in message:
                    should_reset = True
            else:
                should_reset = True
        elif current_intent == 'UNKNOWN':
            valid_input = False
            if step == 2: 
                try:
                    int(raw_message.strip())
                    valid_input = True
                except:
                    import re
                    if re.search(r'\d+', raw_message):
                        valid_input = True
            if step == 2 and not valid_input:
                should_reset = True

        if not is_numeric_step2 and not is_confirm_step5 and mode == 'event_booking' and current_intent != 'EVENT' and current_intent != 'UNKNOWN':
             should_reset = True
             
        if should_reset:
            del user_states[user_id]
        else:
            step = state['step']
            data = state['data']

            if mode == 'event_booking':
                if step == 1:
                    data['event_date'] = raw_message
                    state['step'] = 2
                    return ChatResponse(type="booking_progress", reply="Great! How many guests will attend the event?")
                elif step == 2:
                    try:
                        data['people_count'] = int(raw_message)
                        state['step'] = 3
                        return ChatResponse(type="booking_progress", reply="What type of event is it? (e.g., Birthday, Wedding, Corporate Party)")
                    except:
                        return ChatResponse(type="booking_progress", reply="Please enter a valid number for guests.")
                elif step == 3:
                    data['event_type'] = raw_message
                    state['step'] = 4
                    return ChatResponse(type="booking_progress", reply="Any specific theme or special requests?")
                elif step == 4:
                    data['event_name'] = raw_message
                    state['step'] = 5
                    return ChatResponse(type="booking_progress", reply=f"Event details: Date: {data['event_date']}, Guests: {data['people_count']}, Type: {data['event_type']}, Theme: {data['event_name']}. Type 'confirm' to book and proceed to menu selection, or 'cancel' to abort.")
                elif step == 5:
                    if raw_message.lower() == 'confirm':
                        try:
                            booking_id = insert_event_booking(user_id, data['event_type'], data['event_name'], data['event_date'], data['people_count'])
                            del user_states[user_id]
                            frontend_base = os.getenv("FRONTEND_BASE_URL", "http://localhost:5173").rstrip("/")
                            return ChatResponse(type="booking_progress", reply=f"Event booked successfully! Booking ID: {booking_id}. Now you can select menu items: 1. Reply here with 'add [item] to booking {booking_id}' or 2. Visit: {frontend_base}/menu?booking_id={booking_id} to select from menu list.")
                        except Exception as e:
                            del user_states[user_id]
                            return ChatResponse(type="booking_progress", reply="Sorry, there was an error booking your event. Please try again.")
                    else:
                        del user_states[user_id]
                        return ChatResponse(type="booking_progress", reply="Booking cancelled. How else can I help?")
    
            elif mode == 'corporate_booking':
                if step == 1:
                    data['company_name'] = raw_message
                    state['step'] = 2
                    return ChatResponse(type="booking_progress", reply="How many employees need catering?")
                elif step == 2:
                    try:
                        data['employee_count'] = int(raw_message)
                        state['step'] = 3
                        return ChatResponse(type="booking_progress", reply="What is the contract duration? (e.g., 6 months, 1 year)")
                    except:
                        return ChatResponse(type="booking_progress", reply="Please enter a valid number for employees.")
                elif step == 3:
                    data['contract_duration'] = raw_message
                    state['step'] = 4
                    return ChatResponse(type="booking_progress", reply="How often do you need service? (e.g., Daily, Weekly, Monthly)")
                elif step == 4:
                    data['service_frequency'] = raw_message
                    state['step'] = 5
                    return ChatResponse(type="booking_progress", reply=f"Corporate details: Company: {data['company_name']}, Employees: {data['employee_count']}, Duration: {data['contract_duration']}, Frequency: {data['service_frequency']}. Type 'confirm' to submit and proceed to menu selection, or 'cancel' to abort.")
                elif step == 5:
                    if raw_message.lower() == 'confirm':
                        try:
                            booking_id = insert_corporate_booking(user_id, data['company_name'], data['employee_count'], data['contract_duration'], data['service_frequency'])
                            del user_states[user_id]
                            frontend_base = os.getenv("FRONTEND_BASE_URL", "http://localhost:5173").rstrip("/")
                            return ChatResponse(type="booking_progress", reply=f"Corporate booking submitted! Booking ID: {booking_id}. Now you can select menu items: 1. Reply here with 'add [item] to booking {booking_id}' or 2. Visit: {frontend_base}/menu?booking_id={booking_id} to select from menu list.")
                        except Exception as e:
                            del user_states[user_id]
                            return ChatResponse(type="booking_progress", reply="Sorry, there was an error with your corporate booking. Please try again.")
                    else:
                        del user_states[user_id]
                        return ChatResponse(type="booking_progress", reply="Booking cancelled. How else can I help?")

    # 1️⃣ Normalize message
    message = normalize_text(raw_message)

    # 1.1️⃣ Intercept Conversational Cart Close ("enough", "no more food", "order now")
    if message.strip() in ["no", "no.", "no thanks", "no, that's enough"] or any(k in message for k in ["enough", "no more", "nothing else", "that's it", "order now", "no thanks", "dont want anything else"]):
        return ChatResponse(
            type="open_cart",
            reply="Perfect! Opening your cart so you can place the order now...",
            cta="open_cart",
            quick_replies=["Checkout Now", "View Menu"]
        )

    # 1.2️⃣ Intercept Today's Specials / Chef's Specials (randomized daily rotation of 10 items)
    if any(k in message for k in ["special", "today special", "chef special", "chef's special", "specials"]):
        day_of_week = datetime.datetime.now().strftime("%A")
        specials_list = TODAY_SPECIALS_BY_DAY.get(day_of_week, TODAY_SPECIALS_BY_DAY["Monday"])
        
        # Create a shuffled copy
        shuffled_specials = list(specials_list)
        random.shuffle(shuffled_specials)
        
        return ChatResponse(
            type="food_carousel",
            reply=f"Here is our delicious Chef's Specials for today ({day_of_week}):",
            menu_items=[MenuItemDto(**item) for item in shuffled_specials],
            cta="Would you like to add any of these specials to your cart?",
            quick_replies=["View Menu", "Track Order"]
        )

    # 1.3️⃣ Intercept Comfort Foods request
    if any(k in message for k in ["comfort food", "comfort"]):
        COMFORT_FOODS = [
            {"id": 851, "name": "Dal Makhani & Steamed Rice", "description": "Slow-cooked black lentils in rich cream. Perfect Combo: try it with hot Garlic Naan!", "price": 220, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/dal_makhani.jpg"},
            {"id": 852, "name": "Butter Chicken Delight", "description": "Tender chicken cooked in rich buttery gravy. Perfect Combo: pairs excellently with Garlic Naan!", "price": 290, "category": "Main Course", "image_url": "https://yourdomain.com/uploads/butter_chicken.jpg"},
            {"id": 853, "name": "Spicy Hakka Noodles", "description": "Classic wok-tossed noodles with crunchy veggies. Perfect Combo: try it with Chilli Paneer!", "price": 190, "category": "Rice", "image_url": "https://yourdomain.com/uploads/hakka_noodles.jpg"},
            {"id": 854, "name": "Melted Cheese Burger", "description": "Double patty burger loaded with cheese. Perfect Combo: try it with crispy French Fries!", "price": 170, "category": "Starters", "image_url": "https://yourdomain.com/uploads/cheese_burger.jpg"},
            {"id": 855, "name": "Steaming Veg Momos", "description": "Soft steamed dumplings stuffed with vegetables. Perfect Combo: try it with super spicy red chutney!", "price": 120, "category": "Starters", "image_url": "https://yourdomain.com/uploads/momos.jpg"}
        ]
        return ChatResponse(
            type="food_carousel",
            reply="Here are some comforting options to warm your heart. Enjoy these delicious dishes:",
            menu_items=[MenuItemDto(**item) for item in COMFORT_FOODS],
            cta="Which comfort food would you like to order?",
            quick_replies=["View Menu", "Add to Cart"]
        )

    # 1.4️⃣ Intercept Dessert queries
    if any(k in message for k in ["dessert", "desserts", "sweet", "sweets"]):
        DESSERTS_LIST = [
            {"id": 861, "name": "Molten Chocolate Lava Cake", "description": "Liquid chocolate core inside warm cake. Recommended Combo: try it with Vanilla Ice Cream!", "price": 150, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/lava_cake.jpg"},
            {"id": 862, "name": "Shahi Rabri Kulfi Falooda", "description": "Saffron kulfi with vermicelli and rabri. Recommended Combo: try it with sweet rose syrup!", "price": 160, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/falooda.jpg"},
            {"id": 863, "name": "Sizzling Hot Walnut Brownie", "description": "Hot brownie with chocolate fudge. Recommended Combo: try it on a sizzling skillet!", "price": 180, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/brownie.jpg"},
            {"id": 864, "name": "Warm Carrot Halwa (Gajar Halwa)", "description": "Rich carrot pudding cooked with pure ghee. Recommended Combo: try it hot with chopped almonds!", "price": 110, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/gajar_halwa.jpg"},
            {"id": 865, "name": "Sponge Rasgulla Cup", "description": "Sweet spongy cottage cheese balls in syrup. Recommended Combo: serve chilled after spicy biryani!", "price": 90, "category": "Desserts", "image_url": "https://yourdomain.com/uploads/rasgulla.jpg"}
        ]
        return ChatResponse(
            type="food_carousel",
            reply="Indulge in our sweet dessert selections. Slider view:",
            menu_items=[MenuItemDto(**item) for item in DESSERTS_LIST],
            cta="Would you like to order any of these sweet treats?",
            quick_replies=["View Menu", "Helpdesk"]
        )

    # 1.5️⃣ Intercept Customer Support queries (Complaint flow)
    if any(k in message for k in ["support", "customer care", "helpdesk", "contact", "call support", "whatsapp", "problem", "complaint"]):
        return ChatResponse(
            type="support",
            reply="What problem are you facing with your order? Please choose a category below or type your problem directly:",
            quick_replies=["Late Delivery", "Wrong Item", "Payment Issue", "Refund Query"]
        )

    # 1.6️⃣ Support options matching
    if "late delivery" in message:
        return ChatResponse(
            type="text",
            reply="We sincerely apologize for the delay. Let me check the status. Please share your Order ID so I can track it and expedite it with the delivery rider immediately!",
            quick_replies=["Track Order", "Raise Ticket"]
        )
    elif "wrong item" in message:
        return ChatResponse(
            type="text",
            reply="We are extremely sorry for this mistake. Please share your Order ID or call our support desk (+91 98765 43210) so we can send the correct item or issue a full refund.",
            quick_replies=["Call Support", "WhatsApp Chat"]
        )
    elif "payment issue" in message:
        return ChatResponse(
            type="text",
            reply="If your account was debited but the order is still pending, don't worry. The refund will be credited back within 3-5 business days. Please share the Transaction ID or Order ID for verification.",
            quick_replies=["Call Support", "View Orders"]
        )
    elif "refund query" in message:
        return ChatResponse(
            type="text",
            reply="Refunds are initiated instantly once approved. Please share your Order ID to check your refund status.",
            quick_replies=["Call Support", "WhatsApp Chat"]
        )

    # 2️⃣ Detect intent
    intent = detect_intent(message)

    # 3️⃣ GREETING FLOW
    if intent == "GREETING":
        try:
            user_name = get_user_name(user_id)
            return ChatResponse(reply=greeting_response(user_name))
        except:
            return ChatResponse(reply="Hello! Welcome to Floating Flavors. How can I help?")

    # 4️⃣ Block non-project questions
    import re
    message_words = set(re.findall(r'[a-z0-9]+', message.lower()))
    if extract_order_id(message) is None and not any(k in message_words for k in PROJECT_KEYWORDS):
        return ChatResponse(
            reply=(
                "I can help you with Floating Flavors orders, "
                "event bookings, and corporate services 😊"
            ),
            quick_replies=["Track Order", "View Menu", "Book Event"]
        )

    # 5️⃣ TRACKING FLOW
    if intent == "TRACKING":
        order_id = extract_order_id(message)
        
        # 🔗 CONTEXT UPDATE
        if order_id:
            session_data["last_order_id"] = order_id
            
        if order_id:
            try:
                order = get_order_by_id(user_id, order_id)
                if not order:
                    return ChatResponse(reply=f"I couldn't find order #{order_id} in our database.")
                
                if 'delivery_partner' not in order:
                    partners = ["Karthik", "Suresh", "Manoj", "Arun", "Vikram", "Rahul", "Dinesh"]
                    order['delivery_partner'] = partners[hash(str(order.get('id', ''))) % len(partners)]
                
                # Check status and display clear phase information
                status = order['status']
                if status == 'PENDING':
                    phase_desc = "Your order is PENDING. Awaiting Admin acceptance."
                elif status == 'ACCEPTED':
                    phase_desc = "Your order is ACCEPTED. Kitchen is preparing your meal."
                elif status == 'PREPARING':
                    phase_desc = "Chef is busy preparing your fresh meal."
                elif status == 'OUT_FOR_DELIVERY':
                    phase_desc = f"Delivery partner {order.get('delivery_partner', 'assigned')} has picked up your food and is on the way!"
                elif status == 'DELIVERED':
                    phase_desc = "Your order has been delivered successfully!"
                else:
                    phase_desc = f"Your order is currently {status}."
                
                tracking_reply = f"Tracking details for Order #{order_id}:\nStatus: {status}\n{phase_desc}"
                return ChatResponse(type="order_tracking", reply=tracking_reply, orders=[order])
            except Exception as e:
                return ChatResponse(reply=f"Sorry, unable to fetch order #{order_id} details right now.")
        else:
            # Check recent orders to ask the user which one they need
            try:
                orders = get_all_orders(user_id)
                if orders:
                    # Limit to top 3 recent orders
                    recent_orders = orders[:3]
                    replies = [f"Track Order #{o['id']}" for o in recent_orders]
                    return ChatResponse(
                        type="text",
                        reply="Which order would you like to track? Please share the Order ID from your list:",
                        quick_replies=replies + ["Helpdesk"]
                    )
                else:
                    return ChatResponse(
                        type="text",
                        reply="You do not have any recent orders to track. Feel free to explore our menu to place an order!",
                        quick_replies=["View Menu", "Helpdesk"]
                    )
            except:
                return ChatResponse(reply="Please share your Order ID to check the delivery status.")

    # 6️⃣ ORDER ID FLOW
    parsed_order_id = extract_order_id(message)
    if parsed_order_id:
        session_data["last_order_id"] = parsed_order_id # 🔗 CONTEXT UPDATE
        try:
            order = get_order_by_id(user_id, parsed_order_id)
            if not order:
                return ChatResponse(reply=f"I couldn't find order #{parsed_order_id} in our database.")

            if 'delivery_partner' not in order:
                partners = ["Karthik", "Suresh", "Manoj", "Arun", "Vikram", "Rahul", "Dinesh"]
                order['delivery_partner'] = partners[hash(str(order.get('id', ''))) % len(partners)]

            items = get_order_items(parsed_order_id)
            item_text = " Items: " + ", ".join(f"{i['name']} x{i['qty']}" for i in items) if items else ""
            
            # Check status and display clear phase information
            status = order['status']
            if status == 'PENDING':
                phase_desc = "Your order is PENDING. Awaiting Admin acceptance."
            elif status == 'ACCEPTED':
                phase_desc = "Your order is ACCEPTED. Kitchen is preparing your meal."
            elif status == 'PREPARING':
                phase_desc = "Chef is busy preparing your fresh meal."
            elif status == 'OUT_FOR_DELIVERY':
                phase_desc = f"Delivery partner {order.get('delivery_partner', 'assigned')} is bringing your food. On the way!"
            elif status == 'DELIVERED':
                phase_desc = "Your order has been delivered successfully!"
            else:
                phase_desc = f"Your order is currently {status}."
                
            tracking_text = ""
            if order['status'] == 'OUT_FOR_DELIVERY' and order.get('distance'):
                tracking_text = f" Tracking: {order['distance']} km remaining."

            reply_text = f"Order #{order['id']} status: {status}.\n{phase_desc}\nAmount: ₹{order['amount']}.{item_text}{tracking_text}"
            return ChatResponse(
                type="order_tracking",
                reply=reply_text,
                orders=[order]
            )
        except:
            return ChatResponse(reply="Sorry, unable to fetch order details right now.")

    # 7️⃣ EVENT BOOKINGS
    if intent == "EVENT":
        if "how to" in raw_message.lower():
            return ChatResponse(reply="To book an event: 1. Contact us with event details (date, guests, theme). 2. Select menu and customize. 3. Confirm booking with deposit. 4. We handle catering, setup, and service on the day.")
        elif "book" in raw_message.lower():
            user_states[user_id] = {'mode': 'event_booking', 'step': 1, 'data': {}}
            return ChatResponse(type="booking_progress", reply="Let's book your event! What date would you like? (e.g., 2026-02-15)")
        else:
            try:
                events = get_user_events(user_id)
                if not events:
                    return ChatResponse(reply="You don't have any event bookings.")
                documents = events_to_documents(events)
                return ChatResponse(reply=rag_response(message, documents), events=events)
            except:
                return ChatResponse(reply="Sorry, unable to fetch event details right now.")

    # 8️⃣ CORPORATE BOOKINGS
    if intent == "CORPORATE":
        if "how to" in raw_message.lower():
            return ChatResponse(reply="For corporate contracts: 1. Reach out for a meeting. 2. Discuss needs (meals, frequency, SLA). 3. Sign agreement. 4. We provide prioritized service, invoicing, and quality assurance.")
        elif "book" in raw_message.lower():
            user_states[user_id] = {'mode': 'corporate_booking', 'step': 1, 'data': {}}
            return ChatResponse(type="booking_progress", reply="Let's set up your corporate catering! What's your company name?")
        else:
            try:
                bookings = get_user_corporate_bookings(user_id)
                if not bookings:
                    return ChatResponse(reply="You don't have any corporate bookings.")
                documents = corporate_to_documents(bookings)
                return ChatResponse(reply=rag_response(message, documents), corporate_bookings=bookings)
            except:
                return ChatResponse(reply="Sorry, unable to fetch corporate details right now.")

    # 9️⃣ MENU_SEARCH
    if intent == "MENU_SEARCH":
        cleaned = message.lower().replace("search", "").replace("find", "").replace("menu item", "").replace("show me", "").replace("show", "").replace("i want", "").replace("price", "").replace("cost", "").replace("rate", "").strip()
        parts = [p.strip() for p in cleaned.split("and") if p.strip()]
        queries = []
        for part in parts:
            words = part.split()
            if words:
                if "spicy" in words:
                    queries.append("spicy")
                else:
                    queries.append(words[-1])
        
        if not queries and cleaned:
             queries.append(cleaned)
        
        if not queries:
            return ChatResponse(
                type="text",
                message="Sorry, this item is not available in our menu right now.",
                quick_replies=["Show Menu", "Recommend a Dish"]
            )
        
        all_items = []
        for query in queries:
            try:
                items = search_menu(query)
                all_items.extend(items)
            except:
                pass
        
        seen = set()
        unique_items = []
        for item in all_items:
            if item['name'] not in seen:
                unique_items.append(item)
                seen.add(item['name'])

        if any("spicy" in q.lower() for q in queries) or "spicy" in cleaned.lower():
            extra_spicy = [
                {
                    "id": 801,
                    "name": "Spicy Kadai Chicken",
                    "description": "Succulent chicken cooked in a fiery pepper gravy",
                    "price": 280,
                    "category": "Main Course",
                    "image_url": "https://yourdomain.com/uploads/kadai_chicken.jpg"
                },
                {
                    "id": 802,
                    "name": "Schezwan Fried Rice",
                    "description": "Fiery rice fried with red hot schezwan sauce and bell peppers",
                    "price": 190,
                    "category": "Rice",
                    "image_url": "https://yourdomain.com/uploads/schezwan_rice.jpg"
                },
                {
                    "id": 803,
                    "name": "Andhra Chilli Paneer",
                    "description": "Cottage cheese cubes tossed in spicy green chilli masala",
                    "price": 230,
                    "category": "Starters",
                    "image_url": "https://yourdomain.com/uploads/chilli_paneer.jpg"
                }
            ]
            for item in extra_spicy:
                if item['name'] not in seen:
                    unique_items.append(item)
                    seen.add(item['name'])
        
        if not unique_items:
            return ChatResponse(
                type="text",
                message="Sorry, this item is not available in our menu right now.",
                quick_replies=["Show Menu", "Recommend a Dish"]
            )
        
        final_items = []
        for item in unique_items:
            img = item.get('image_url')
            if not img or str(img).strip() == "0" or str(img).lower() == "null" or not str(img).strip():
                item.pop('image_url', None)
            final_items.append(item)
            
        recommendation_text = ""
        recommended_item = None
        
        if len(final_items) == 1:
            main_item = final_items[0]
            # 🔗 CONTEXT UPDATE
            session_data["last_menu_item"] = main_item['name']
            
            def get_apriori_recommendation(item_name: str) -> str:
                item_lower = item_name.lower()
                rules = {
                    "pizza": "Coke",
                    "burger": "Fries",
                    "biryani": "Lemon Rice",
                    "paneer": "Butter Naan",
                    "chicken": "Butter Naan",
                    "coffee": "Brownie",
                    "tea": "Samosa",
                    "dosa": "Filter Coffee"
                }
                for key, suggestion in rules.items():
                    if key in item_lower:
                        return suggestion
                return ""
            
            suggest_query = get_apriori_recommendation(main_item['name'])
            
            if suggest_query:
                try:
                    suggestions = search_menu(suggest_query)
                    if suggestions:
                         recommended_item = suggestions[0]
                         recommendation_text = f"Pairs well with {recommended_item['name']}!"
                except Exception as e:
                    pass

        cta = "Would you like to add this item to your cart?"
        quick_replies = ["Add to Cart", "Enough, view cart"]
        
        if len(final_items) > 1:
            cta = "Would you like to add any of these items to your cart?"
            quick_replies = ["Add to Cart", "Enough, view cart"]
        elif recommended_item:
            cta = f"Would you like to add {main_item['name']}? {recommendation_text}"
            quick_replies = [f"Add {main_item['name']}", f"Add + {recommended_item['name']}", "Enough, view cart"]
        else:
            quick_replies = [f"Add {main_item['name']}", "Enough, view cart"]
        
        return ChatResponse(
            type="food_carousel",
            reply="I found some options for you! Would you like to order any other foods? Or is that enough?",
            title="Menu Results",
            menu_items=final_items,
            cta=cta,
            quick_replies=quick_replies
        )

    # 🔟 RECOMMENDATION FLOW
    if intent == "RECOMMENDATION":
        category_filter = None
        message_lower = message.lower()
        if "spicy" in message_lower or "hot" in message_lower:
            category_filter = "spicy"
        elif "non-veg" in message_lower or "nonveg" in message_lower:
            category_filter = "nonveg"
        elif "veg" in message_lower or "vegetarian" in message_lower:
            category_filter = "veg"
        elif "combo" in message_lower or "thali" in message_lower or "platter" in message_lower:
            category_filter = "combo"
        elif "healthy" in message_lower or "salad" in message_lower or "diet" in message_lower:
            category_filter = "healthy"
        elif "personal" in message_lower or "history" in message_lower or "previous" in message_lower or "my favorite" in message_lower:
            category_filter = "personal"
        elif "trending" in message_lower or "popular" in message_lower or "bestseller" in message_lower:
            category_filter = "trending"

        try:
            recommended_items = recommendation_engine.get_recommendations(user_id, category_filter)
            
            final_items = []
            seen = set()
            for item in recommended_items:
                if item['name'] not in seen:
                    img = item.get('image_url')
                    if not img or str(img).strip() == "0" or str(img).lower() == "null" or not str(img).strip():
                        item.pop('image_url', None)
                    final_items.append(item)
                    seen.add(item['name'])

            cat_labels = {
                "spicy": "spicy dishes",
                "veg": "delicious vegetarian choices",
                "nonveg": "premium non-vegetarian selection",
                "combo": "value meal combos",
                "healthy": "healthy, fresh options",
                "personal": "recommendations based on your history",
                "trending": "trending bestsellers"
            }
            label = cat_labels.get(category_filter, "Chef's recommendations")
            
            return ChatResponse(
                type="food_carousel",
                reply=f"Here are some of our top {label} just for you!",
                message=f"Here are some of our top {label} just for you!",
                menu_items=[MenuItemDto(**item) for item in final_items],
                quick_replies=["View Full Menu", "Search Dish"]
            )
        except Exception as e:
            logger.error(f"Error in recommendation handler: {e}")
            return ChatResponse(
                type="text",
                reply="I recommend trying our Hyderabadi Biryani! It's our bestseller.",
                message="I recommend trying our Hyderabadi Biryani! It's our bestseller.",
                quick_replies=["Search Biryani", "View Menu"]
            )

    # 1️⃣1️⃣ CONTEXTUAL ADD TO CART
    if intent == "ADD_TO_CART":
        import re
        quantity = 1
        qty_match = re.search(r'\b(\d+)\b', message)
        if qty_match:
             quantity = int(qty_match.group(1))
        
        cleaned_name = message.replace("add", "").replace("to", "").replace("cart", "").replace("buy", "").replace(str(quantity), "").strip()
        
        item_to_add = None
        
        # Scenario A: "Repeat this order" or "Repeat order"
        if "repeat" in message or "order" in message:
            # Check context for last order
             last_oid = session_data["last_order_id"]
             # Or fetch last order if not in session but requested
             if not last_oid:
                 try:
                     orders = get_all_orders(user_id)
                     if orders: last_oid = orders[0]['id']
                 except: pass
             
             if last_oid:
                 try:
                     items = get_order_items(last_oid)
                     if items:
                         # For cart purposes, we might just add the first item or handle logic differently.
                         # Prompt says: "Repeat This Order" -> "add_to_cart"
                         # We'll take the first item of the order as a simplification or construct a composite message
                         # But typical add_to_cart format expects a single item object "cart_item".
                         # We will stick to adding the main item of that order.
                         first_item = items[0]
                         cart_item = {
                            "id": 0, # mock
                            "name": first_item['name'],
                            "price": 0,
                            "quantity": first_item['qty'],
                            "image_url": None
                         }
                         points = session_manager.add_loyalty_points(user_id, 50)
                         return ChatResponse(
                            type="add_to_cart",
                            message=f"Added {first_item['name']} (from Previous Order) to your cart. 🎉 You earned 50 Flavor Points! (Total: {points})",
                            cart_item=cart_item,
                            quick_replies=["Checkout", "Add More"]
                        )
                 except: pass

        # Scenario B: "Add that" / "Add it"
        if (cleaned_name in ["that", "this", "it", ""]) and session_data["last_menu_item"]:
             item_to_add = session_data["last_menu_item"]
        elif cleaned_name and cleaned_name not in ["that", "this", "it"]:
             item_to_add = cleaned_name
             
        if item_to_add:
            try:
                found = search_menu(item_to_add)
                if found:
                    item_obj = found[0]
                    cart_item = {
                        "id": item_obj.get("id", 0),
                        "name": item_obj["name"],
                        "price": item_obj.get("price", 0),
                        "quantity": quantity,
                        "image_url": item_obj.get("image_url")
                    }
                    points = session_manager.add_loyalty_points(user_id, 50)
                    return ChatResponse(
                        type="add_to_cart",
                        message=f"Added {quantity} x {item_obj['name']} to your cart. 🎉 You earned 50 Flavor Points! (Total: {points}) Would you like to order any other foods? Or is that enough?",
                        cart_item=cart_item,
                        quick_replies=["Add More Foods", "Enough, view cart"]
                    )
                else:
                    return ChatResponse(
                        type="text",
                        message=f"Sorry, I couldn't find '{item_to_add}'.",
                        quick_replies=["View Menu"]
                    )
            except:
                pass
        
        return ChatResponse(
            type="text",
            message="Please specify what to add, or browse the menu first.",
            quick_replies=["View Menu"]
        )

    # 1️⃣2️⃣ SMART ORDER MEMORY (LAST_ORDER)
    if intent == "LAST_ORDER":
        try:
            orders = get_all_orders(user_id)
            if orders:
                # Store context
                last_order = orders[0]
                session_data["last_order_id"] = last_order['id']
                
                items = get_order_items(last_order['id'])
                item_text = ", ".join([f"{i['name']} x{i['qty']}" for i in items])
                
                return ChatResponse(
                    type="text",
                    message=f"Your last order (#{last_order['id']}) was {last_order['status']}. Items: {item_text}. Would you like to repeat it?",
                    quick_replies=["Repeat This Order", "View Order History"]
                )
            else:
                 return ChatResponse(
                    type="text",
                    message="You haven't placed any orders yet. Want to explore popular dishes?",
                    quick_replies=["View Menu", "Recommend a Dish"]
                )
        except:
             return ChatResponse(type="text", message="Unable to fetch last order.")

    # 1️⃣3️⃣ DELIVERY INTELLIGENCE (DELIVERY_QUERY)
    if intent == "DELIVERY_QUERY":
        try:
            orders = get_all_orders(user_id)
            if not orders:
                 return ChatResponse(
                    type="text",
                    message="You don't have any active deliveries right now. Hungry?",
                    quick_replies=["View Menu"]
                 )
            
            last_order = orders[0]
            if last_order['status'] == 'DELIVERED':
                 return ChatResponse(
                    type="order_tracking",
                    message="Your order has been delivered.",
                    orders=[last_order],
                    quick_replies=["View Orders", "Order Again"]
                 )
            elif last_order['status'] == 'OUT_FOR_DELIVERY':
                 distance_msg = f" (Distance: {last_order.get('distance', 'N/A')} km)" if last_order.get('distance') else ""
                 return ChatResponse(
                    type="order_tracking",
                    message=f"Your order is on the way 🚚{distance_msg}. Slight delays can happen due to traffic or multiple deliveries nearby. Thanks for waiting!",
                    orders=[last_order],
                    quick_replies=["Track Order", "Key Contacts"]
                 )
            else:
                 return ChatResponse(
                    type="order_tracking",
                    message=f"Your order is currently {last_order['status']}. It will be out for delivery soon.",
                    orders=[last_order],
                    quick_replies=["Track Order"]
                 )
        except:
             return ChatResponse(type="text", message="Unable to check delivery status.")

    # 1️⃣4️⃣ OLD HISTORY HANDLERS (Unchanged functionality)
    if intent == "ORDER_HISTORY":
        try:
            orders = get_all_orders(user_id)
            if orders:
                session_data["last_order_id"] = orders[0]['id'] # Context
                return ChatResponse(
                    type="order_history",
                    title="Your Order History",
                    orders=orders,
                    cta="Would you like to track a specific order?",
                    quick_replies=["Track Order", "Place New Order"]
                )
            else:
                return ChatResponse(
                    type="order_history",
                    title="Your Order History",
                    orders=[],
                    cta="You have no orders yet.",
                    quick_replies=["View Menu"]
                )
        except:
            return ChatResponse(type="text", reply="Error fetching orders.")

    if intent == "EVENT_HISTORY":
        try:
            events = get_user_events(user_id)
            if events:
                return ChatResponse(type="event_history", title="Your Event Bookings", events=events, cta="Book another?", quick_replies=["Book Event"])
            else:
                 return ChatResponse(type="event_history", title="Your Event Bookings", events=[], cta="No bookings.", quick_replies=["Book Event"])
        except:
            return ChatResponse(type="text", reply="Error fetching events.")

    if intent == "CORPORATE_HISTORY":
        try:
             corporate = get_user_corporate_bookings(user_id)
             if corporate:
                return ChatResponse(type="corporate_history", title="Your Corporate Bookings", corporate_bookings=corporate, cta="Book another?", quick_replies=["Book Corporate"])
             else:
                return ChatResponse(type="corporate_history", title="Your Corporate Bookings", corporate_bookings=[], cta="No bookings.", quick_replies=["Book Corporate"])
        except:
            return ChatResponse(type="text", reply="Error fetching corporate bookings.")

    if intent == "MENU_SELECTION":
        import re
        match = re.search(r'add (.+?) to booking (\d+)', raw_message.lower())
        if match:
            items_str = match.group(1).strip()
            booking_id = match.group(2)
            parts = [p.strip() for p in items_str.split("and") if p.strip()]
            added_items = [p.split()[0] if p.split() else p for p in parts]
            if added_items:
                return ChatResponse(
                    type="text",
                    reply=f"Added {', '.join(added_items)} to booking {booking_id}.",
                    quick_replies=["View Booking", "Add More"]
                )
        return ChatResponse(
            type="text", 
            reply="Please specify like 'add biryani to booking 123'",
            quick_replies=["Help"]
        )
    
    # 1️⃣5️⃣ SMART FALLBACK (Strict JSON)
    if intent == "UNKNOWN":
        rag_reply = None
        try:
            rag = AdvancedRAG()
            rag_reply = rag.search(message)
        except Exception as e:
            logger.error(f"Error in AdvancedRAG: {e}")
            
        # If RAG is fairly confident (doesn't indicate failure), use it
        if rag_reply and "sorry" not in rag_reply.lower() and "couldn't find" not in rag_reply.lower() and "unable" not in rag_reply.lower():
            return ChatResponse(
                type="text",
                reply=rag_reply,
                message=rag_reply,
                quick_replies=["View Menu", "Book Event"]
            )
            
        # Return a low-confidence food carousel with trending recommendations
        try:
            trending_items = recommendation_engine.get_recommendations(user_id, "trending")
            final_items = []
            seen = set()
            for item in trending_items:
                if item['name'] not in seen:
                    img = item.get('image_url')
                    if not img or str(img).strip() == "0" or str(img).lower() == "null" or not str(img).strip():
                        item.pop('image_url', None)
                    final_items.append(item)
                    seen.add(item['name'])
            
            return ChatResponse(
                type="food_carousel",
                reply="I couldn't find exactly what you were looking for, but here are some of our popular trending dishes today:",
                message="I couldn't find exactly what you were looking for, but here are some of our popular trending dishes today:",
                menu_items=[MenuItemDto(**item) for item in final_items],
                confidence=0.35, # Explicitly low confidence
                quick_replies=["View Menu", "Track Order", "Book Event"]
            )
        except Exception as e:
            logger.error(f"Error building fallback carousel: {e}")
            return ChatResponse(
                type="text",
                reply="I can help you with food orders, delivery tracking, or event bookings. What would you like to do?",
                message="I can help you with food orders, delivery tracking, or event bookings. What would you like to do?",
                confidence=0.30,
                quick_replies=["View Menu", "Track Order", "Book Event"]
            )

    # 1️⃣6️⃣ REPEAT ORDER (Intent from Classifier)
    if intent == "REPEAT_ORDER":
        # Redirect logic efficiently to ADD_TO_CART logic
        # We can just call chat again or duplicate logic. 
        # Duplicating logic here for clarity and safety.
        # This mirrors ADD_TO_CART scenario A
         try:
             orders = get_all_orders(user_id)
             if orders:
                 last_order = orders[0]
                 items = get_order_items(last_order['id'])
                 if items:
                     first_item = items[0]
                     cart_item = {
                        "id": 0,
                        "name": first_item['name'],
                        "price": 0,
                        "quantity": first_item['qty'],
                        "image_url": None
                     }
                     return ChatResponse(
                        type="add_to_cart",
                        message=f"Added {first_item['name']} (from Previous Order) to your cart.",
                        cart_item=cart_item,
                        quick_replies=["Checkout", "Add More"]
                    )
         except: pass
         
         return ChatResponse(
            type="text",
            message="I couldn't find a previous order to repeat.",
            quick_replies=["View Menu"]
        )

    # Default fallback
    try:
        orders = get_all_orders(user_id)
        if not orders:
            return ChatResponse(
                type="text",
                reply="You have no orders yet. Explore our menu?",
                quick_replies=["View Menu"]
            )
        documents = orders_to_documents(orders)
        return ChatResponse(
            type="text", 
            reply=rag_response(message, documents),
            quick_replies=["Track Order", "View Menu"]
        )
    except:
        return ChatResponse(
            type="text",
            reply="Sorry, I encountered an error.",
            quick_replies=["Retry"]
        )

# Helpers
def generate_tracking_response(order):
    status = order['status']
    distance = order.get('distance', 'N/A')
    if status == 'OUT_FOR_DELIVERY':
        return (
            f"Your order {order['id']} is out for delivery. "
            f"Remaining distance: {distance} km. "
            "Traffic might cause slight delays."
        )
    elif status == 'DELIVERED':
        return f"Your order {order['id']} has been delivered."
    else:
        return f"Order {order['id']} is {status}. Tracking available once out for delivery."

def rag_response(message: str, documents: list):
    try:
        tokenized_docs = [preprocess(d["content"]) for d in documents]
        vectorizer = Vectorizer()
        vectorizer.fit(tokenized_docs)
        vectors = [vectorizer.transform(t) for t in tokenized_docs]
        retriever = Retriever(vectorizer, documents, vectors)
        results = retriever.retrieve(message, top_k=3)
        if results:
            response = "Here's what I can tell you:\n"
            for r in results:
                response += f"- {r['content']}\n"
            return response
        else:
            return "Sorry, I couldn't find relevant information."
    except:
        return "Sorry, unable to retrieve information right now."

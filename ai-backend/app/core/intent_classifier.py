import logging
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Define the training dataset
TRAINING_DATA = [
    # TRACKING
    ("track my order", "TRACKING"),
    ("where is my order", "TRACKING"),
    ("delivery status", "TRACKING"),
    ("live tracking", "TRACKING"),
    ("order location", "TRACKING"),
    ("is my delivery on the way", "TRACKING"),
    ("where is my food", "TRACKING"),
    ("track delivery", "TRACKING"),
    ("check delivery status", "TRACKING"),
    ("check my order", "TRACKING"),
    ("status of my order", "TRACKING"),
    ("where is order id 13", "TRACKING"),
    ("track order 105", "TRACKING"),
    ("what is the status of my delivery", "TRACKING"),
    ("delivery partner location", "TRACKING"),
    ("where has the rider reached", "TRACKING"),
    ("order tracking page", "TRACKING"),
    ("tell me delivery updates", "TRACKING"),
    ("order track pannu", "TRACKING"),
    ("order kaha hai", "TRACKING"),
    
    # MENU_SEARCH
    ("search menu", "MENU_SEARCH"),
    ("find pizza", "MENU_SEARCH"),
    ("show me the menu", "MENU_SEARCH"),
    ("what food is available", "MENU_SEARCH"),
    ("do you have biryani", "MENU_SEARCH"),
    ("looking for paneer butter masala", "MENU_SEARCH"),
    ("i want to search for burgers", "MENU_SEARCH"),
    ("give me butter naan", "MENU_SEARCH"),
    ("show me spicy items", "MENU_SEARCH"),
    ("list desserts", "MENU_SEARCH"),
    ("find chicken tikka", "MENU_SEARCH"),
    ("show the food list", "MENU_SEARCH"),
    ("search for beverages", "MENU_SEARCH"),
    ("what is the price of chicken biryani", "MENU_SEARCH"),
    ("how much does a pizza cost", "MENU_SEARCH"),
    ("list veg foods", "MENU_SEARCH"),
    ("what snacks do you have", "MENU_SEARCH"),
    ("show me items under 200", "MENU_SEARCH"),
    ("biryani venum", "MENU_SEARCH"),
    ("kya khana hai", "MENU_SEARCH"),
    
    # GREETING
    ("hello", "GREETING"),
    ("hi", "GREETING"),
    ("hey", "GREETING"),
    ("hii", "GREETING"),
    ("hlo", "GREETING"),
    ("good morning", "GREETING"),
    ("good afternoon", "GREETING"),
    ("good evening", "GREETING"),
    ("welcome to the chat", "GREETING"),
    ("hey assistant", "GREETING"),
    
    # LAST_ORDER
    ("what did i order last", "LAST_ORDER"),
    ("my last order details", "LAST_ORDER"),
    ("show my previous order", "LAST_ORDER"),
    ("what was my last food order", "LAST_ORDER"),
    ("check last order status", "LAST_ORDER"),
    ("what did i buy last time", "LAST_ORDER"),
    
    # REPEAT_ORDER
    ("repeat my last order", "REPEAT_ORDER"),
    ("order again", "REPEAT_ORDER"),
    ("reorder previous meal", "REPEAT_ORDER"),
    ("repeat that order", "REPEAT_ORDER"),
    ("order the same thing again", "REPEAT_ORDER"),
    ("reorder my last biryani", "REPEAT_ORDER"),
    
    # DELIVERY_QUERY
    ("why is my delivery late", "DELIVERY_QUERY"),
    ("my order is delayed", "DELIVERY_QUERY"),
    ("delivery is slow today", "DELIVERY_QUERY"),
    ("why is the rider taking so long", "DELIVERY_QUERY"),
    ("where is the delivery agent", "DELIVERY_QUERY"),
    ("late delivery issue", "DELIVERY_QUERY"),
    ("rider not moving", "DELIVERY_QUERY"),
    ("late aaguthu", "DELIVERY_QUERY"),
    ("order kyun late hai", "DELIVERY_QUERY"),
    
    # ORDER_HISTORY
    ("show my order history", "ORDER_HISTORY"),
    ("list my past orders", "ORDER_HISTORY"),
    ("what are my orders", "ORDER_HISTORY"),
    ("my orders list", "ORDER_HISTORY"),
    ("history of orders", "ORDER_HISTORY"),
    ("past orders history", "ORDER_HISTORY"),
    
    # EVENT_HISTORY
    ("show event history", "EVENT_HISTORY"),
    ("my event bookings history", "EVENT_HISTORY"),
    ("list my past events", "EVENT_HISTORY"),
    ("event history details", "EVENT_HISTORY"),
    ("event booking list", "EVENT_HISTORY"),
    
    # CORPORATE_HISTORY
    ("show corporate history", "CORPORATE_HISTORY"),
    ("company bookings history", "CORPORATE_HISTORY"),
    ("list corporate contracts", "CORPORATE_HISTORY"),
    ("corporate booking history", "CORPORATE_HISTORY"),
    ("company contracts details", "CORPORATE_HISTORY"),
    
    # ORDER
    ("i want to place an order", "ORDER"),
    ("order details", "ORDER"),
    ("placing a food order", "ORDER"),
    ("how do i order food", "ORDER"),
    ("khana order karna hai", "ORDER"),
    ("food order pannu", "ORDER"),
    
    # EVENT
    ("book an event", "EVENT"),
    ("plan a wedding catering", "EVENT"),
    ("party catering booking", "EVENT"),
    ("schedule birthday catering", "EVENT"),
    ("how to book an event", "EVENT"),
    
    # CORPORATE
    ("corporate catering contracts", "CORPORATE"),
    ("office catering booking", "CORPORATE"),
    ("business lunch contract", "CORPORATE"),
    ("set up corporate meal plan", "CORPORATE"),
    ("how to do corporate booking", "CORPORATE"),
    
    # RECOMMENDATION
    ("what is the best dish", "RECOMMENDATION"),
    ("recommend something popular", "RECOMMENDATION"),
    ("suggest some tasty food", "RECOMMENDATION"),
    ("what's good today", "RECOMMENDATION"),
    ("give me food suggestions", "RECOMMENDATION"),
    ("recommend best main course", "RECOMMENDATION"),
    ("what is your bestseller", "RECOMMENDATION"),
    ("chef special recommendation", "RECOMMENDATION"),
    ("recommend healthy dishes", "RECOMMENDATION"),
    ("show trending foods", "RECOMMENDATION"),
    ("what combo do you suggest", "RECOMMENDATION"),
    ("enna special", "RECOMMENDATION"),
    ("kya special hai", "RECOMMENDATION"),
    ("super aana food kudu", "RECOMMENDATION"),
    
    # ADD_TO_CART
    ("add chicken biryani to cart", "ADD_TO_CART"),
    ("buy butter naan", "ADD_TO_CART"),
    ("add that to my cart", "ADD_TO_CART"),
    ("add this", "ADD_TO_CART"),
    ("add to cart", "ADD_TO_CART"),
    ("add to my basket", "ADD_TO_CART"),
    ("put pizza in my cart", "ADD_TO_CART"),
    ("cart la add pannu", "ADD_TO_CART"),
    ("cart me daalo", "ADD_TO_CART"),
    
    # MENU_SELECTION
    ("add pizza to booking 1001", "MENU_SELECTION"),
    ("select naan for event 12", "MENU_SELECTION"),
    ("add chicken tikka to catering 2", "MENU_SELECTION"),
    ("add to event booking", "MENU_SELECTION"),
]

# Out of domain query strings to help the classifier distinguish domain boundaries
OUT_OF_DOMAIN_EXAMPLES = [
    ("who is the president of US", "UNKNOWN"),
    ("write a python script", "UNKNOWN"),
    ("tell me a joke", "UNKNOWN"),
    ("what is the weather in New York", "UNKNOWN"),
    ("how to bake bread at home", "UNKNOWN"),
    ("who won the match yesterday", "UNKNOWN"),
    ("explain quantum physics to me", "UNKNOWN"),
    ("how to make a website using html", "UNKNOWN"),
    ("recommend a good comedy movie", "UNKNOWN"),
    ("latest news about technology", "UNKNOWN"),
    ("tell me about space exploration", "UNKNOWN"),
    ("what is the meaning of life", "UNKNOWN"),
    ("best stocks to invest in", "UNKNOWN"),
    ("how to fix a car engine", "UNKNOWN"),
    ("teach me java programming", "UNKNOWN"),
    ("can you write a song for me", "UNKNOWN")
]

ALL_TRAINING = TRAINING_DATA + OUT_OF_DOMAIN_EXAMPLES

# Fit Vectorizer and Classifier
vectorizer = TfidfVectorizer(ngram_range=(1, 2), lowercase=True)
classifier = LogisticRegression(C=1.5, max_iter=200)

texts = [item[0] for item in ALL_TRAINING]
labels = [item[1] for item in ALL_TRAINING]

try:
    X = vectorizer.fit_transform(texts)
    classifier.fit(X, labels)
    logging.info("ML Intent Classifier successfully trained in-memory.")
except Exception as e:
    logging.error(f"Failed to train ML Intent Classifier: {e}")

def detect_intent(message: str) -> str:
    message_lower = message.lower().strip()
    
    # 1. Basic deterministic rule overrides for high accuracy on exact matches
    if "track" in message_lower and ("order" in message_lower or "delivery" in message_lower or any(char.isdigit() for char in message_lower)):
        return "TRACKING"
    
    greetings_exact = ["hi", "hello", "hey", "hii", "hlo", "welcome", "good morning", "good afternoon", "good evening", "hello there", "hey assistant"]
    words = re.findall(r'[a-z0-9]+', message_lower)
    # Ensure greeting phrases are matched with word boundaries to avoid false positives (e.g. "hi" in "chicken")
    if any((re.search(rf"\b{re.escape(g)}\b", message_lower) if " " in g else g in words) for g in greetings_exact) and len(words) <= 3:
        return "GREETING"
        
    # Check for direct order ID responses (e.g. standalone numbers or "order id X")
    if re.fullmatch(r'\d+', message_lower) or re.fullmatch(r'order\s*(?:id|#)?\s*\d+', message_lower):
        return "TRACKING"

    if "late" in message_lower or "delayed" in message_lower or "slow" in message_lower or ("delivery" in message_lower and "why" in message_lower):
        return "DELIVERY_QUERY"

    if message_lower.strip() in ["add that", "add this", "add it", "add to cart", "buy that", "buy this", "add to basket", "add that to cart", "add that to my cart"]:
        return "ADD_TO_CART"

    if "repeat this order" in message_lower or "repeat order" in message_lower:
        return "ADD_TO_CART"

    if ("last" in message_lower or "previous" in message_lower) and ("order" in message_lower or "buy" in message_lower or "purchased" in message_lower or "food" in message_lower):
        if "repeat" in message_lower or "again" in message_lower or "reorder" in message_lower:
            return "REPEAT_ORDER"
        return "LAST_ORDER"

    if "repeat my last order" in message_lower or "order again" in message_lower or "reorder" in message_lower:
        return "REPEAT_ORDER"

    recommendation_keywords = ["recommend", "suggest", "popular", "bestseller", "special", "specials", "comfort food", "chef's choice", "chef choice", "trending"]
    if any(k in message_lower for k in recommendation_keywords):
        return "RECOMMENDATION"

    if "event" in message_lower or "birthday" in message_lower or "wedding" in message_lower or "party" in message_lower:
        if "history" not in message_lower and "past" not in message_lower:
            return "EVENT"
        else:
            return "EVENT_HISTORY"

    if "corporate" in message_lower or "office" in message_lower or "company" in message_lower:
        if "history" not in message_lower and "past" not in message_lower:
            return "CORPORATE"
        else:
            return "CORPORATE_HISTORY"

    if "history" in message_lower or "past order" in message_lower or "previous order" in message_lower:
        if "event" in message_lower:
            return "EVENT_HISTORY"
        elif "corporate" in message_lower or "company" in message_lower:
            return "CORPORATE_HISTORY"
        else:
            return "ORDER_HISTORY"

    menu_keywords = ["biryani", "pizza", "burger", "rice", "naan", "roti", "paneer", "dosa", "idli", "curry", "starter", "dessert", "sweet", "menu", "food"]
    if "show" in message_lower or "find" in message_lower or "search" in message_lower or "get" in message_lower:
        if any(kw in message_lower for kw in menu_keywords):
            return "MENU_SEARCH"
    if "have" in message_lower and any(kw in message_lower for kw in menu_keywords):
        return "MENU_SEARCH"
    if message_lower.strip() == "menu" or "show menu" in message_lower or "view menu" in message_lower:
        return "MENU_SEARCH"

    if message_lower.startswith("add ") and ("cart" in message_lower or "basket" in message_lower or "booking" in message_lower or "catering" in message_lower or "event" in message_lower or "order" in message_lower or len(message_lower.split()) <= 4):
        if "booking" in message_lower or "catering" in message_lower:
            return "MENU_SELECTION"
        return "ADD_TO_CART"

    # Strict domain boundary validation check:
    # Reject queries that don't match our allowed concierge domains:
    # food, ordering, tracking, catering, events, pricing, support, etc.
    concierge_keywords = [
        "food", "eat", "order", "delivery", "track", "status", "rider", "delay", "late",
        "menu", "biryani", "pizza", "burger", "naan", "rice", "paneer", "dal", "curry", "chicken",
        "tikka", "kebab", "dessert", "sweet", "drink", "beverage", "soda", "chai", "tea", "coffee",
        "special", "chef", "recommend", "suggest", "popular", "bestseller", "healthy", "spicy", "veg",
        "nonveg", "combo", "thali", "party", "event", "birthday", "wedding", "corporate", "booking",
        "catering", "support", "help", "care", "contact", "complaint", "whatsapp", "call",
        "history", "previous", "last", "repeat", "reorder", "cart", "add", "buy", "price", "cost", "rate",
        "items", "special", "specials", "comfort", "sweet", "sweets", "late delivery", "wrong item", "payment issue", "refund query",
        "pannu", "venum", "enna", "aaguthu", "kya", "hai", "kaha", "kyun", "karna", "daalo", "super"
    ]
    
    greetings = ["hi", "hello", "hey", "hii", "hlo", "morning", "afternoon", "evening"]
    
    words = re.findall(r'[a-z0-9]+', message_lower)
    is_greeting = any(w in greetings for w in words)
    is_domain_match = any(w in concierge_keywords for w in words)
    
    # If no greeting and no domain keywords, and length > 2 words, reject immediately
    if not is_greeting and not is_domain_match and len(words) > 2:
        return "UNKNOWN"

    # 2. Use ML Classifier prediction
    try:
        query_vector = vectorizer.transform([message])
        probs = classifier.predict_proba(query_vector)[0]
        max_idx = np.argmax(probs)
        max_prob = probs[max_idx]
        predicted_class = classifier.classes_[max_idx]
        
        logging.info(f"Intent Prediction: {predicted_class} with probability {max_prob:.2f}")
        
        # Enforce confidence score thresholds to reject general questions
        if max_prob < 0.40:
            return "UNKNOWN"
            
        return predicted_class
    except Exception as e:
        logging.error(f"Error in ML classifier inference: {e}. Falling back to keyword search.")
        # Fallback to basic rule-based classifier if ML inference fails
        if "track" in message_lower or "status" in message_lower:
            return "TRACKING"
        elif "menu" in message_lower or "search" in message_lower or "find" in message_lower:
            return "MENU_SEARCH"
        elif "recommend" in message_lower or "suggest" in message_lower or "what's good" in message_lower:
            return "RECOMMENDATION"
        elif "add" in message_lower and "cart" in message_lower:
            return "ADD_TO_CART"
        elif "history" in message_lower:
            return "ORDER_HISTORY"
        elif "event" in message_lower:
            return "EVENT"
        elif "corporate" in message_lower:
            return "CORPORATE"
        return "UNKNOWN"

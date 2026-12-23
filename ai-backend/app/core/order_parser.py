import re

def extract_order_id(text):
    # Match "order 13", "order id 13", "order #13", "orderid 13", "orderid13"
    match = re.search(r'order\s*(?:id\s*|#\s*)?(\d+)', text.lower())
    if match:
        return int(match.group(1))
    
    # Match "#13"
    match_hash = re.search(r'#\s*(\d+)', text)
    if match_hash:
        return int(match_hash.group(1))
        
    # Standalone number (e.g. "13")
    cleaned = text.strip()
    if cleaned.isdigit():
        return int(cleaned)
        
    return None

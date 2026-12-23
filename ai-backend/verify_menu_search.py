
from app.db.db_loader import search_menu
import json

print("Testing search_menu with query 'biryani'...")
results = search_menu("biryani")
print(json.dumps(results, indent=2))

print("\nTesting search_menu with query 'paneer'...")
results = search_menu("paneer")
print(json.dumps(results, indent=2))

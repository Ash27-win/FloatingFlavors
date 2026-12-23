from app.core.intent_classifier import detect_intent

# Test new history intents
test_queries = [
    "my orders",
    "order history",
    "past orders",
    "my events",
    "event history",
    "past events",
    "my corporate",
    "corporate history",
    "company bookings",
    "chicken biryani",  # Should still be MENU_SEARCH
    "track my order"    # Should still be TRACKING
]

print("Intent Classification - New History Intents:")
print("=" * 60)
for query in test_queries:
    intent = detect_intent(query)
    print(f'Query: "{query}"')
    print(f'Intent: {intent}')
    print()
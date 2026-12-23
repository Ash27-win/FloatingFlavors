from app.core.intent_classifier import detect_intent

# Test menu search detection
queries = [
    'chicken biryani',
    'search for pizza',
    'find butter chicken',
    'show me desserts',
    'i want naan',
    'hello friend',
    'hi there',
    'order butter naan'
]

print('Intent Classification - Priority Fix:')
print('=' * 70)
for query in queries:
    intent = detect_intent(query)
    print(f'Query: "{query}"')
    print(f'Intent: {intent}')
    print()

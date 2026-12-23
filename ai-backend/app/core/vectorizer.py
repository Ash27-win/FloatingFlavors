from collections import Counter

class Vectorizer:
    def __init__(self):
        self.vocab = {}

    def fit(self, documents):
        words = set()
        for doc in documents:
            words.update(doc)
        self.vocab = {w: i for i, w in enumerate(sorted(words))}

    def transform(self, tokens):
        vector = [0] * len(self.vocab)
        counts = Counter(tokens)
        for word, count in counts.items():
            if word in self.vocab:
                vector[self.vocab[word]] = count
        return vector

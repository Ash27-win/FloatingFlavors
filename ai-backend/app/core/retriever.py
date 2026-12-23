from app.core.preprocessing import preprocess
from app.core.similarity import cosine_similarity

class Retriever:
    def __init__(self, vectorizer, documents, vectors):
        self.vectorizer = vectorizer
        self.documents = documents
        self.vectors = vectors

    def retrieve(self, query, top_k=2):
        query_tokens = preprocess(query)
        query_vector = self.vectorizer.transform(query_tokens)

        scores = []
        for i, doc_vector in enumerate(self.vectors):
            score = cosine_similarity(query_vector, doc_vector)
            scores.append((score, self.documents[i]))

        scores.sort(reverse=True, key=lambda x: x[0])
        return [doc for score, doc in scores[:top_k]]

import re

STOPWORDS = {
    "is", "the", "a", "an", "to", "of", "my",
    "what", "why", "when", "where", "how",
    "please", "show", "tell", "me"
}

def normalize_text(text: str) -> str:
    """
    Normalize user input so they can type in any style.
    """
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def preprocess(text: str):
    """
    Used only for RAG vectorization.
    """
    text = normalize_text(text)
    tokens = text.split()
    return [t for t in tokens if t not in STOPWORDS]

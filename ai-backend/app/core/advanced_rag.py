import json
import logging
import os
from pathlib import Path
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from app.core.preprocessing import preprocess
from app.core.vectorizer import Vectorizer
from app.core.retriever import Retriever

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class AdvancedRAG:
    def __init__(self, kb_path='app/data/faqs.json'):
        self.kb_path = kb_path
        self.model = None
        self.index = None
        self.documents = []
        
        # Load FAQ and Knowledge Base files
        self.load_documents()
        
        # Initialize SentenceTransformers and FAISS
        try:
            try:
                self.model = SentenceTransformer('all-MiniLM-L6-v2', local_files_only=True)
            except Exception:
                self.model = SentenceTransformer('all-MiniLM-L6-v2')
            self.build_faiss_index()
            logging.info("FAISS Semantic index successfully built.")
        except Exception as e:
            logging.error(f"Failed to initialize FAISS / SentenceTransformer: {e}. Falling back to TF-IDF.")
            self.model = None
            self.index = None
            
        # Fit TF-IDF fallback vectorizer
        try:
            self.build_tfidf_fallback()
            logging.info("TF-IDF Fallback system initialized.")
        except Exception as e:
            logging.error(f"Failed to build TF-IDF fallback: {e}")

    def load_documents(self):
        self.documents = []
        base_dir = Path(__file__).resolve().parents[2]
        faqs_path = Path(self.kb_path)
        if not faqs_path.is_file():
            faqs_path = base_dir / self.kb_path

        # Load FAQs
        if faqs_path.exists():
            try:
                with open(faqs_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                faqs = data.get('faqs', [])
                for item in faqs:
                    self.documents.append({
                        'id': item['id'],
                        'category': item['category'],
                        'question': item['question'],
                        'answer': item['answer']
                    })
            except Exception as e:
                logging.error(f"Error loading FAQs: {e}")
        else:
            logging.error(f"FAQs file not found at {faqs_path}")

        # Load knowledge_base.json
        kb_path = Path('app/data/knowledge_base.json')
        if not kb_path.is_file():
            kb_path = base_dir / 'app/data/knowledge_base.json'
        if kb_path.exists():
            try:
                with open(kb_path, 'r', encoding='utf-8') as f:
                    kb_data = json.load(f)
                for item in kb_data:
                    content = item['content']
                    self.documents.append({
                        'id': item['id'],
                        'category': 'General',
                        'question': content,
                        'answer': content
                    })
            except Exception as e:
                logging.error(f"Error loading knowledge base: {e}")
        else:
            logging.error(f"Knowledge base file not found at {kb_path}")

    def build_faiss_index(self):
        if not self.documents:
            logging.warning("FAISS: No documents found to index.")
            return
            
        questions = [doc['question'] for doc in self.documents]
        embeddings = self.model.encode(questions, show_progress_bar=False)
        embeddings = np.array(embeddings, dtype='float32')
        
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)
        logging.info(f"FAISS: Indexed {len(questions)} items in semantic database.")

    def build_tfidf_fallback(self):
        if not self.documents:
            return
        tokenized_docs = [preprocess(doc["question"]) for doc in self.documents]
        self.vectorizer = Vectorizer()
        self.vectorizer.fit(tokenized_docs)
        self.vectors = [self.vectorizer.transform(t) for t in tokenized_docs]
        self.fallback_retriever = Retriever(self.vectorizer, self.documents, self.vectors)

    def rebuild_vectors(self):
        """Rebuild the vector database from source files."""
        self.load_documents()
        if self.model:
            try:
                self.build_faiss_index()
            except Exception as e:
                logging.error(f"Failed to rebuild FAISS index: {e}")
        try:
            self.build_tfidf_fallback()
        except Exception as e:
            logging.error(f"Failed to rebuild TF-IDF fallback: {e}")
        logging.info("Vector database and fallback rebuilt successfully.")

    def search(self, query: str) -> str:
        if not self.documents:
            return "I'm sorry, the Floating Flavors knowledge base is currently empty."
            
        # Try FAISS semantic search first
        if self.model and self.index:
            try:
                query_vector = self.model.encode([query], show_progress_bar=False)
                query_vector = np.array(query_vector, dtype='float32')
                
                # Search FAISS index
                distances, indices = self.index.search(query_vector, k=1)
                idx = indices[0][0]
                dist = distances[0][0]
                
                # Convert L2 distance to a cosine similarity metric (0 to 1 range)
                similarity = 1.0 - (float(dist) / 2.0)
                
                if idx != -1 and similarity >= 0.45:
                    meta = self.documents[idx]
                    logging.info(f"FAISS Match: {meta['question']} (similarity: {similarity:.2f})")
                    
                    answer = meta['answer']
                    # Soft zone paraphrasing
                    if 0.45 <= similarity < 0.60:
                        related_categories = ['Orders', 'Live Tracking', 'Delivery']
                        if meta['category'] in related_categories:
                            return f"I might be understanding your question as this. Here's the relevant information: {answer}"
                    if similarity < 0.75:
                        return f"Based on our information, {answer}"
                    return answer
            except Exception as e:
                logging.error(f"FAISS search failed: {e}. Falling back to TF-IDF.")
                
        # TF-IDF Fallback search
        try:
            results = self.fallback_retriever.retrieve(query, top_k=1)
            if results:
                meta = results[0]
                logging.info(f"TF-IDF Fallback Match: {meta['question']}")
                return meta['answer']
        except Exception as e:
            logging.error(f"Fallback search failed: {e}")
            
        return "I'm sorry, I couldn't find any relevant information in our system. Please try asking about our menu, orders, or bookings."
<?php
// PHP Backend for Embeddings + Search (calls Python for embeddings)

// Function to generate embeddings via Python
function generateEmbeddings($text) {
    $command = "python3 -c \"from sentence_transformers import SentenceTransformer; model = SentenceTransformer('all-MiniLM-L6-v2'); print(model.encode(['$text']).tolist())\"";
    $output = shell_exec($command);
    return json_decode($output, true);
}

// Function to store in vector DB (using ChromaDB via Python call)
function storeInVectorDB($id, $text, $metadata) {
    $embedding = generateEmbeddings($text);
    $command = "python3 -c \"
import chromadb
client = chromadb.PersistentClient(path='./chroma_db')
collection = client.get_or_create_collection(name='floating_flavors_kb')
collection.add(documents=['$text'], embeddings=$embedding, metadatas=[{'id': '$id', 'category': '{$metadata['category']}', 'question': '{$metadata['question']}'}], ids=['$id'])
print('Stored')
\"";
    shell_exec($command);
}

// Function to search
function searchVectorDB($query, $top_k = 3) {
    $queryEmbedding = generateEmbeddings($query);
    $command = "python3 -c \"
import chromadb
client = chromadb.PersistentClient(path='./chroma_db')
collection = client.get_collection(name='floating_flavors_kb')
results = collection.query(query_embeddings=$queryEmbedding, n_results=$top_k, include=['documents', 'metadatas'])
print(results)
\"";
    $output = shell_exec($command);
    return json_decode($output, true);
}

// Example usage
// Load KB and store
$kb = json_decode(file_get_contents('knowledge_base.json'), true);
foreach ($kb['faqs'] as $faq) {
    $text = 'Question: ' . $faq['question'] . '\nAnswer: ' . $faq['answer'];
    storeInVectorDB($faq['id'], $text, ['category' => $faq['category'], 'question' => $faq['question']]);
}

// Search example
$query = 'How do I track my order?';
$results = searchVectorDB($query);
echo json_encode($results);
?>
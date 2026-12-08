import chromadb
from sentence_transformers import SentenceTransformer

# 1. Load the textbook text
with open("textbook.txt", "r", encoding="utf-8") as f:
    text = f.read()

# 2. Chunking (Fixed-size with overlap)
def chunk_text(text, chunk_size=500, overlap=100):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

chunks = chunk_text(text)
print(f"Split textbook into {len(chunks)} chunks.")

# 3. Initialize Embedding Model & Vector Database
# all-MiniLM-L6-v2 outputs 384-dimensional vectors
embed_model = SentenceTransformer("all-MiniLM-L6-v2")
chroma_client = chromadb.PersistentClient(path="./chroma_db")

# Delete collection if it already exists (useful when re-running experiments)
try:
    chroma_client.delete_collection(name="textbook_pages")
except Exception:
    pass

collection = chroma_client.create_collection(
    name="textbook_pages",
    metadata={"hnsw:space": "cosine"}  # Explicitly use Cosine Similarity
)

# 4. Embed and Store
embeddings = embed_model.encode(chunks).tolist()
ids = [f"chunk_{i}" for i in range(len(chunks))]

collection.add(
    documents=chunks,
    embeddings=embeddings,
    ids=ids
)

print("Successfully indexed chunks into ChromaDB!")
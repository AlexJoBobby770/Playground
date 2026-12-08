import chromadb
import ollama
from sentence_transformers import SentenceTransformer

# 1. Load Embedding Model and existing ChromaDB
embed_model = SentenceTransformer("all-MiniLM-L6-v2")
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_collection(name="textbook_pages")

# 2. Strict System Prompt to prevent hallucinations
SYSTEM_PROMPT = """
You are a strict textbook study assistant. Answer the user's question using ONLY the provided context below.
Rules:
1. Do NOT use any outside knowledge, assumptions, or extrapolations.
2. If the exact answer cannot be found in the provided context, you MUST reply with exactly: "That isn't mentioned on this page."
3. Keep your answer concise and factual.
"""

def ask_question(question):
    # Step A: Embed the query
    query_embedding = embed_model.encode([question]).tolist()

    # Step B: Retrieve top 3 chunks (Vector Search)
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=3
    )

    retrieved_chunks = results["documents"][0]
    distances = results["distances"][0]

    # Inspect what the retriever actually found (Crucial for debugging RAG)
    print("\n--- RETRIEVED CONTEXT ---")
    for i, (chunk, dist) in enumerate(zip(retrieved_chunks, distances)):
        # Note: Chroma returns cosine distance (0 = identical, 2 = opposite)
        similarity = 1 - dist
        print(f"[Chunk {i+1} | Cosine Sim: {similarity:.3f}]: {chunk[:120].replace(chr(10), ' ')}...")
    print("-------------------------\n")

    # Step C: Combine chunks into context
    context_block = "\n\n---\n\n".join(retrieved_chunks)

    # Step D: Generate answer with Ollama
    user_message = f"Context:\n{context_block}\n\nQuestion: {question}"
    
    response = ollama.chat(
        model="llama3.2",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message}
        ],
        options={
            "temperature": 0.0  # Zero temperature reduces creativity/hallucination
        }
    )

    return response["message"]["content"]

# Interactive Query Loop
if __name__ == "__main__":
    print("RAG System Ready. Type 'exit' to quit.")
    while True:
        q = input("\nAsk a question: ")
        if q.lower() in ["exit", "quit"]:
            break
        answer = ask_question(q)
        print(f"Answer: {answer}")
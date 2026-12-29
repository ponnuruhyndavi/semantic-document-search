import chromadb
from sentence_transformers import SentenceTransformer
from groq import Groq

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "fictional_handbook_knowledge"
_model = None

def get_embedding_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL_NAME)
    return _model


def build_vector_store(chunks, persist_dir="chroma_db"):
    """Create embeddings and store chunks plus metadata in a persistent ChromaDB collection."""
    if not chunks:
        raise ValueError("No chunks were supplied.")

    client = chromadb.PersistentClient(path=persist_dir)
    collection = client.get_or_create_collection(name=COLLECTION_NAME)
    model = get_embedding_model()

    texts = [item["text"] for item in chunks]
    vectors = model.encode(texts, convert_to_numpy=True).tolist()

    collection.upsert(
        ids=[item["id"] for item in chunks],
        documents=texts,
        embeddings=vectors,
        metadatas=[item["metadata"] for item in chunks]
    )
    return collection.count()


def retrieve_chunks(question, persist_dir="chroma_db", top_k=3):
    """Return the top matching chunks, including source metadata and distance."""
    client = chromadb.PersistentClient(path=persist_dir)
    try:
        collection = client.get_collection(name=COLLECTION_NAME)
    except Exception:
        return []

    if collection.count() == 0:
        return []

    model = get_embedding_model()
    query_vector = model.encode([question], convert_to_numpy=True).tolist()
    result = collection.query(
        query_embeddings=query_vector,
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    output = []
    for text, metadata, distance in zip(
        result["documents"][0],
        result["metadatas"][0],
        result["distances"][0]
    ):
        output.append({
            "text": text,
            "metadata": metadata,
            "distance": float(distance)
        })
    return output


def generate_answer(question, context, api_key):
    """Generate a context-grounded answer with Groq."""
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        temperature=0.1,
        messages=[
            {
                "role": "system",
                "content": (
                    "Answer using only the supplied context. If the context does not contain "
                    "the answer, say: 'The provided documents do not contain this information.' "
                    "Do not invent policies. Mention the relevant source filename and page when possible."
                )
            },
            {
                "role": "user",
                "content": f"Context:\n{context}\n\nQuestion: {question}"
            }
        ]
    )
    return response.choices[0].message.content

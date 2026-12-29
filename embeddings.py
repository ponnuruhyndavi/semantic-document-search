import chromadb

from sentence_transformers import SentenceTransformer

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection = client.get_or_create_collection(
    name="library_faq"
)


def store_chunks(chunks):

    for index, chunk in enumerate(chunks):

        embedding = model.encode(
            chunk["text"]
        ).tolist()

        collection.upsert(
            ids=[f"chunk_{index}"],

            documents=[chunk["text"]],

            embeddings=[embedding],

            metadatas=[{
                "source_id": chunk["source_id"],
                "page": chunk["page"]
            }]
        )


def search_chunks(question):

    query_embedding = model.encode(
        question
    ).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=3
    )

    return results
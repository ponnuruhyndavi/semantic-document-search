import os
import streamlit as st

from ingestion import load_documents, chunk_documents
from retrieval import (
    build_vector_store,
    retrieve_chunks,
    generate_answer
)

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Knowledge-base Q&A Bot",
    page_icon="📚",
    layout="wide"
)

st.title("PDF and Knowledge-base Q&A Bot")

st.write(
    "Ask questions about the fictional library and "
    "examination handbook."
)

DOCS_DIR = "documents"
DB_DIR = "chroma_db"


# ---------------- API KEY HANDLING ----------------

def get_api_key():
    """Read Groq API key safely from Streamlit secrets or environment."""
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        key = ""

    return key or os.getenv("GROQ_API_KEY", "")


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.header("Knowledge Base")

    st.write(
        "Add your TXT and PDF documents to the "
        "`documents` folder."
    )

    if st.button("Build / Update Knowledge Base", type="primary"):

        try:
            with st.spinner(
                "Reading documents and creating embeddings..."
            ):

                docs = load_documents(DOCS_DIR)

                if not docs:
                    st.error(
                        "No readable documents found. "
                        "Please add TXT or PDF files."
                    )
                else:
                    chunks = chunk_documents(
                        docs,
                        chunk_size=40,
                        overlap=10
                    )

                    if not chunks:
                        st.error("No text chunks were created.")

                    else:
                        total = build_vector_store(
                            chunks,
                            persist_dir=DB_DIR
                        )

                        st.success(
                            "Knowledge base created successfully!"
                        )

                        st.write(f"Documents/pages loaded: {len(docs)}")
                        st.write(f"Chunks indexed: {total}")

        except Exception as error:
            st.error(f"Knowledge base error: {error}")


# ---------------- QUESTION INPUT ----------------

st.subheader("Ask a Question")

question = st.text_input(
    "Enter your question",
    placeholder="How many academic leave days are allowed?"
)

if st.button("Find Answer", type="primary"):

    if not question.strip():

        st.warning("Please enter a question.")

    elif not os.path.isdir(DB_DIR):

        st.warning(
            "Please build the knowledge base first "
            "using the sidebar button."
        )

    else:

        try:
            # Retrieve relevant passages
            with st.spinner("Searching the knowledge base..."):

                results = retrieve_chunks(
                    question,
                    persist_dir=DB_DIR,
                    top_k=3
                )

            if not results:

                st.info(
                    "No relevant information was found "
                    "in the available documents."
                )

            else:

                # Display retrieved passages
                st.subheader("Retrieved Source Passages")

                context_parts = []

                for i, item in enumerate(results, start=1):

                    meta = item["metadata"]

                    with st.expander(
                        f"Passage {i}: {meta.get('filename', 'Unknown file')} "
                        f"| Page {meta.get('page', 'N/A')}",
                        expanded=True
                    ):

                        st.write(item["text"])

                        st.caption(
                            f"Source ID: {meta.get('source_id', 'Unknown')} "
                            f"| Distance: {item.get('distance', 'N/A')}"
                        )

                    context_parts.append(
                        f"Source: {meta.get('filename', 'Unknown')} "
                        f"| Page: {meta.get('page', 'N/A')}\n"
                        f"{item['text']}"
                    )

                # Generate answer
                api_key = get_api_key()

                if not api_key:

                    st.warning(
                        "Groq API key not configured. "
                        "Add GROQ_API_KEY to "
                        "`.streamlit/secrets.toml` "
                        "to generate an AI answer."
                    )

                else:

                    with st.spinner("Generating answer..."):

                        answer = generate_answer(
                            question,
                            "\n\n".join(context_parts),
                            api_key
                        )

                    st.subheader("Answer")

                    st.success(answer)

        except Exception as error:

            st.error(
                f"Something went wrong while processing "
                f"your question: {error}"
            )


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "This demonstration uses a fictional training handbook. "
    "Answers are generated using retrieved document context."
)

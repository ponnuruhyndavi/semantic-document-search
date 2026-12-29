# PDF and Knowledge-base Q&A Bot

## Project overview
A small Retrieval-Augmented Generation (RAG) application that answers questions using a fictional library and examination handbook. It reads TXT/PDF files, splits text into overlapping chunks, creates sentence embeddings, stores them in ChromaDB, retrieves relevant passages, and optionally generates a grounded answer using Groq.

## Project structure
```text
week-04/
├── app.py
├── ingestion.py
├── retrieval.py
├── requirements.txt
├── README.md
├── evaluation.csv
├── documents/
├── outputs/
├── screenshots/
└── chroma_db/          # created locally when the knowledge base is built
```

## Setup
1. Create and activate a virtual environment.
2. Install dependencies:
   `pip install -r requirements.txt`
3. Put the approved fictional `.txt` and `.pdf` files in `documents/`.
4. Add a Groq API key to `.streamlit/secrets.toml`:
   ```toml
   GROQ_API_KEY = "your_api_key_here"
   ```
   Do not commit this file or expose the key in screenshots.
5. Run:
   `streamlit run app.py`
6. Select **Build / Update knowledge base**, then enter a question.

## Chunking configuration
The example uses 40 words per chunk and 10 words of overlap. The step size is 30 words. Start offsets are zero-based word offsets. Chunking is performed separately for each TXT document and each PDF page.

## Data stored between ingestion and query
ChromaDB stores each chunk's text, embedding vector, and metadata (filename, source ID, page number, and word offsets). The query path embeds the user's question and searches the stored vectors.

## General answer versus grounded answer
A general language model may answer from broad learned patterns and may not know the fictional handbook. The RAG version retrieves relevant handbook passages and instructs the model to answer only from those passages. If the retrieved context does not contain the answer, it should say so.

## PDF extraction check
The application uses PyMuPDF to extract text from PDF pages. Compare the extracted text with the visible PDF page and note any missing, garbled, or incorrectly ordered text in your own extraction log. Do not describe a manually typed transcription as an extraction result.

## Evaluation
Run each test yourself and update `evaluation.csv` with the actual result. Do not mark a test as passed until you have executed it. Include at least one query whose answer is absent from the documents to check the fallback behaviour.

## Screenshots to include
Save genuine screenshots of:
- The project folder structure in VS Code.
- The app after successfully building/indexing the knowledge base.
- A question and the retrieved source passage(s), with filename and page visible.
- The generated answer.
- A PDF page beside or followed by its extracted text, showing the extraction comparison.
- A chunking demonstration showing chunk size 40, overlap 10, and offsets.

Hide API keys, personal information, and unrelated desktop content before committing screenshots.

## Limitations
This is a learning demonstration using a small fictional knowledge base. Retrieval quality depends on document quality, chunking, and the embedding model. A retrieved passage is not a guarantee that an answer is correct; verify it against the original document.

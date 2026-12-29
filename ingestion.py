from pathlib import Path
import fitz  # PyMuPDF

def load_documents(folder_path="documents"):
    """Load .txt and .pdf files. PDF pages are kept as separate records."""
    folder = Path(folder_path)
    folder.mkdir(parents=True, exist_ok=True)
    records = []

    for path in sorted(folder.iterdir()):
        if path.suffix.lower() == ".txt":
            text = path.read_text(encoding="utf-8", errors="ignore").strip()
            if text:
                records.append({
                    "text": text,
                    "filename": path.name,
                    "source_id": path.stem.upper(),
                    "page": 1
                })

        elif path.suffix.lower() == ".pdf":
            with fitz.open(path) as pdf:
                for page_number, page in enumerate(pdf, start=1):
                    text = page.get_text("text").strip()
                    if text:
                        records.append({
                            "text": text,
                            "filename": path.name,
                            "source_id": path.stem.upper(),
                            "page": page_number
                        })
    return records


def chunk_text(text, chunk_size=40, overlap=10):
    """Split text into word windows; returned offsets are zero-based word offsets."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be at least 0 and smaller than chunk_size.")

    words = text.split()
    chunks = []
    step = chunk_size - overlap

    for start in range(0, len(words), step):
        window = words[start:start + chunk_size]
        if not window:
            break
        chunks.append({
            "text": " ".join(window),
            "start_word": start,
            "end_word": start + len(window)
        })
        if start + chunk_size >= len(words):
            break
    return chunks


def chunk_documents(records, chunk_size=40, overlap=10):
    """Chunk each loaded document/page and preserve its source metadata."""
    all_chunks = []
    for record in records:
        pieces = chunk_text(record["text"], chunk_size, overlap)
        for number, piece in enumerate(pieces, start=1):
            all_chunks.append({
                "id": f'{record["source_id"]}_P{record["page"]}_C{number}',
                "text": piece["text"],
                "metadata": {
                    "filename": record["filename"],
                    "source_id": record["source_id"],
                    "page": int(record["page"]),
                    "start_word": int(piece["start_word"]),
                    "end_word": int(piece["end_word"])
                }
            })
    return all_chunks

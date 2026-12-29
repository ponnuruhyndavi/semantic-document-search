def split_text(text, chunk_size=40, overlap=10):

    words = text.split()

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid overlap")

    chunks = []

    step = chunk_size - overlap

    for start in range(0, len(words), step):

        chunk_words = words[start:start + chunk_size]

        if not chunk_words:
            break

        chunks.append({
            "start_offset": start,
            "text": " ".join(chunk_words)
        })

        if start + chunk_size >= len(words):
            break

    return chunks
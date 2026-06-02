import uuid
import fitz  # pymupdf
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

# ── Embedding model (loaded once globally) ───────────────────────────────────
_embedder = None

def get_embedder() -> SentenceTransformer:
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedder


# ── In-memory session store ───────────────────────────────────────────────────
# session_id -> { index, chunks: [{text, page, chunk_id}] }
sessions: dict = {}


# ── Text chunking ─────────────────────────────────────────────────────────────
def chunk_text(text: str, chunk_size: int = 400, overlap: int = 80) -> list[str]:
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        chunk = " ".join(words[start : start + chunk_size])
        if chunk.strip():
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


# ── PDF processing ────────────────────────────────────────────────────────────
def process_pdf(pdf_bytes: bytes) -> tuple[str, int]:
    """
    Extract text from PDF, chunk it, embed each chunk, build a FAISS index.
    Returns (session_id, total_chunks).
    """
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    all_chunks: list[dict] = []

    for page_num in range(len(doc)):
        text = doc[page_num].get_text()
        if not text.strip():
            continue
        for chunk in chunk_text(text):
            all_chunks.append({
                "text": chunk,
                "page": page_num + 1,
                "chunk_id": len(all_chunks),
            })

    doc.close()

    if not all_chunks:
        raise ValueError("No readable text found in this PDF.")

    # Embed all chunks
    embedder = get_embedder()
    texts = [c["text"] for c in all_chunks]
    embeddings = np.array(
        embedder.encode(texts, show_progress_bar=False, batch_size=64),
        dtype=np.float32,
    )
    faiss.normalize_L2(embeddings)  # Cosine similarity via inner product

    # Build FAISS index
    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    session_id = str(uuid.uuid4())
    sessions[session_id] = {"index": index, "chunks": all_chunks}

    return session_id, len(all_chunks)


# ── Question answering ────────────────────────────────────────────────────────
def ask_question(session_id: str, question: str, top_k: int = 5) -> dict:
    """
    Retrieve the most relevant chunks for `question`, then ask Claude.
    Returns { answer, citations }.
    """
    if session_id not in sessions:
        raise ValueError("Session not found — please re-upload your PDF.")

    session = sessions[session_id]
    embedder = get_embedder()

    # Embed question
    q_emb = np.array(
        embedder.encode([question], show_progress_bar=False), dtype=np.float32
    )
    faiss.normalize_L2(q_emb)

    # FAISS search
    scores, indices = session["index"].search(q_emb, top_k)

    relevant = []
    for score, idx in zip(scores[0], indices[0]):
        if idx >= 0:
            chunk = session["chunks"][idx].copy()
            chunk["score"] = float(score)
            relevant.append(chunk)

    # Build context block
    context = "\n\n---\n\n".join(
        f"[Source {i + 1} — Page {c['page']}]\n{c['text']}"
        for i, c in enumerate(relevant)
    )

    # Call Groq
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a medical document assistant. Answer questions based ONLY on the "
                    "provided document excerpts. Cite sources (e.g. 'According to Source 2…'). "
                    "Use plain language where possible but keep medical terms accurate. "
                    "If the answer is not in the excerpts, say so clearly. Never fabricate information."
                ),
            },
            {
                "role": "user",
                "content": f"Document excerpts:\n\n{context}\n\nQuestion: {question}",
            },
        ],
        temperature=0.2,
        max_tokens=1024,
    )

    answer = response.choices[0].message.content

    citations = [
        {
            "source": i + 1,
            "page": c["page"],
            "excerpt": c["text"][:220].rstrip() + "…",
            "score": round(c["score"], 3),
        }
        for i, c in enumerate(relevant)
    ]

    return {"answer": answer, "citations": citations}

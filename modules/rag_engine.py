"""Optional semantic retrieval using local Ollama embeddings, with keyword fallback."""
import math
import re
import requests

OLLAMA_URL = "http://127.0.0.1:11434"
EMBED_MODEL = "bge-m3"


def _words(text):
    text = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", text.lower())
    text = re.sub(r"[أإآ]", "ا", text).replace("ة", "ه").replace("ى", "ي")
    return set(re.findall(r"[\w]+", text))


def _cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def embed_texts(texts, model=EMBED_MODEL, timeout=180):
    """Return vectors from Ollama /api/embed; raises a useful error if unavailable."""
    response = requests.post(
        f"{OLLAMA_URL}/api/embed",
        json={"model": model, "input": texts},
        timeout=timeout,
    )
    response.raise_for_status()
    vectors = response.json().get("embeddings", [])
    if len(vectors) != len(texts):
        raise RuntimeError("عدد المتجهات المعادة لا يطابق عدد النصوص.")
    return vectors


def retrieve_cached(question, chunks, cached_vectors=None, limit=5, prefer_semantic=True, model=EMBED_MODEL):
    """Retrieve chunks and return cached document vectors for reuse in later questions."""
    if not chunks:
        return [], "لا توجد مقاطع مفهرسة", cached_vectors
    if prefer_semantic:
        try:
            if cached_vectors is None:
                texts = [c["text"] for c in chunks]
                cached_vectors = [v for i in range(0, len(texts), 16)
                                  for v in embed_texts(texts[i:i + 16], model=model)]
            qv = embed_texts([question], model=model)[0]
            ranked = sorted(
                ((_cosine(qv, vector), chunk) for vector, chunk in zip(cached_vectors, chunks)),
                key=lambda item: item[0], reverse=True,
            )
            selected = [chunk for score, chunk in ranked[:limit] if score > 0.12]
            if selected:
                return selected, f"بحث دلالي محلي ({model})", cached_vectors
        except (requests.RequestException, ValueError, KeyError, RuntimeError):
            cached_vectors = None
    qwords = _words(question)
    scored = []
    for index, chunk in enumerate(chunks):
        cwords = _words(chunk["text"])
        score = len(qwords & cwords) / max(1, len(qwords))
        if score:
            scored.append((score, -index, chunk))
    scored.sort(reverse=True)
    return [item[2] for item in scored[:limit]], "بحث بالكلمات (احتياطي)", cached_vectors


def retrieve(question, chunks, limit=5, prefer_semantic=True, model=EMBED_MODEL):
    """Compatibility wrapper returning (ranked_chunks, method)."""
    selected, method, _ = retrieve_cached(
        question, chunks, cached_vectors=None, limit=limit,
        prefer_semantic=prefer_semantic, model=model,
    )
    return selected, method

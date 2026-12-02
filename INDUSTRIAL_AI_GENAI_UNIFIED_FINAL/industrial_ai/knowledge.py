"""Offline technical-document ingestion and evidence retrieval."""
from pathlib import Path
import re
import hashlib

SUPPORTED_TEXT = {".txt", ".md", ".csv", ".yaml", ".yml", ".json"}
SUPPORTED_DOCS = {".pdf", ".docx"}
SUPPORTED_IMAGES = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}

def _read_pdf(path):
    import fitz
    doc = fitz.open(path)
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text("text").strip()
        if text:
            pages.append({"page": i + 1, "text": text})
    return pages

def _read_docx(path):
    from docx import Document
    doc = Document(path)
    chunks = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    for ti, table in enumerate(doc.tables, 1):
        for row in table.rows:
            chunks.append(" | ".join(cell.text.strip() for cell in row.cells))
    return [{"page": None, "text": "\n".join(chunks)}] if chunks else []

def _read_image_ocr(path):
    """Optional OCR. Requires local Tesseract executable and pytesseract."""
    from PIL import Image
    import pytesseract
    text = pytesseract.image_to_string(Image.open(path))
    return [{"page": None, "text": text.strip()}] if text.strip() else []

def extract_document(path, enable_ocr=False):
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return _read_pdf(path)
    if suffix == ".docx":
        return _read_docx(path)
    if suffix in SUPPORTED_TEXT:
        return [{"page": None, "text": path.read_text(encoding="utf-8", errors="replace")}]
    if suffix in SUPPORTED_IMAGES and enable_ocr:
        return _read_image_ocr(path)
    raise ValueError(f"Unsupported file type: {suffix}")

def split_text(text, chunk_chars=1100, overlap=160):
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    chunks, start = [], 0
    while start < len(text):
        end = min(len(text), start + chunk_chars)
        if end < len(text):
            boundary = text.rfind(". ", start, end)
            if boundary > start + chunk_chars // 2:
                end = boundary + 1
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(start + 1, end - overlap)
    return chunks

def ingest_file(path, source_name=None, enable_ocr=False):
    source_name = source_name or Path(path).name
    pages = extract_document(path, enable_ocr=enable_ocr)
    records = []
    for item in pages:
        for chunk_index, chunk in enumerate(split_text(item["text"])):
            if not chunk:
                continue
            digest = hashlib.sha256(
                f"{source_name}|{item['page']}|{chunk_index}|{chunk}".encode("utf-8")
            ).hexdigest()
            records.append({
                "source": source_name,
                "page": item["page"],
                "chunk_index": chunk_index,
                "content": chunk,
                "content_hash": digest
            })
    return records

def retrieve_evidence(query, records, top_k=5):
    """TF-IDF retrieval; fully local and returns source/page evidence."""
    if not records:
        return []
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    corpus = [r["content"] for r in records]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words=None)
    try:
        matrix = vectorizer.fit_transform(corpus + [query])
        scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
    except ValueError:
        return []
    ranked = scores.argsort()[::-1][:top_k]
    results = []
    for idx in ranked:
        if scores[idx] <= 0:
            continue
        item = dict(records[int(idx)])
        item["relevance"] = float(scores[idx])
        results.append(item)
    return results

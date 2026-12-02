"""Local multimodal file ingestion. Optional parsers fail closed with clear status."""
from __future__ import annotations
from pathlib import Path
import io, json, tempfile
import pandas as pd

ALLOWED = {".txt",".md",".pdf",".docx",".csv",".xlsx",".json",".xml",
           ".png",".jpg",".jpeg",".webp",".wav",".mp3",".m4a",".mp4",".mov"}

def _table_summary(name: str, df: pd.DataFrame) -> dict:
    numeric = df.select_dtypes(include="number")
    stats = numeric.describe().round(3).to_dict() if not numeric.empty else {}
    preview = df.head(10).astype(object).where(pd.notna(df.head(10)), None).to_dict("records")
    return {"name":name,"rows":int(len(df)),"columns":[str(c) for c in df.columns],
            "numeric_stats":stats,"preview":preview}

def ingest_file(name: str, raw: bytes, max_mb: int = 200) -> dict:
    ext = Path(name).suffix.lower()
    if ext not in ALLOWED:
        return {"name":name,"kind":ext,"status":"unsupported","text":"","tables":[],"warnings":["Unsupported file extension."]}
    if len(raw) > max_mb * 1024 * 1024:
        raise ValueError(f"{name}: file exceeds {max_mb} MB")
    result = {"name":name,"kind":ext,"status":"processed","text":"","tables":[],"warnings":[],"metadata":{}}
    try:
        if ext in {".txt",".md",".xml"}:
            result["text"] = raw.decode("utf-8", errors="replace")
        elif ext == ".json":
            obj = json.loads(raw.decode("utf-8", errors="replace"))
            result["text"] = json.dumps(obj, ensure_ascii=False, indent=2)
        elif ext == ".pdf":
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw))
            result["text"] = "\n".join(p.extract_text() or "" for p in reader.pages)
            result["metadata"]["pages"] = len(reader.pages)
        elif ext == ".docx":
            from docx import Document
            doc = Document(io.BytesIO(raw))
            parts = [p.text for p in doc.paragraphs if p.text.strip()]
            for table in doc.tables:
                parts.extend(" | ".join(c.text for c in row.cells) for row in table.rows)
            result["text"] = "\n".join(parts)
        elif ext == ".csv":
            df = pd.read_csv(io.BytesIO(raw))
            result["tables"].append(_table_summary(name, df))
            result["text"] = df.head(200).to_string(index=False)
        elif ext == ".xlsx":
            book = pd.ExcelFile(io.BytesIO(raw))
            for sheet in book.sheet_names:
                df = pd.read_excel(book, sheet_name=sheet)
                result["tables"].append(_table_summary(f"{name}:{sheet}", df))
                result["text"] += f"\n## {sheet}\n{df.head(200).to_string(index=False)}"
        elif ext in {".png",".jpg",".jpeg",".webp"}:
            from PIL import Image
            image = Image.open(io.BytesIO(raw))
            result["metadata"].update({"width":image.width,"height":image.height,"format":image.format})
            try:
                import pytesseract
                result["text"] = pytesseract.image_to_string(image)
                result["metadata"]["ocr"] = "tesseract"
            except Exception:
                result["status"] = "partial"
                result["warnings"].append("Image metadata extracted; OCR unavailable. Install Tesseract binary.")
        elif ext in {".wav",".mp3",".m4a"}:
            try:
                from faster_whisper import WhisperModel
                model = WhisperModel("tiny", device="cpu", compute_type="int8")
                # faster-whisper accepts a path; materialize temporary bytes.
                with tempfile.NamedTemporaryFile(suffix=ext) as tmp:
                    tmp.write(raw); tmp.flush()
                    segments, info = model.transcribe(tmp.name, vad_filter=True)
                    result["text"] = " ".join(s.text.strip() for s in segments)
                    result["metadata"].update({"language":info.language,"duration":info.duration})
            except Exception as exc:
                result["status"] = "partial"
                result["warnings"].append(f"Audio transcription unavailable: {type(exc).__name__}. Install model/runtime; first use may download model weights.")
        elif ext in {".mp4",".mov"}:
            try:
                import cv2
                with tempfile.NamedTemporaryFile(suffix=ext) as tmp:
                    tmp.write(raw); tmp.flush()
                    cap = cv2.VideoCapture(tmp.name)
                    fps = cap.get(cv2.CAP_PROP_FPS) or 1.0
                    frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
                    duration = frames / fps if fps else 0
                    result["metadata"].update({"fps":fps,"frames":frames,"duration_seconds":duration})
                    # Sample at most 8 frames and OCR visible text where possible.
                    import pytesseract
                    samples, sec = [], 0.0
                    while sec < duration and len(samples) < 8:
                        cap.set(cv2.CAP_PROP_POS_MSEC, sec*1000)
                        ok, frame = cap.read()
                        if not ok: break
                        samples.append(pytesseract.image_to_string(frame))
                        sec += max(duration/8, 1)
                    cap.release()
                    result["text"] = "\n".join(x for x in samples if x.strip())
                    result["metadata"]["sampled_frames"] = len(samples)
            except Exception as exc:
                result["status"] = "partial"
                result["warnings"].append(f"Video metadata/frame OCR unavailable: {type(exc).__name__}.")
    except Exception as exc:
        result["status"] = "failed"
        result["warnings"].append(f"Parser failure: {type(exc).__name__}: {exc}")
    return result

def chunk_text(text: str, chunk_size: int = 900, overlap: int = 120) -> list[str]:
    text = " ".join(text.split())
    if not text: return []
    chunks, start = [], 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        chunks.append(text[start:end])
        if end == len(text): break
        start = max(end-overlap, start+1)
    return chunks

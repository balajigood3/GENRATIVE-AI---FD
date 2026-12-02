"""Offline industrial image and drawing screening utilities.

These utilities provide OCR, image enhancement, visual-difference maps and
heuristic screening only. They are not certified engineering drawing readers,
corrosion classifiers, leak detectors or safety inspection systems.
"""
from pathlib import Path
import hashlib
import numpy as np
from PIL import Image, ImageChops, ImageEnhance, ImageFilter, ImageStat

SUPPORTED = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}

def open_image(path):
    img = Image.open(path)
    return img.convert("RGB")

def image_metadata(path):
    img = open_image(path)
    return {
        "filename": Path(path).name,
        "width": img.width,
        "height": img.height,
        "format": Image.open(path).format,
        "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest()
    }

def preprocess_for_ocr(path):
    img = open_image(path).convert("L")
    img = ImageEnhance.Contrast(img).enhance(1.8)
    img = img.filter(ImageFilter.SHARPEN)
    return img

def ocr_image(path, lang="eng"):
    """Optional OCR; requires local Tesseract binary + pytesseract."""
    import pytesseract
    img = preprocess_for_ocr(path)
    data = pytesseract.image_to_data(img, lang=lang, output_type=pytesseract.Output.DICT)
    words = []
    for i, token in enumerate(data["text"]):
        token = token.strip()
        if token:
            words.append({
                "text": token,
                "confidence": float(data["conf"][i]) if str(data["conf"][i]).replace(".", "", 1).lstrip("-").isdigit() else -1,
                "bbox": [int(data[k][i]) for k in ("left", "top", "width", "height")]
            })
    return {"text": " ".join(x["text"] for x in words), "tokens": words}

def visual_features(path):
    img = open_image(path)
    arr = np.asarray(img).astype(np.float32)
    gray = arr.mean(axis=2)
    return {
        "width": int(img.width),
        "height": int(img.height),
        "mean_brightness": float(gray.mean()),
        "brightness_std": float(gray.std()),
        "mean_red": float(arr[:, :, 0].mean()),
        "mean_green": float(arr[:, :, 1].mean()),
        "mean_blue": float(arr[:, :, 2].mean()),
        "edge_density_proxy": float(np.abs(np.diff(gray, axis=0)).mean() + np.abs(np.diff(gray, axis=1)).mean())
    }

def heuristic_surface_screen(path):
    """Color/texture heuristic; NOT a validated corrosion or leakage detector."""
    img = open_image(path)
    arr = np.asarray(img).astype(np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    # Rust-like hue heuristic; highly sensitive to lighting, coatings and material.
    rust_mask = (r > 75) & (r > g * 1.12) & (g > b * 0.85) & ((r - b) > 18)
    # Dark irregular region heuristic; may be shadow, dirt, oil, hole or normal surface.
    luminance = 0.299*r + 0.587*g + 0.114*b
    dark_mask = luminance < np.percentile(luminance, 12)
    total = float(r.size)
    return {
        "suspected_rust_color_fraction": float(rust_mask.sum() / total),
        "dark_region_fraction": float(dark_mask.sum() / total),
        "status": "SCREENING_ONLY_REQUIRES_INSPECTION",
        "warning": "Not corrosion/leak confirmation. Lighting, paint, material and camera conditions strongly affect these heuristics."
    }

def compare_drawings(path_a, path_b, output_path=None):
    """Pixel-level revision comparison after resize; not semantic CAD comparison."""
    a, b = open_image(path_a), open_image(path_b)
    original_sizes = {"revision_a": a.size, "revision_b": b.size}
    if a.size != b.size:
        b = b.resize(a.size)
    diff = ImageChops.difference(a, b)
    enhanced = ImageEnhance.Contrast(diff).enhance(4.0)
    stats = ImageStat.Stat(diff)
    mean_diff = float(sum(stats.mean) / len(stats.mean))
    changed = np.asarray(diff).max(axis=2) > 24
    changed_fraction = float(changed.mean())
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        enhanced.save(output_path)
    return {
        "mean_pixel_difference": mean_diff,
        "changed_pixel_fraction": changed_fraction,
        "original_sizes": original_sizes,
        "comparison_type": "PIXEL_DIFFERENCE_ONLY",
        "warning": "Not a verified engineering revision delta. Validate scale, alignment, layers, revisions and each apparent change against controlled source drawings."
    }, enhanced


EQUIPMENT_KEYWORDS = {
    "pump": ["PUMP", "P-", "PMP"],
    "motor": ["MOTOR", "M-"],
    "transformer": ["TRANSFORMER", "TX-", "T-"],
    "turbine": ["TURBINE", "TG-"],
    "generator": ["GENERATOR", "GEN-", "G-"],
    "compressor": ["COMPRESSOR", "K-"],
    "valve": ["VALVE", "XV-", "MOV-", "CV-"],
    "instrument": ["TRANSMITTER", "PT-", "TT-", "FT-", "LT-", "PI-", "TI-"],
    "breaker": ["BREAKER", "CB-", "VCB", "ACB"],
    "heat_exchanger": ["HEAT EXCHANGER", "E-", "HX-"]
}

def suggest_equipment_categories(ocr_text):
    """Suggest candidate categories from OCR labels/tags; human confirmation required."""
    upper = (ocr_text or "").upper()
    matches = []
    for category, keywords in EQUIPMENT_KEYWORDS.items():
        hits = [word for word in keywords if word in upper]
        if hits:
            matches.append({"candidate": category, "matched_tokens": hits,
                            "status": "UNVERIFIED_OCR_SUGGESTION"})
    return matches

def save_ocr_evidence(db_path, source_name, image_path, ocr_result, drawing_type):
    from .db import get_connection
    import json
    with get_connection(db_path) as con:
        con.execute("""INSERT INTO visual_evidence
        (created_at, source_name, drawing_type, image_path, extracted_text, metadata_json)
        VALUES (datetime('now'), ?, ?, ?, ?, ?)""",
        (source_name, drawing_type, str(image_path), ocr_result.get("text", ""),
         json.dumps(ocr_result, ensure_ascii=False)))
        text = (ocr_result.get("text") or "").strip()
        if text:
            digest = hashlib.sha256(f"{source_name}|visual_ocr|{text}".encode("utf-8")).hexdigest()
            con.execute("""INSERT OR IGNORE INTO knowledge_chunks
            (source, page, chunk_index, content, content_hash)
            VALUES (?, NULL, 0, ?, ?)""", (source_name, text, digest))

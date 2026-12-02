"""Build a clean Release 1.0 ZIP from this project directory."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parents[1] / "INDUSTRIAL_AI_GENAI_UNIFIED_FINAL_RELEASE_1_0.zip"
EXCLUDED_PARTS = {".git", ".pytest_cache", "__pycache__", ".venv", "venv", "data", "models"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".db", ".sqlite", ".sqlite3"}
EXCLUDED_NAMES = {".env"}

files=[]
for path in ROOT.rglob("*"):
    if not path.is_file():
        continue
    rel=path.relative_to(ROOT)
    if any(part in EXCLUDED_PARTS for part in rel.parts):
        continue
    if path.name in EXCLUDED_NAMES or path.suffix in EXCLUDED_SUFFIXES:
        continue
    if path == OUT:
        continue
    files.append((path, Path(ROOT.name) / rel))

with ZipFile(OUT, "w", ZIP_DEFLATED, compresslevel=9) as zf:
    for source, archive_name in sorted(files, key=lambda x: str(x[1]).lower()):
        zf.write(source, archive_name.as_posix())
with ZipFile(OUT) as zf:
    bad=zf.testzip()
    if bad:
        raise SystemExit(f"ZIP integrity failed: {bad}")
digest=hashlib.sha256(OUT.read_bytes()).hexdigest()
print(f"Created: {OUT}")
print(f"Files: {len(files)}")
print(f"Bytes: {OUT.stat().st_size}")
print(f"SHA256: {digest}")

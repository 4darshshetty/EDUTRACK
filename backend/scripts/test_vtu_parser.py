import sys
from pathlib import Path
import json

# Add backend root to Python import path
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.services.pdf_extractor import extract_pdf_text
from app.services.vtu_parser import parse_vtu_result

pdf_path = BACKEND_DIR / "data" / "sample_vtu_result.pdf"

if not pdf_path.exists():
    print("ERROR: Sample PDF not found.")
    print("Expected location:", pdf_path)
    raise SystemExit(1)

extracted = extract_pdf_text(pdf_path.read_bytes())
parsed = parse_vtu_result(extracted["text"])

print(json.dumps(parsed, indent=2))

import re
from io import BytesIO
from pypdf import PdfReader


def extract_text_from_bytes(data: bytes, filename: str) -> str:
    if filename.lower().endswith(".pdf"):
        reader = PdfReader(BytesIO(data))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()
    return data.decode("utf-8", errors="replace").strip()


def split_into_clauses(raw_text: str) -> dict[str, str]:
    cleaned = re.sub(r"\r\n", "\n", raw_text.strip())
    if not cleaned:
        return {}
    pattern = re.compile(r"(?m)(?=\d{1,2}\.\s+[A-Z])")
    parts = [p.strip() for p in pattern.split(cleaned) if p.strip()]
    numbered = [p for p in parts if re.match(r"\d{1,2}\.\s+[A-Z]", p)]
    if not numbered:
        paragraphs = [p.strip() for p in cleaned.split("\n\n") if p.strip()]
        return {f"clause_{i + 1}": text for i, text in enumerate(paragraphs)}
    clauses: dict[str, str] = {}
    for idx, part in enumerate(numbered, start=1):
        match = re.match(r"(\d{1,2})\.\s+([\n]+)", part)
        key = f"clause_{match.group(1)}" if match else f"clause_{idx}"
        clauses[key] = part
    return clauses

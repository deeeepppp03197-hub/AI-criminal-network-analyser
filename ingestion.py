
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import json
import uuid

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".csv", ".json", ".md", ".log"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def _extract_pdf(path: Path) -> str:
    try:
        import fitz
    except ImportError as exc:
        raise RuntimeError("PDF support requires PyMuPDF. Install requirements.txt.") from exc
    document = fitz.open(path)
    try:
        return "\n".join(page.get_text("text") for page in document)
    finally:
        document.close()


def _normalise_dict(item: dict, index: int, source_file: str, digest: str, source_type: str) -> dict:
    # Preserve original fields while adding stable common metadata.
    return {
        "record_id": str(uuid.uuid4()),
        "source_file": source_file,
        "source_sha256": digest,
        "record_type": "case_record",
        "case_reference": str(item.get("case_reference") or item.get("case_id") or item.get("case_no") or f"UNSPECIFIED-{index}"),
        "date": str(item.get("date") or item.get("incident_date") or ""),
        "location": str(item.get("location") or item.get("district") or ""),
        "incident_type": str(item.get("incident_type") or item.get("crime_type") or item.get("category") or ""),
        "description": str(item.get("description") or item.get("summary") or item.get("details") or ""),
        "entities": item.get("entities", []) if isinstance(item.get("entities", []), list) else [],
        "source_type": source_type,
        "original_fields": item,
        "ingested_at": datetime.now(timezone.utc).isoformat(),
    }


def process_file(path: Path) -> dict:
    path = Path(path)
    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported extension: {ext}")

    digest = sha256_file(path)
    if ext == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        if not rows:
            raise ValueError("CSV has no data rows or no header row.")
        records = [_normalise_dict(row, i + 1, path.name, digest, "csv") for i, row in enumerate(rows)]
        return {"record_id": str(uuid.uuid4()), "source_file": path.name, "source_sha256": digest,
                "record_type": "batch", "source_type": "csv", "record_count": len(records),
                "records": records, "ingested_at": datetime.now(timezone.utc).isoformat()}

    if ext == ".json":
        data = json.loads(_read_text(path))
        rows = data if isinstance(data, list) else data.get("records", [data]) if isinstance(data, dict) else None
        if not isinstance(rows, list) or not rows:
            raise ValueError("JSON must contain an object, a list, or an object with a non-empty 'records' list.")
        records = [_normalise_dict(row if isinstance(row, dict) else {"description": str(row)},
                                   i + 1, path.name, digest, "json") for i, row in enumerate(rows)]
        return {"record_id": str(uuid.uuid4()), "source_file": path.name, "source_sha256": digest,
                "record_type": "batch", "source_type": "json", "record_count": len(records),
                "records": records, "ingested_at": datetime.now(timezone.utc).isoformat()}

    text = _extract_pdf(path) if ext == ".pdf" else _read_text(path)
    if not text.strip():
        raise ValueError("The uploaded file contains no extractable text.")
    record = _normalise_dict({"description": text[:50000]}, 1, path.name, digest, ext.lstrip("."))
    return record

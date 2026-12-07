
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from datetime import datetime, timezone
import json
import shutil

from modules.ingestion import process_file, SUPPORTED_EXTENSIONS

BASE_DIR = Path(__file__).resolve().parents[1]
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
FRONTEND_DIR = BASE_DIR / "frontend"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="AI Powered Criminals Network Analyser",
    version="0.1.0",
    description="SIH26189 educational prototype — Module 1 data ingestion."
)
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
async def dashboard():
    return (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/api/health")
async def health():
    return {"status": "ok", "project": "SIH26189", "module": "Module 1 - Data Ingestion"}


@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    filename = Path(file.filename or "upload").name
    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )

    # Stream to disk with a practical prototype size limit.
    destination = UPLOAD_DIR / filename
    if destination.exists():
        stem, suffix = destination.stem, destination.suffix
        destination = UPLOAD_DIR / f"{stem}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}{suffix}"

    size = 0
    try:
        with destination.open("wb") as out:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > 15 * 1024 * 1024:
                    out.close()
                    destination.unlink(missing_ok=True)
                    raise HTTPException(status_code=413, detail="File exceeds 15 MB limit.")
                out.write(chunk)
        result = process_file(destination)
        result["source_file"] = destination.name
        result["ingested_at"] = datetime.now(timezone.utc).isoformat()
        output_path = PROCESSED_DIR / f"{result['record_id']}.json"
        output_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        return {"message": "File processed successfully", "record": result}
    except HTTPException:
        raise
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail=f"Could not process file: {exc}") from exc
    finally:
        await file.close()


@app.get("/api/records")
async def list_records():
    records = []
    for path in sorted(PROCESSED_DIR.glob("*.json"), reverse=True):
        try:
            records.append(json.loads(path.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, OSError):
            continue
    return {"count": len(records), "records": records}


@app.get("/api/stats")
async def stats():
    paths = list(PROCESSED_DIR.glob("*.json"))
    types = {}
    for path in paths:
        try:
            item = json.loads(path.read_text(encoding="utf-8"))
            key = item.get("source_type", "unknown")
            types[key] = types.get(key, 0) + 1
        except (json.JSONDecodeError, OSError):
            pass
    return {"total_records": len(paths), "by_source_type": types}

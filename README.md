
# AI Powered Criminals Network Analyser (SIH26189)

An educational prototype for ingesting, validating, normalising and exploring fragmented investigation records. The project is designed as a modular foundation for later entity-linking, knowledge-graph and explainable network-analysis components.

> **Data and safety notice:** This repository contains synthetic demonstration records only. NCRB publications are cited as public statistical/reference material; this project does not contain confidential NCRB case files, police databases, CDRs, or real criminal identities. Do not upload personal, confidential, or operational law-enforcement data.

## Current implementation

### Module 1 — Data ingestion and preparation
- Upload PDF, TXT, CSV, JSON, Markdown and LOG files.
- Validate supported file types and basic file integrity.
- Extract text from PDFs (when PyMuPDF is installed).
- Parse CSV and JSON records.
- Normalise records into a common JSON structure.
- Generate a record ID and SHA-256 hash for each uploaded source file.
- Preserve uploaded originals in `data/uploads/`.
- Save normalised output in `data/processed/`.
- View records and basic ingestion statistics in a browser dashboard.

### Planned modules (not yet implemented)
1. Entity extraction and entity resolution (people, locations, vehicles, identifiers).
2. Cross-record entity linking with provenance and confidence.
3. Criminal knowledge graph construction.
4. Network and suspicious-pattern analysis.
5. Explainable investigative leads and analyst review.

The planned modules are roadmap items, not claims of completed functionality.

## Tech stack
- Python 3.10+
- FastAPI and Uvicorn
- Pandas
- PyMuPDF (PDF text extraction)
- HTML, CSS and JavaScript
- JSON / CSV for prototype storage

## Run locally

### 1. Clone the repository
```bash
git clone https://github.com/YOUR-USERNAME/AI-Criminal-Network-Analyser.git
cd AI-Criminal-Network-Analyser
```

### 2. Create and activate a virtual environment
Windows:
```powershell
py -m venv .venv
.venv\Scripts\activate
```
macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Start the application
```bash
uvicorn backend.main:app --reload
```

Open:
- Dashboard: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/api/health

## Project structure
```text
AI-Criminal-Network-Analyser/
├── backend/
│   ├── __init__.py
│   └── main.py
├── modules/
│   ├── __init__.py
│   └── ingestion.py
├── frontend/
│   └── index.html
├── data/
│   ├── sample/
│   │   ├── sample_cases.csv
│   │   └── sample_case.json
│   ├── uploads/
│   │   └── .gitkeep
│   └── processed/
│       └── .gitkeep
├── docs/
│   ├── ARCHITECTURE.md
│   └── DATA_AND_ETHICS.md
├── tests/
│   └── test_ingestion.py
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Application health |
| POST | `/api/upload` | Upload and process a supported file |
| GET | `/api/records` | List normalised records |
| GET | `/api/stats` | Ingestion statistics |

## Data format
Each normalised record has a common structure:
```json
{
  "record_id": "generated-id",
  "source_file": "sample_cases.csv",
  "source_sha256": "sha256-hex-digest",
  "record_type": "case_record",
  "case_reference": "DEMO-2026-001",
  "date": "2026-01-15",
  "location": "Demo City",
  "incident_type": "Synthetic example",
  "description": "Synthetic demonstration text.",
  "entities": [],
  "source_type": "csv",
  "ingested_at": "ISO-8601 timestamp"
}
```

## NCRB reference
Use official NCRB publications as background/reference material for crime-data categories and reporting context:
- National Crime Records Bureau: https://ncrb.gov.in/
- Crime in India publications: https://ncrb.gov.in/en/Crime-in-India

The sample dataset in this repository is synthetic and is not copied from NCRB case records.

## Testing
```bash
pytest
```

## Responsible-use principles
- Treat system output as leads for human review, never proof of guilt.
- Do not infer guilt, predict that a person will commit a crime, or rank real people as criminals.
- Keep source provenance for every extracted field and relationship.
- Use access controls, audit logs, retention policies and legal review before any real-world deployment.
- Test only with synthetic or lawfully authorised, appropriately protected data.

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Contributions should include tests and documentation where relevant.

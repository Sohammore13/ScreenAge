# PrintShop Bot

A production-minded printing shop order management system built with **FastAPI**, **SQLite + SQLAlchemy**, **PyMuPDF**, **React + Vite + Tailwind CSS** (upcoming), and **Meta WhatsApp Cloud API + LLM tool calling** (upcoming).

---

## Project Structure

```text
.
├── .gitignore
├── README.md
└── backend/
    ├── .env.example          # Sample environment variables
    ├── requirements.txt      # Python backend dependencies
    └── app/
        ├── __init__.py
        ├── main.py           # FastAPI app initialization, lifespan, CORS, and routers
        ├── config.py         # Environment-based settings (Pydantic Settings)
        ├── database.py       # SQLite engine, SQLAlchemy session, Base, and init_db
        ├── models/           # SQLAlchemy ORM models
        │   ├── __init__.py
        │   ├── enums.py      # Shared enums (ColorMode, PrintSide, OrderStatus, PrinterStatus)
        │   ├── customer.py   # Customer model
        │   ├── order.py      # Order model
        │   ├── printer.py    # Printer model
        │   └── print_rate.py # Configurable shop printing rates
        ├── schemas/          # Pydantic request/response schemas
        │   ├── __init__.py
        │   ├── error.py      # Standard ErrorResponse schema
        │   ├── file.py       # FileUploadResponse schema
        │   └── health.py     # HealthCheckResponse schema
        ├── routes/           # API route handlers
        │   ├── __init__.py
        │   ├── files.py      # POST /api/files/upload and GET /upload-test
        │   └── health.py     # GET /health endpoint
        ├── services/         # Business logic layer
        │   ├── __init__.py
        │   └── pdf_service.py # PDF validation, safe storage, and PyMuPDF page counting
        └── utils/            # Shared utilities and global error handling
            ├── __init__.py
            └── exceptions.py # Custom exceptions and FastAPI exception handlers
```

---

## Getting Started (Backend)

### 1. Create and Activate a Virtual Environment

From the `backend` directory:

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment:

- **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **Windows (Command Prompt):**
  ```cmd
  .\.venv\Scripts\activate.bat
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env`:

- **Windows (PowerShell):**
  ```powershell
  Copy-Item .env.example .env
  ```
- **macOS / Linux:**
  ```bash
  cp .env.example .env
  ```

### 4. Run the Backend Server

```bash
uvicorn app.main:app --reload
```

The API will start at `http://127.0.0.1:8000`:
- Health check: `GET http://127.0.0.1:8000/health`
- Interactive Swagger docs: `http://127.0.0.1:8000/docs`
- PDF upload test page: `http://127.0.0.1:8000/upload-test`

---

## Testing PDF Upload & Page Counting (`POST /api/files/upload`)

1. **Browser Test UI:** Open `http://127.0.0.1:8000/upload-test`, choose a `.pdf` file, and click **Upload PDF** to inspect the JSON response (`file_id`, `original_filename`, `page_count`, `file_size`, `status`).
2. **Swagger UI:** Open `http://127.0.0.1:8000/docs`, expand `POST /api/files/upload`, click **Try it out**, select a PDF file, and execute.
3. **cURL:**
   ```bash
   curl -X POST "http://127.0.0.1:8000/api/files/upload" \
     -F "file=@sample.pdf;type=application/pdf"
   ```

Example `201 Created` response:

```json
{
  "file_id": "9b1deb4d3b7d4bad9bdd2b0d7b3dcb6d",
  "original_filename": "sample.pdf",
  "page_count": 3,
  "file_size": 14820,
  "status": "uploaded"
}
```

---

## Roadmap

- **Phase 1 (Complete):** Backend project structure, FastAPI app, SQLite + SQLAlchemy setup, environment config, health-check endpoint, error handling, and core database models (`Customer`, `Order`, `Printer`, `PrintRate`).
- **Phase 2 (In Progress):** PDF upload & PyMuPDF page counting (`POST /api/files/upload` complete); next: pricing calculation, order creation, token generation, printer suggestion, and print queue management.
- **Phase 3:** React + Vite + Tailwind CSS Admin Dashboard.
- **Phase 4:** Meta WhatsApp Cloud API webhook & LLM tool-calling agent integration.

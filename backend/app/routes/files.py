from fastapi import APIRouter, Depends, File, UploadFile, status
from fastapi.responses import HTMLResponse

from app.config import Settings, get_settings
from app.schemas.error import ErrorResponse
from app.schemas.file import FileUploadResponse
from app.services.pdf_service import process_uploaded_pdf

router = APIRouter(tags=["Files"])

_UPLOAD_TEST_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>PrintShop Bot - PDF Upload Test</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 640px; margin: 48px auto; padding: 0 16px; color: #1f2937; }
    .card { border: 1px solid #e5e7eb; border-radius: 10px; padding: 24px; background: #fff; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
    h1 { margin-top: 0; font-size: 1.4rem; }
    button { background: #2563eb; color: #fff; border: none; padding: 10px 18px; border-radius: 6px; cursor: pointer; font-weight: 600; }
    button:disabled { opacity: 0.6; cursor: not-allowed; }
    pre { background: #f3f4f6; padding: 14px; border-radius: 6px; overflow-x: auto; font-size: 0.9rem; }
    .row { display: flex; gap: 12px; align-items: center; margin: 16px 0; flex-wrap: wrap; }
  </style>
</head>
<body>
  <div class="card">
    <h1>PrintShop Bot — PDF Upload & Page Count Tester</h1>
    <p>Select a PDF file to upload to <code>POST /api/files/upload</code> and inspect its page count.</p>
    <form id="uploadForm">
      <div class="row">
        <input type="file" id="pdfInput" name="file" accept=".pdf,application/pdf" required />
        <button type="submit" id="submitBtn">Upload PDF</button>
      </div>
    </form>
    <h3>Result</h3>
    <pre id="result">Waiting for upload...</pre>
  </div>
  <script>
    const form = document.getElementById("uploadForm");
    const resultEl = document.getElementById("result");
    const submitBtn = document.getElementById("submitBtn");

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const file = document.getElementById("pdfInput").files[0];
      if (!file) return;

      submitBtn.disabled = true;
      resultEl.textContent = "Uploading and counting pages...";

      const formData = new FormData();
      formData.append("file", file);

      try {
        const res = await fetch("/api/files/upload", { method: "POST", body: formData });
        const data = await res.json();
        resultEl.textContent = JSON.stringify({ http_status: res.status, ...data }, null, 2);
      } catch (err) {
        resultEl.textContent = "Request failed: " + err.message;
      } finally {
        submitBtn.disabled = false;
      }
    });
  </script>
</body>
</html>
"""


@router.post(
    "/api/files/upload",
    response_model=FileUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a PDF document",
    description="Validate, store, and count pages of an uploaded PDF file using PyMuPDF.",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid, unsafe, empty, or corrupted PDF"},
        413: {"model": ErrorResponse, "description": "Uploaded file exceeds maximum allowed size"},
    },
)
async def upload_pdf(
    file: UploadFile = File(..., description="PDF file to upload"),
    settings: Settings = Depends(get_settings),
) -> FileUploadResponse:
    """Handle multipart PDF upload, save safely, and return page count metadata."""
    return await process_uploaded_pdf(upload_file=file, settings=settings)


@router.get(
    "/upload-test",
    response_class=HTMLResponse,
    include_in_schema=False,
)
def upload_test_page() -> HTMLResponse:
    """Serve a lightweight HTML page to test PDF uploads and page counting."""
    return HTMLResponse(content=_UPLOAD_TEST_HTML)

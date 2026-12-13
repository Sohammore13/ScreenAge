import re
from pathlib import Path
from typing import Optional
from uuid import uuid4

import pymupdf
from fastapi import UploadFile, status

from app.config import Settings
from app.schemas.file import FileUploadResponse
from app.utils.exceptions import AppException

ALLOWED_CONTENT_TYPES = {
    "application/pdf",
    "application/x-pdf",
    "application/octet-stream",
}
CHUNK_SIZE_BYTES = 1024 * 1024  # 1 MB
_SAFE_FILENAME_CHARS_RE = re.compile(r"[^A-Za-z0-9._ -]+")


def sanitize_pdf_filename(raw_filename: Optional[str]) -> str:
    """Validate and sanitize an uploaded filename, blocking path traversal."""
    if not raw_filename or not raw_filename.strip():
        raise AppException(
            message="Filename is missing.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error="invalid_filename",
        )

    if "\x00" in raw_filename or "/" in raw_filename or "\\" in raw_filename or ".." in raw_filename:
        raise AppException(
            message="Unsafe filename or path traversal detected.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error="unsafe_filename",
        )

    cleaned = _SAFE_FILENAME_CHARS_RE.sub("_", raw_filename.strip()).strip(" .")
    if not cleaned or not cleaned.lower().endswith(".pdf"):
        raise AppException(
            message="Only .pdf files are allowed.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error="invalid_file_type",
        )

    return cleaned


def validate_content_type(content_type: Optional[str]) -> None:
    """Ensure the declared MIME type is compatible with PDF files."""
    if content_type and content_type.lower() not in ALLOWED_CONTENT_TYPES:
        raise AppException(
            message=f"Unsupported file content type: {content_type}. Only PDF files are allowed.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error="invalid_file_type",
        )


async def read_validated_pdf_bytes(
    upload_file: UploadFile, max_size_bytes: int, max_size_mb: int
) -> bytes:
    """Read uploaded bytes safely while enforcing max file size and PDF magic header."""
    chunks: list[bytes] = []
    total_size = 0

    while True:
        chunk = await upload_file.read(CHUNK_SIZE_BYTES)
        if not chunk:
            break
        total_size += len(chunk)
        if total_size > max_size_bytes:
            raise AppException(
                message=f"File exceeds maximum allowed size of {max_size_mb} MB.",
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                error="file_too_large",
            )
        chunks.append(chunk)

    if total_size == 0:
        raise AppException(
            message="Uploaded file is empty.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error="empty_file",
        )

    content = b"".join(chunks)
    if b"%PDF-" not in content[:1024]:
        raise AppException(
            message="File content is not a valid PDF document.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error="invalid_pdf",
        )

    return content


def count_pdf_pages(source: bytes | Path) -> int:
    """Open PDF bytes or file path with PyMuPDF and return its total page count."""
    try:
        open_kwargs = (
            {"stream": source, "filetype": "pdf"}
            if isinstance(source, (bytes, bytearray))
            else {"filename": source, "filetype": "pdf"}
        )
        with pymupdf.open(**open_kwargs) as doc:
            if doc.needs_pass:
                raise AppException(
                    message="Password-protected PDFs are not supported.",
                    status_code=status.HTTP_400_BAD_REQUEST,
                    error="encrypted_pdf",
                )
            page_count = doc.page_count
    except AppException:
        raise
    except Exception as exc:
        raise AppException(
            message="Uploaded PDF appears to be corrupted or unreadable.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error="corrupted_pdf",
        ) from exc

    if page_count <= 0:
        raise AppException(
            message="PDF contains no readable pages.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error="invalid_pdf",
        )

    return page_count


def resolve_safe_upload_path(upload_dir: str, stored_filename: str) -> Path:
    """Resolve destination path inside upload_dir and verify it cannot escape it."""
    base_dir = Path(upload_dir).resolve()
    base_dir.mkdir(parents=True, exist_ok=True)

    target_path = (base_dir / stored_filename).resolve()
    if not target_path.is_relative_to(base_dir):
        raise AppException(
            message="Unsafe storage path detected.",
            status_code=status.HTTP_400_BAD_REQUEST,
            error="unsafe_path",
        )

    return target_path


async def process_uploaded_pdf(
    upload_file: UploadFile, settings: Settings
) -> FileUploadResponse:
    """Validate, store, and count pages for an uploaded PDF file."""
    safe_original_name = sanitize_pdf_filename(upload_file.filename)
    validate_content_type(upload_file.content_type)

    file_bytes = await read_validated_pdf_bytes(
        upload_file=upload_file,
        max_size_bytes=settings.max_upload_size_bytes,
        max_size_mb=settings.MAX_UPLOAD_SIZE_MB,
    )

    # Validate and count pages in memory before writing anything to disk.
    page_count = count_pdf_pages(file_bytes)

    file_id = uuid4().hex
    stored_filename = f"{file_id}.pdf"
    destination_path = resolve_safe_upload_path(settings.UPLOAD_DIR, stored_filename)
    destination_path.write_bytes(file_bytes)

    return FileUploadResponse(
        file_id=file_id,
        original_filename=safe_original_name,
        page_count=page_count,
        file_size=len(file_bytes),
        status="uploaded",
    )

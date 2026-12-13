from pydantic import BaseModel


class FileUploadResponse(BaseModel):
    """Response payload returned after uploading and inspecting a PDF file."""

    file_id: str
    original_filename: str
    page_count: int
    file_size: int
    status: str

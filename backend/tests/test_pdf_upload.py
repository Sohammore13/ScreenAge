import tempfile
import unittest
from pathlib import Path

import pymupdf
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app


def create_sample_pdf_bytes(num_pages: int) -> bytes:
    """Create a real in-memory PDF with the specified number of pages using PyMuPDF."""
    doc = pymupdf.open()
    for page_index in range(1, num_pages + 1):
        page = doc.new_page()
        page.insert_text((72, 72), f"PrintShop Bot Test Page {page_index}")
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


class TestPdfUploadEndpoint(unittest.TestCase):
    """Integration tests for POST /api/files/upload and GET /upload-test."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.upload_dir = Path(self.temp_dir.name)

        def override_settings() -> Settings:
            return Settings(
                UPLOAD_DIR=str(self.upload_dir),
                MAX_UPLOAD_SIZE_MB=1,
            )

        app.dependency_overrides[get_settings] = override_settings
        self.client = TestClient(app)

    def tearDown(self) -> None:
        app.dependency_overrides.clear()
        self.temp_dir.cleanup()

    def test_upload_single_page_pdf(self) -> None:
        pdf_bytes = create_sample_pdf_bytes(1)
        res = self.client.post(
            "/api/files/upload",
            files={"file": ("single_page.pdf", pdf_bytes, "application/pdf")},
        )
        self.assertEqual(res.status_code, 201)
        data = res.json()
        self.assertEqual(data["original_filename"], "single_page.pdf")
        self.assertEqual(data["page_count"], 1)
        self.assertEqual(data["file_size"], len(pdf_bytes))
        self.assertEqual(data["status"], "uploaded")
        self.assertTrue((self.upload_dir / f"{data['file_id']}.pdf").is_file())

    def test_upload_multi_page_pdf(self) -> None:
        pdf_bytes = create_sample_pdf_bytes(5)
        res = self.client.post(
            "/api/files/upload",
            files={"file": ("lecture_notes.pdf", pdf_bytes, "application/pdf")},
        )
        self.assertEqual(res.status_code, 201)
        data = res.json()
        self.assertEqual(data["original_filename"], "lecture_notes.pdf")
        self.assertEqual(data["page_count"], 5)
        self.assertEqual(data["file_size"], len(pdf_bytes))
        self.assertEqual(data["status"], "uploaded")

    def test_reject_path_traversal_filename(self) -> None:
        pdf_bytes = create_sample_pdf_bytes(1)
        for bad_name in ("../../evil.pdf", "..\\secret.pdf", "dir/nested.pdf"):
            res = self.client.post(
                "/api/files/upload",
                files={"file": (bad_name, pdf_bytes, "application/pdf")},
            )
            self.assertEqual(res.status_code, 400)
            self.assertEqual(res.json()["error"], "unsafe_filename")
        self.assertEqual(list(self.upload_dir.iterdir()), [])

    def test_reject_non_pdf_extension(self) -> None:
        res = self.client.post(
            "/api/files/upload",
            files={"file": ("notes.txt", b"hello", "text/plain")},
        )
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.json()["error"], "invalid_file_type")

    def test_reject_wrong_content_type(self) -> None:
        pdf_bytes = create_sample_pdf_bytes(1)
        res = self.client.post(
            "/api/files/upload",
            files={"file": ("fake.pdf", pdf_bytes, "image/png")},
        )
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.json()["error"], "invalid_file_type")

    def test_reject_empty_file(self) -> None:
        res = self.client.post(
            "/api/files/upload",
            files={"file": ("empty.pdf", b"", "application/pdf")},
        )
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.json()["error"], "empty_file")

    def test_reject_fake_pdf_content(self) -> None:
        res = self.client.post(
            "/api/files/upload",
            files={"file": ("fake.pdf", b"not actually a pdf", "application/pdf")},
        )
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.json()["error"], "invalid_pdf")

    def test_reject_corrupted_pdf_and_cleanup(self) -> None:
        corrupted = b"%PDF-1.7\n%%corrupted-body-without-xref-or-pages"
        res = self.client.post(
            "/api/files/upload",
            files={"file": ("broken.pdf", corrupted, "application/pdf")},
        )
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.json()["error"], "corrupted_pdf")
        self.assertEqual(list(self.upload_dir.iterdir()), [])

    def test_reject_oversized_pdf(self) -> None:
        oversized = b"%PDF-1.4\n" + (b"0" * (1024 * 1024 + 100))
        res = self.client.post(
            "/api/files/upload",
            files={"file": ("huge.pdf", oversized, "application/pdf")},
        )
        self.assertEqual(res.status_code, 413)
        self.assertEqual(res.json()["error"], "file_too_large")

    def test_upload_test_html_page(self) -> None:
        res = self.client.get("/upload-test")
        self.assertEqual(res.status_code, 200)
        self.assertIn("/api/files/upload", res.text)


if __name__ == "__main__":
    unittest.main()

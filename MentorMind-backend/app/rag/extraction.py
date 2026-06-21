from io import BytesIO

from docx import Document
from pypdf import PdfReader


class DocumentExtractionService:
    def extract(self, filename: str, content_type: str, data: bytes) -> str:
        lowered = filename.lower()
        if lowered.endswith(".pdf") or content_type == "application/pdf":
            return self._extract_pdf(data)
        if lowered.endswith(".docx") or content_type.endswith("wordprocessingml.document"):
            return self._extract_docx(data)
        if lowered.endswith((".txt", ".md", ".markdown")) or content_type.startswith("text/"):
            return data.decode("utf-8", errors="replace")
        raise ValueError("Unsupported document type. Upload PDF, DOCX, TXT, or Markdown.")

    def _extract_pdf(self, data: bytes) -> str:
        reader = PdfReader(BytesIO(data))
        return "\n\n".join(page.extract_text() or "" for page in reader.pages).strip()

    def _extract_docx(self, data: bytes) -> str:
        document = Document(BytesIO(data))
        return "\n\n".join(paragraph.text for paragraph in document.paragraphs if paragraph.text.strip())

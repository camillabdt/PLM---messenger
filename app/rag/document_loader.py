"""Document loader for institutional PDF files."""

from pathlib import Path

from pypdf import PdfReader


class DocumentLoader:
    """Load PDF documents from a directory recursively."""

    def __init__(self, raw_path: str = "data/raw") -> None:
        """Initialize document loader."""
        self.raw_path = Path(raw_path)

    def load(self) -> list[dict[str, str]]:
        """Load all PDF pages from raw_path recursively."""
        pages: list[dict[str, str]] = []

        for pdf_path in sorted(self.raw_path.rglob("*.pdf")):
            pages.extend(self._load_pdf(pdf_path))

        return pages

    def _load_pdf(self, pdf_path: Path) -> list[dict[str, str]]:
        """Load text pages from one PDF."""
        reader = PdfReader(str(pdf_path))
        loaded_pages: list[dict[str, str]] = []

        for page_index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            clean_text = " ".join(text.split())

            if not clean_text.strip():
                continue

            loaded_pages.append(
                {
                    "text": clean_text,
                    "source": str(pdf_path.relative_to(self.raw_path)),
                    "page": str(page_index),
                }
            )

        return loaded_pages

"""Document loading utilities for institutional PDF files."""

from pathlib import Path

from pypdf import PdfReader


class DocumentLoader:
    """Load PDF documents from a directory."""

    def __init__(self, raw_data_path: str) -> None:
        """Initialize the loader with the raw data directory."""
        self.raw_data_path = Path(raw_data_path)

    def load_pdfs(self) -> list[dict[str, str]]:
        """Load all PDF files and return page-level documents."""
        documents: list[dict[str, str]] = []

        for pdf_path in sorted(self.raw_data_path.glob("*.pdf")):
            reader = PdfReader(str(pdf_path))

            for page_number, page in enumerate(reader.pages, start=1):
                text = page.extract_text() or ""

                if text.strip():
                    documents.append(
                        {
                            "text": text.strip(),
                            "source": pdf_path.name,
                            "page": str(page_number),
                        }
                    )

        return documents

"""Text chunking utilities for RAG indexing."""


class TextChunker:
    """Split documents into overlapping text chunks."""

    def __init__(self, chunk_size: int, chunk_overlap: int) -> None:
        """Initialize chunking parameters."""
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_documents(
        self,
        documents: list[dict[str, str]],
    ) -> list[dict[str, str]]:
        """Split page-level documents into smaller chunks."""
        chunks: list[dict[str, str]] = []

        for document in documents:
            text = self._normalize_text(document["text"])

            for index, chunk_text in enumerate(self._split_text(text), start=1):
                chunks.append(
                    {
                        "text": chunk_text,
                        "source": document["source"],
                        "page": document["page"],
                        "chunk": str(index),
                    }
                )

        return chunks

    def _split_text(self, text: str) -> list[str]:
        """Split a text into overlapping chunks."""
        if len(text) <= self.chunk_size:
            return [text]

        chunks: list[str] = []
        start = 0
        step = self.chunk_size - self.chunk_overlap

        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end].strip()

            if chunk:
                chunks.append(chunk)

            start += step

        return chunks

    def _normalize_text(self, text: str) -> str:
        """Normalize whitespace in extracted text."""
        return " ".join(text.split())

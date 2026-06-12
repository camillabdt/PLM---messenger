"""Text chunking utilities."""

from dataclasses import dataclass


@dataclass
class TextChunker:
    """Split loaded pages into overlapping chunks."""

    chunk_size: int = 1200
    chunk_overlap: int = 250

    def split(self, pages: list[dict[str, str]]) -> list[dict[str, str]]:
        """Split pages into chunks."""
        chunks: list[dict[str, str]] = []

        for page in pages:
            page_chunks = self._split_text(page["text"])

            for index, text in enumerate(page_chunks):
                chunks.append(
                    {
                        "text": text,
                        "source": page["source"],
                        "page": page["page"],
                        "chunk": str(index),
                    }
                )

        return chunks

    def _split_text(self, text: str) -> list[str]:
        """Split a single text into overlapping chunks."""
        if len(text) <= self.chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end].strip()

            if chunk:
                chunks.append(chunk)

            start += self.chunk_size - self.chunk_overlap

        return chunks

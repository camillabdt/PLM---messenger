"""Ingest institutional documents into the RAG pipeline."""

import os

from dotenv import load_dotenv

from app.rag.chunker import TextChunker
from app.rag.document_loader import DocumentLoader


def main() -> None:
    """Load PDF files, split them into chunks, and show ingestion summary."""
    load_dotenv()

    raw_data_path = os.getenv("RAW_DATA_PATH", "data/raw")
    chunk_size = int(os.getenv("CHUNK_SIZE", "800"))
    chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "150"))

    loader = DocumentLoader(raw_data_path=raw_data_path)
    documents = loader.load_pdfs()

    chunker = TextChunker(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    chunks = chunker.split_documents(documents)

    print("Pampa Live Messenger - Document Ingestion")
    print("----------------------------------------")
    print(f"Documents loaded: {len(documents)} pages")
    print(f"Chunks generated: {len(chunks)}")

    for chunk in chunks[:5]:
        print()
        print(f"Source: {chunk['source']} | Page: {chunk['page']}")
        print(chunk["text"][:300])


if __name__ == "__main__":
    main()

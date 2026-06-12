"""Ingest institutional documents into vector database."""

from app.rag.chunker import TextChunker
from app.rag.document_loader import DocumentLoader
from app.rag.vector_store import VectorStore


def main() -> None:
    """Run document ingestion."""
    print("Pampa Live Messenger - Document Ingestion")
    print("----------------------------------------")

    loader = DocumentLoader(raw_path="data/raw")
    pages = loader.load()

    chunker = TextChunker(chunk_size=1200, chunk_overlap=250)
    chunks = chunker.split(pages)

    vector_store = VectorStore(
        persist_path="data/vector_db",
        collection_name="unipampa_documents",
    )

    vector_store.reset_collection()
    vector_store.add_chunks(chunks)

    print(f"Pages loaded: {len(pages)}")
    print(f"Chunks generated: {len(chunks)}")
    print("Vector database path: data/vector_db")
    print("Ingestion completed successfully.")


if __name__ == "__main__":
    main()

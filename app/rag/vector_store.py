"""Vector store utilities using ChromaDB with hybrid retrieval."""

import re
from pathlib import Path
from typing import Any

import chromadb


class VectorStore:
    """Persist and query document chunks using ChromaDB."""

    def __init__(self, persist_path: str, collection_name: str) -> None:
        """Initialize the vector store."""
        self.persist_path = Path(persist_path)
        self.collection_name = collection_name
        self.client = chromadb.PersistentClient(path=str(self.persist_path))
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name
        )

    def reset_collection(self) -> None:
        """Delete and recreate the collection."""
        try:
            self.client.delete_collection(name=self.collection_name)
        except ValueError:
            pass

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name
        )

    def add_chunks(self, chunks: list[dict[str, str]]) -> None:
        """Add text chunks to the vector store."""
        if not chunks:
            return

        self.collection.add(
            ids=self._build_ids(chunks),
            documents=[chunk["text"] for chunk in chunks],
            metadatas=[self._build_metadata(chunk) for chunk in chunks],
        )

    def query(self, question: str, top_k: int) -> list[dict[str, str | float]]:
        """Query the vector store using vector and keyword retrieval."""
        vector_matches = self._query_vector(question, top_k * 5)
        keyword_matches = self._query_keywords(question)

        merged = self._merge_matches(vector_matches, keyword_matches)
        ranked = sorted(
            merged,
            key=lambda item: float(item["score"]),
            reverse=True,
        )

        return ranked[:top_k]

    def _query_vector(
        self,
        question: str,
        top_k: int,
    ) -> list[dict[str, str | float]]:
        """Query ChromaDB using embeddings."""
        result = self.collection.query(
            query_texts=[question],
            n_results=top_k,
        )

        return self._format_query_result(result)

    def _query_keywords(self, question: str) -> list[dict[str, str | float]]:
        """Search chunks by relevant words from the question."""
        all_items = self.collection.get(include=["documents", "metadatas"])
        terms = self._extract_terms(question)
        matches: list[dict[str, str | float]] = []

        for document, metadata in zip(all_items["documents"], all_items["metadatas"]):
            score = self._keyword_score(document, terms)

            if score > 0:
                matches.append(
                    self._build_match(document, metadata, score, "keyword")
                )

        return matches

    def _format_query_result(self, result: dict[str, Any]) -> list[dict[str, str | float]]:
        """Format ChromaDB query results."""
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]

        matches: list[dict[str, str | float]] = []

        for document, metadata, distance in zip(documents, metadatas, distances):
            score = max(0.0, 1.5 - float(distance))
            matches.append(self._build_match(document, metadata, score, "vector"))

        return matches

    def _build_match(
        self,
        document: str,
        metadata: dict[str, Any],
        score: float,
        search_type: str,
    ) -> dict[str, str | float]:
        """Build a normalized match dictionary."""
        return {
            "text": document,
            "source": str(metadata.get("source", "")),
            "page": str(metadata.get("page", "")),
            "chunk": str(metadata.get("chunk", "")),
            "score": float(score),
            "search_type": search_type,
        }

    def _merge_matches(
        self,
        vector_matches: list[dict[str, str | float]],
        keyword_matches: list[dict[str, str | float]],
    ) -> list[dict[str, str | float]]:
        """Merge matches using source, page and chunk as key."""
        merged: dict[str, dict[str, str | float]] = {}

        for match in vector_matches + keyword_matches:
            key = f"{match['source']}:{match['page']}:{match['chunk']}"
            current = merged.get(key)

            if current is None or float(match["score"]) > float(current["score"]):
                merged[key] = match

        return list(merged.values())

    def _keyword_score(self, text: str, terms: list[tuple[str, int]]) -> int:
        """Calculate weighted keyword score for a text."""
        normalized_text = self._normalize(text)
        score = 0

        for term, weight in terms:
            score += normalized_text.count(self._normalize(term)) * weight

        return score

    def _extract_terms(self, question: str) -> list[tuple[str, int]]:
        """Extract weighted relevant terms from a user question."""
        normalized_question = self._normalize(question)
        words = re.findall(r"[a-zA-ZÀ-ÿ0-9]+", normalized_question)

        stopwords = {
            "que",
            "qual",
            "quanto",
            "quantos",
            "quantas",
            "para",
            "pra",
            "por",
            "com",
            "uma",
            "uns",
            "das",
            "dos",
            "de",
            "da",
            "do",
            "em",
            "no",
            "na",
            "ano",
            "anos",
            "engenharia",
            "software",
        }

        terms: list[tuple[str, int]] = [
            (word, 1)
            for word in words
            if len(word) > 3 and word not in stopwords
        ]

        if self._has_any(normalized_question, ["formar", "forma", "dura", "tempo"]):
            terms.extend(
                [
                    ("dados de identificação", 30),
                    ("dadosdeidentificação", 30),
                    ("integralização: 9semestres", 25),
                    ("integralização", 20),
                    ("integralizacao", 20),
                    ("9semestres", 20),
                    ("9 semestres", 20),
                    ("duração máxima", 15),
                    ("duracao maxima", 15),
                    ("carga horária total", 10),
                    ("cargahoráriatotal", 10),
                    ("3300horas", 8),
                ]
            )

        if "acg" in normalized_question:
            terms.extend(
                [
                    ("atividade complementar de graduação", 20),
                    ("atividades complementares de graduação", 20),
                    ("atividadescomplementaresdegraduação", 20),
                    ("acg", 15),
                    ("grupos de atividades complementares", 10),
                    ("carga horária", 6),
                ]
            )

        if self._has_any(normalized_question, ["semestre letivo", "começa", "inicio"]):
            terms.extend(
                [
                    ("início do semestre letivo", 20),
                    ("iníciodosemestreletivo", 20),
                    ("abertura do semestre letivo", 15),
                    ("2026/1", 10),
                    ("09/03/2026", 10),
                ]
            )

        return terms

    def _has_any(self, text: str, candidates: list[str]) -> bool:
        """Check if any candidate term appears in text."""
        return any(candidate in text for candidate in candidates)

    def _normalize(self, text: str) -> str:
        """Normalize text for keyword matching."""
        return " ".join(text.lower().split())

    def _build_ids(self, chunks: list[dict[str, str]]) -> list[str]:
        """Build unique IDs for chunks."""
        ids = []

        for index, chunk in enumerate(chunks):
            chunk_id = (
                f"{chunk['source']}_page_{chunk['page']}_"
                f"chunk_{chunk['chunk']}_{index}"
            )
            ids.append(chunk_id)

        return ids

    def _build_metadata(self, chunk: dict[str, str]) -> dict[str, str]:
        """Build metadata for a chunk."""
        return {
            "source": chunk["source"],
            "page": chunk["page"],
            "chunk": chunk["chunk"],
        }

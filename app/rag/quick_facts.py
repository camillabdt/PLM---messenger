"""Quick facts retrieval for frequent institutional questions."""

import json
import unicodedata
from dataclasses import dataclass
from pathlib import Path


@dataclass
class QuickFactAnswer:
    """Answer found in the quick facts base."""

    answer: str
    source: str


class QuickFacts:
    """Retrieve deterministic answers for frequent questions."""

    def __init__(self, facts_path: str = "data/processed/quick_facts.json") -> None:
        """Initialize quick facts."""
        self.facts_path = Path(facts_path)
        self.facts = self._load_facts()

    def find(self, contact: str, question: str) -> QuickFactAnswer | None:
        """Find a quick fact matching a contact and question."""
        normalized_contact = self._normalize(contact)
        normalized_question = self._normalize(question)

        best_fact = None
        best_score = 0

        for fact in self.facts:
            fact_contact = self._normalize(str(fact.get("contact", "")))

            if fact_contact != normalized_contact:
                continue

            if self._has_conflicting_period(fact, normalized_question):
                continue

            score = self._score_fact(fact, normalized_question)

            if score > best_score:
                best_fact = fact
                best_score = score

        if best_fact is None or best_score < 1:
            return None

        return QuickFactAnswer(
            answer=str(best_fact["answer"]),
            source=str(best_fact["source"]),
        )

    def _load_facts(self) -> list[dict[str, object]]:
        """Load quick facts from JSON."""
        if not self.facts_path.exists():
            return []

        with self.facts_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _score_fact(self, fact: dict[str, object], normalized_question: str) -> int:
        """Score a fact based on keyword overlap."""
        keywords = fact.get("keywords", [])
        score = 0

        if not isinstance(keywords, list):
            return 0

        for keyword in keywords:
            normalized_keyword = self._normalize(str(keyword))

            if normalized_keyword in normalized_question:
                score += self._keyword_weight(normalized_keyword)

        return score

    def _keyword_weight(self, keyword: str) -> int:
        """Give higher score to specific terms."""
        specific_terms = {
            "2026/1",
            "2026/2",
            "09/03/2026",
            "segundo semestre",
            "primeiro semestre",
            "carga horaria",
            "9 semestres",
            "3300 horas",
            "estagio obrigatorio",
        }

        if keyword in specific_terms:
            return 10

        if len(keyword) >= 12:
            return 4

        return 1

    def _has_conflicting_period(
        self,
        fact: dict[str, object],
        normalized_question: str,
    ) -> bool:
        """Avoid returning facts for the wrong academic period."""
        fact_text = self._normalize(
            " ".join(
                [
                    str(fact.get("id", "")),
                    str(fact.get("answer", "")),
                    str(fact.get("source", "")),
                    " ".join(str(item) for item in fact.get("keywords", [])),
                ]
            )
        )

        question_has_2026_1 = "2026/1" in normalized_question
        question_has_2026_2 = "2026/2" in normalized_question
        fact_has_2026_1 = "2026/1" in fact_text
        fact_has_2026_2 = "2026/2" in fact_text

        if question_has_2026_1 and fact_has_2026_2:
            return True

        if question_has_2026_2 and fact_has_2026_1:
            return True

        if "segundo semestre" in normalized_question and fact_has_2026_1:
            return True

        if "primeiro semestre" in normalized_question and fact_has_2026_2:
            return True

        return False

    def _normalize(self, text: str) -> str:
        """Normalize text for matching."""
        normalized = unicodedata.normalize("NFD", text)
        without_accents = "".join(
            char for char in normalized if unicodedata.category(char) != "Mn"
        )

        return " ".join(without_accents.lower().split())

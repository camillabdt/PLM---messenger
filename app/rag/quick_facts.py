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
    """Retrieve deterministic answers for frequent institutional questions."""

    def __init__(self, facts_path: str = "data/processed/quick_facts.json") -> None:
        self.facts_path = Path(facts_path)
        self.facts = self._load_facts()

    def find(self, contact: str, question: str) -> QuickFactAnswer | None:
        normalized_contact = self._normalize(contact)
        normalized_question = self._normalize(question)

        best_fact = None
        best_score = 0

        for fact in self.facts:
            fact_contact = self._normalize(str(fact.get("contact", "")))

            if fact_contact not in {normalized_contact, "geral"}:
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
        if not self.facts_path.exists():
            return []

        with self.facts_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def _score_fact(self, fact: dict[str, object], normalized_question: str) -> int:
        keywords = fact.get("keywords", [])

        if not isinstance(keywords, list):
            return 0

        score = 0

        for keyword in keywords:
            normalized_keyword = self._normalize(str(keyword))

            if normalized_keyword in normalized_question:
                score += self._keyword_weight(normalized_keyword)

        return score

    def _keyword_weight(self, keyword: str) -> int:
        exact_terms = {
            "2026/1",
            "2026/2",
            "09/03/2026",
            "18/07/2026",
            "17/08/2026",
            "19/12/2026",
            "20/07/2026",
            "15/08/2026",
            "3300 horas",
            "9 semestres",
            "18 semestres",
        }

        strong_terms = {
            "primeiro semestre",
            "segundo semestre",
            "semestre letivo",
            "inicio do semestre",
            "inicio das aulas",
            "comeca o semestre",
            "comeca as aulas",
            "quando comeca",
            "quando começa",
            "duracao minima",
            "carga horaria",
        }

        if keyword in exact_terms:
            return 30

        if keyword in strong_terms:
            return 10

        if len(keyword) >= 12:
            return 4

        return 1

    def _has_conflicting_period(
        self,
        fact: dict[str, object],
        normalized_question: str,
    ) -> bool:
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
        normalized = unicodedata.normalize("NFD", text)
        without_accents = "".join(
            char for char in normalized if unicodedata.category(char) != "Mn"
        )

        return " ".join(without_accents.lower().split())

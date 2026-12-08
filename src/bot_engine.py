"""Core rule-based intent matching engine backed by a JSON dataset."""

from dataclasses import dataclass
import json
from pathlib import Path

from src.text_utils import normalize_text, tokenize


@dataclass(frozen=True)
class BotReply:
    """Structured response returned by the chatbot."""

    tag: str
    response: str
    score: int


class FAQChatbot:
    """Matches user queries against patterns and keywords in a JSON FAQ file."""

    def __init__(self, dataset_path: str | Path) -> None:
        self.dataset_path = Path(dataset_path)
        self.bot_name: str = "StudyBot"
        self.intents: list[dict] = []
        self.fallback_responses: list[str] = [
            "Sorry, I could not find an answer for that."
        ]
        self._load_dataset()

    def _load_dataset(self) -> None:
        """Load and validate the FAQ dataset from JSON."""
        if not self.dataset_path.exists():
            raise FileNotFoundError(f"Dataset not found: {self.dataset_path}")

        with self.dataset_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict) or not isinstance(data.get("intents"), list):
            raise ValueError("Dataset must be a JSON object containing an 'intents' list.")

        self.bot_name = str(data.get("bot_name", "StudyBot"))
        self.intents = data["intents"]

        loaded_fallbacks = data.get("fallback_responses")
        if isinstance(loaded_fallbacks, list) and loaded_fallbacks:
            self.fallback_responses = [str(item) for item in loaded_fallbacks]

    def list_topics(self) -> list[str]:
        """Return available intent tags excluding greetings and goodbyes."""
        excluded = {"greeting", "goodbye"}
        return [
            str(intent.get("tag", ""))
            for intent in self.intents
            if intent.get("tag") and intent.get("tag") not in excluded
        ]

    def _score_intent(self, intent: dict, normalized_query: str, query_tokens: set[str]) -> int:
        """Compute a rule-based match score for a single intent."""
        score = 0

        patterns = intent.get("patterns", [])
        for pattern in patterns:
            norm_pattern = normalize_text(str(pattern))
            if not norm_pattern:
                continue
            if normalized_query == norm_pattern:
                score += 10
            elif norm_pattern in normalized_query or normalized_query in norm_pattern:
                score += 5

        keywords = intent.get("keywords", [])
        keyword_set = {normalize_text(str(kw)) for kw in keywords if normalize_text(str(kw))}
        overlap = query_tokens.intersection(keyword_set)
        score += len(overlap) * 2

        return score

    def reply(self, user_message: str) -> BotReply:
        """Return the best matching reply for a user message."""
        normalized_query = normalize_text(user_message)
        query_tokens = set(tokenize(user_message, remove_stop_words=True))

        if not normalized_query:
            return BotReply(
                tag="empty_input",
                response="Please type a question or enter 'help' to see available topics.",
                score=0,
            )

        best_tag = "fallback"
        best_score = 0
        best_responses: list[str] = self.fallback_responses

        for intent in self.intents:
            score = self._score_intent(intent, normalized_query, query_tokens)
            responses = intent.get("responses", [])
            if score > best_score and responses:
                best_score = score
                best_tag = str(intent.get("tag", "unknown"))
                best_responses = [str(r) for r in responses]

        # Require a minimum score of 2 (at least one keyword match) to avoid false hits
        if best_score < 2:
            index = len(normalized_query) % len(self.fallback_responses)
            return BotReply(
                tag="fallback",
                response=self.fallback_responses[index],
                score=0,
            )

        response_index = len(normalized_query) % len(best_responses)
        return BotReply(
            tag=best_tag,
            response=best_responses[response_index],
            score=best_score,
        )
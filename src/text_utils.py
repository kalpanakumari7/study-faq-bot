"""Text normalization and tokenization helpers for rule-based matching."""

import re
import string

STOP_WORDS: set[str] = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "how",
    "i",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "to",
    "what",
    "when",
    "where",
    "with",
}

_PUNCT_TABLE = str.maketrans("", "", string.punctuation)


def normalize_text(text: str) -> str:
    """Lowercase text, strip punctuation, and collapse extra whitespace."""
    cleaned = text.lower().translate(_PUNCT_TABLE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def tokenize(text: str, remove_stop_words: bool = True) -> list[str]:
    """Split normalized text into tokens, optionally filtering stop words."""
    normalized = normalize_text(text)
    if not normalized:
        return []
    tokens = normalized.split(" ")
    if remove_stop_words:
        tokens = [token for token in tokens if token not in STOP_WORDS]
    return tokens
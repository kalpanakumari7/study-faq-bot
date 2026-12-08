"""Unit tests for the rule-based FAQ chatbot."""

from pathlib import Path
import unittest

from src.bot_engine import FAQChatbot
from src.text_utils import normalize_text, tokenize

DATASET_PATH = Path(__file__).resolve().parent.parent / "data" / "faq_dataset.json"


class TestFAQChatbot(unittest.TestCase):
    """Test cases covering text normalization, intent scoring, and edge cases."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.bot = FAQChatbot(DATASET_PATH)

    def test_normalize_and_tokenize(self) -> None:
        self.assertEqual(normalize_text("  What is   Python?!  "), "what is python")
        self.assertEqual(tokenize("What is in the Python syllabus?"), ["python", "syllabus"])

    def test_syllabus_intent_match(self) -> None:
        reply = self.bot.reply("Can you show me the Python syllabus?")
        self.assertEqual(reply.tag, "syllabus_python")
        self.assertGreater(reply.score, 0)

    def test_attendance_intent_match(self) -> None:
        reply = self.bot.reply("What is the minimum attendance required?")
        self.assertEqual(reply.tag, "attendance_rule")

    def test_unknown_query_returns_fallback(self) -> None:
        reply = self.bot.reply("quantum teleportation recipe xyz")
        self.assertEqual(reply.tag, "fallback")
        self.assertEqual(reply.score, 0)

    def test_empty_input_handled(self) -> None:
        reply = self.bot.reply("   ")
        self.assertEqual(reply.tag, "empty_input")


if __name__ == "__main__":
    unittest.main()
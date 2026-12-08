"""Entry point for running the Rule-Based Study & FAQ Chatbot in VS Code."""

from pathlib import Path
import sys

from src.bot_engine import FAQChatbot

DEFAULT_DATASET = Path(__file__).resolve().parent / "data" / "faq_dataset.json"


def run_cli(dataset_path: Path = DEFAULT_DATASET) -> None:
    """Start an interactive terminal session with the FAQ chatbot."""
    try:
        bot = FAQChatbot(dataset_path)
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print(f"Startup error: {exc}", file=sys.stderr)
        sys.exit(1)

    print(f"=== {bot.bot_name} ===")
    print("Type 'help' for topics or 'exit' to quit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nBot: Goodbye!")
            break

        if not user_input:
            print("Bot: Please enter a question or type 'help'.")
            continue

        lower_cmd = user_input.lower()
        if lower_cmd in {"exit", "quit"}:
            print("Bot: Good luck with your studies! Goodbye.")
            break

        if lower_cmd == "help":
            topics = ", ".join(bot.list_topics())
            print(f"Bot: Available topics -> {topics}")
            continue

        result = bot.reply(user_input)
        print(f"Bot [{result.tag}]: {result.response}")


if __name__ == "__main__":
    import json

    run_cli()
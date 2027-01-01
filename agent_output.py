"""Print an agent's answer and fail the run if the answer is incomplete."""

import re
import sys


def print_answer(title, result):
    # Some models include their working notes in <thinking> tags.
    text = re.sub(r"<thinking>.*?</thinking>\s*", "", str(result), flags=re.DOTALL)

    print(f"\n===== {title} =====\n")
    print(text.strip())

    if result.stop_reason != "end_turn":
        print(f"Incomplete answer. The model stopped with: {result.stop_reason}",
              file=sys.stderr)
        sys.exit(1)

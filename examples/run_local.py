from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from nexa.mcp.tools import ask_data


def main() -> None:
    examples = [
        "Show me traffic by month for Purina UK",
        "Can you help me understand this meeting agenda?",
    ]
    for question in examples:
        print(f"\nQuestion: {question}")
        print(json.dumps(ask_data(question), indent=2))


if __name__ == "__main__":
    main()


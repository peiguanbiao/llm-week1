"""LLM CLI: ask / chat / json."""

import sys

from ask import main as ask_main
from chat import main as chat_main
from json_qa import main as json_main

USAGE = """用法：
  python llm_cli.py ask "你的问题"
  python llm_cli.py chat
  python llm_cli.py json "<资料1>... 问题：..."
"""


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in ("ask", "chat", "json"):
        print(USAGE)
        return 2

    mode = sys.argv[1]
    sys.argv = [sys.argv[0]] + sys.argv[2:]

    if mode == "ask":
        return ask_main()
    if mode == "chat":
        return chat_main()
    return json_main()


if __name__ == "__main__":
    raise SystemExit(main())
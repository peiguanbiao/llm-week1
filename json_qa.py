"""Week 1 Monday: minimal, OpenAI-compatible command-line model call."""

from __future__ import annotations
from pydantic import BaseModel, ValidationError
import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, AuthenticationError, OpenAI


DEFAULT_PROMPT = "请用一句中文说明：大模型 API 已经成功连通。"
PLACEHOLDER_KEYS = {"", "replace-with-your-api-key", "your-api-key", "sk-xxx"}
class Answer(BaseModel):
    answer: str
    citations: list[str]
    uncertain: bool
    reason: str

def load_config() -> tuple[str, str, str]:
    """Load local .env values without printing secrets."""
    load_dotenv(Path(__file__).with_name(".env"))

    api_key = os.getenv("LLM_API_KEY", "").strip()
    base_url = os.getenv("LLM_BASE_URL", "").strip() or "https://api.deepseek.com"
    model = os.getenv("LLM_MODEL", "").strip() or "deepseek-flash"
    return api_key, base_url, model


def validate_config(api_key: str) -> list[str]:
    problems: list[str] = []
    if api_key.lower() in PLACEHOLDER_KEYS:
        problems.append("LLM_API_KEY 尚未填写，请编辑 .env 后重试。")
    return problems


def check_config(api_key: str, base_url: str, model: str) -> int:
    problems = validate_config(api_key)
    print(f"API Key: {'已配置' if not problems else '未配置'}")
    print(f"Base URL: {base_url}")
    print(f"Model: {model}")
    print("本地 .env: 已加载")

    if problems:
        for problem in problems:
            print(f"配置错误: {problem}")
        return 2

    print("配置检查通过。注意：此命令不会验证 Key 是否有效或是否有模型权限。")
    return 0


def ask(api_key, base_url, model, messages):
    client = OpenAI(
        api_key=api_key,
        base_url=base_url,
        timeout=60.0,
        max_retries=2,
    )
    response = client.chat.completions.create(
        model=model,
        temperature=0,
        messages=messages,
        response_format={"type": "json_object"},
    )
    content = (response.choices[0].message.content or "").strip()
    if not content:
        raise RuntimeError("模型返回了空内容，请检查模型名称和供应商兼容性。")
    return content, response.usage


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="llm-week1",
        description="第 1 周最小模型调用工具（OpenAI 兼容 API）。",
    )
    parser.add_argument("question", help="你的问题")
    parser.add_argument("--model", default=None, help="临时覆盖 .env 中的 LLM_MODEL")
    parser.add_argument(
        "--check-config",
        action="store_true",
        help="只检查本地配置，不发起网络请求",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    api_key, base_url, configured_model = load_config()
    model = (args.model or configured_model).strip()

    if args.check_config:
        return check_config(api_key, base_url, model)

    problems = validate_config(api_key)
    if problems:
        for problem in problems:
            print(f"[配置错误] {problem}", file=sys.stderr)
        print("请先编辑同目录下的 .env，然后运行：python hello_llm.py", file=sys.stderr)
        return 2

    print(f"正在调用模型：{model}")
    system_prompt = (Path(__file__).parent / "prompts" / "finance_qa_json_system.txt").read_text(encoding="utf-8")
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.question},
    ]
    try:
       answer, usage = ask(api_key, base_url, model, messages)
    except AuthenticationError:
        print("[认证失败] 请检查 LLM_API_KEY 是否正确、是否过期。", file=sys.stderr)
        return 3
    except APIConnectionError:
        print("[连接失败] 请检查 Base URL、网络、代理或防火墙。", file=sys.stderr)
        return 4
    except APIStatusError as exc:
        print(
            f"[API 错误] HTTP {exc.status_code}。请检查模型名、权限、余额或限流。",
            file=sys.stderr,
        )
        return 5
    except Exception as exc:  # Friendly errors for week one; never print secrets.
        print(f"[调用失败] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    for attempt in range(3):
        try:
            result = Answer.model_validate_json(answer)
            break
        except ValidationError as exc:
            print(f"[第 {attempt + 1} 次 JSON 校验失败]")
            print(exc)
            if attempt == 2:
                print("连续 3 次校验失败，已放弃。")
                return 1

            messages.append({"role": "assistant", "content": answer})
            messages.append({
                "role": "user",
                "content": (
                    f"你刚才返回的内容没有通过 JSON 校验：{exc}。"
                    "请重新只输出一个合法 JSON 对象，必须包含 answer、citations、uncertain、reason 四个字段，不要输出其它文字。"
                ),
            })
            answer, usage = ask(api_key, base_url, model, messages)

    print("\nPydantic 校验通过：")
    print("answer =", result.answer)
    print("citations =", result.citations)
    print("uncertain =", result.uncertain)
    print("reason =", result.reason)
    print("\n模型回复：")
    print(answer)
    if usage is not None:
        print("\nToken 用量：")
        print(f"  prompt_tokens: {usage.prompt_tokens}")
        print(f"  completion_tokens: {usage.completion_tokens}")
        print(f"  total_tokens: {usage.total_tokens}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

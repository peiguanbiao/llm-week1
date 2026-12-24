import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
EVAL_DIR = ROOT / "eval"

data = json.loads((EVAL_DIR / "questions.json").read_text(encoding="utf-8"))
material_text = "\n".join(f"【{k}】{v}" for k, v in data["materials"].items())

env = os.environ.copy()
env["PYTHONIOENCODING"] = "utf-8"

results = []

for q in data["questions"]:
    prompt = material_text + "\n问题：" + q["question"]
    print("运行", q["id"], q["question"])

    p = subprocess.run(
        [sys.executable, str(ROOT / "json_qa.py"), prompt],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )

    parsed = None
    error = None
    if "模型回复：" in p.stdout:
        block = p.stdout.split("模型回复：", 1)[1].split("Token 用量")[0].strip()
        try:
            parsed = json.loads(block)
        except Exception as exc:
            error = str(exc)

    record = {
        "id": q["id"],
        "type": q["type"],
        "question": q["question"],
        "should_uncertain": q["should_uncertain"],
        "returncode": p.returncode,
        "json_valid": parsed is not None,
        "result": parsed,
        "error": error,
    }
    results.append(record)

    if parsed:
        print("  -> uncertain =", parsed.get("uncertain"), "citations =", parsed.get("citations"))
    else:
        print("  -> 失败 returncode =", p.returncode)
        print(p.stderr[-500:])

out = EVAL_DIR / "results.json"
out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

valid = sum(1 for r in results if r["json_valid"])
print(f"\n完成：{valid}/{len(results)} 条返回合法 JSON")
print("结果已保存到", out)
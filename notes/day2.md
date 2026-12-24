# 第 1 周 · 周三（Day 2）笔记

> 日期：2026-12-23（周三）开始，2026-12-24（周四上午）完成收尾  
> 主题：Python 速成 + 管好代码  
> 计划用时：1.5h

## 一、今天完成的内容

- [x] 复制 `hello_llm.py` 为 `ask.py`，保留原文件
- [x] 用 `argparse` 把 `--prompt` 改为位置参数：`python ask.py "你的问题"`
- [x] 把 `main()` 里的 `args.prompt` 改为 `args.question`
- [x] 把 `ask_model(api_key, base_url, model, prompt)` 重构为 `ask(api_key, base_url, model, messages)`：由 `main()` 组装 `messages`，`ask()` 只负责发送
- [x] 临时加入调试打印，观察到 `response.choices[0]` 的结构，并生成了 `response_debug.json`
- [x] 做了三个错误实验：Key 写错、模型名写错、连接失败（用不存在的本地地址模拟断网）
- [x] 完成后恢复环境变量，正常调用成功

## 二、`argparse` 的改动

改动前：

```python
parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="发送给模型的问题")
```

改动后：

```python
parser.add_argument("question", help="你的问题")
```

调用方式变成：

```powershell
.\.venv\Scripts\python.exe ask.py "财政集中支付是什么"
```

## 三、`messages` 现在由 `main()` 组装

```python
messages = [
    {"role": "system", "content": "你是一个简洁、诚实的助手。请直接回答用户问题。"},
    {"role": "user", "content": args.question},
]
answer, usage = ask(api_key, base_url, model, messages)
```

`ask()` 内部只保留：

```python
response = client.chat.completions.create(
    model=model,
    temperature=0,
    messages=messages,
)
```

## 四、看懂返回对象（`response_debug.json`）

本次“只回复：OK”的返回结构：

- `choices[0].message.role` = `assistant` —— 这条消息是模型回答
- `choices[0].message.content` = 文本 `"OK"`（长度 2）
- `choices[0].finish_reason` = `stop` —— 正常说完；若是 `length` 则说明被最大输出长度截断
- `usage.prompt_tokens` = 48
- `usage.completion_tokens` = 2
- `usage.total_tokens` = 50

`response_debug.json` 顶层有 `id`、`choices`、`model`、`object`、`usage` 等；`message` 里还有 `reasoning_content`、`tool_calls` 等字段（这次为空）。

## 五、三个错误实验

| 实验 | 终端现象 | 程序捕获的异常 | 退出码 |
|---|---|---|---|
| `$env:LLM_API_KEY="sk-wrong-key"` | `[认证失败] 请检查 LLM_API_KEY 是否正确、是否过期。` | `AuthenticationError` | 3 |
| `$env:LLM_BASE_URL="http://127.0.0.1:9"` | `[连接失败] 请检查 Base URL、网络、代理或防火墙。` | `APIConnectionError` | 4 |
| `--model not-a-real-model` | `[API 错误] HTTP 400。请检查模型名、权限、余额或限流。` | `APIStatusError` | 5 |

补充：

- 本地配置错误（如 Key 未填写）在调用模型之前就返回 2
- 其它未专门预测的异常会落入 `except Exception`，打印 `[调用失败]` 并返回 1
- 实验用 `$env:` 临时环境变量覆盖，做完立即 `Remove-Item Env:...` 清除，不改 `.env`

## 六、token 数字

- 第一次位置参数调用 `ask.py "财政集中支付是什么"`：48 + 311 = 359
- 重构后相同问题：48 + 344 = 392（输入相同，输出长度仍会变化）
- `只回复：OK`：48 + 2 = 50
- 输入长度从 58 降到 48，是因为问题文本变短了

## 七、待清理（学习完成后）

- [x] 删除 `ask.py` 里临时加的调试打印（`r = response.choices[0]` 那几行）
- [x] 删除 `response_debug.json`（2026-12-24 已清理，清理后再次运行成功，50 tokens）

## 八、下一步

周五（Day 3）：流式输出 + 多轮对话 + 异常处理 → 写 `chat.py`。

# 第 1 周 · 周五（Day 3）笔记

> 日期：2026-12-24（周四，提前完成）  
> 主题：流式输出 + 多轮对话 + 异常处理  
> 计划用时：1.5h

## 一、完成内容

- [x] 复制 `ask.py` 为 `chat.py`，保留 `ask.py` 原文件
- [x] 把单次请求改成 `stream=True`，逐块打印 `chunk.choices[0].delta.content`
- [x] 修复答案重复打印：`ask()` 已边收边打，`main()` 不再打印完整 `answer`
- [x] 改为 `while True` 交互循环：`input("\n你：")`，输入 `exit` 退出
- [x] 每轮把 `user` 的问题追加到 `messages`，再把模型的 `assistant` 回答追加回去
- [x] 3 轮多轮对话验证通过：模型记住了名字「裴观标」并复述了前两轮问题
- [x] 增加超时、429 限流、认证失败等专用异常提示，并确认异常子类排在父类前
- [x] 用错误的 `LLM_API_KEY` 实测：显示 `[认证失败]` 后正常回到 PowerShell，不裸崩
- [x] 清除临时环境变量后恢复正常对话并 `exit` 退出

## 二、流式输出的核心

```python
stream = client.chat.completions.create(
    model=model,
    temperature=0,
    messages=messages,
    stream=True,
)
parts = []
for chunk in stream:
    delta = chunk.choices[0].delta.content
    if delta:
        print(delta, end="", flush=True)
        parts.append(delta)
print()
return "".join(parts), None
```

要点：
- `stream=True`：返回可迭代的 `Stream`，不再一次性拿到完整 `response`
- `delta.content` 可能为 `None`，所以先 `if delta:`
- `print(delta, end="", flush=True)`：不换行、立刻刷新
- `parts` 收齐完整文本，供调用方 `messages.append({"role": "assistant", "content": answer})`

## 三、多轮对话的核心

```python
messages = [
    {"role": "system", "content": "你是一个简洁、诚实的助手。请直接回答用户问题。"},
]
while True:
    question = input("\n你：").strip()
    if question.lower() == "exit":
        break
    messages.append({"role": "user", "content": question})
    answer, usage = ask(api_key, base_url, model, messages)
    messages.append({"role": "assistant", "content": answer})
```

实测：

```text
你：我叫裴观标，请记住我的名字。
模型：好的，裴观标，我记住了。……
你：我叫什么名字？
模型：你叫裴观标。
你：我刚才都问了什么？
模型：你刚才依次说了这些：1. “我叫裴观标，请记住我的名字。” ……
你：exit
```

说明：**API 本身无状态，模型之所以能记得上文，是因为每轮都把之前的 `user` 和 `assistant` 消息一起放回了 `messages`。**

## 四、异常处理

导入：`APIConnectionError`、`APIStatusError`、`APITimeoutError`、`AuthenticationError`、`OpenAI`、`RateLimitError`

`OpenAI(... timeout=60.0, max_retries=2)`：SDK 对超时、连接错误、429 等自动重试 2 次。

`except` 顺序（必须从具体到宽泛）：

1. `AuthenticationError` → `[认证失败] ...`（本次实测通过）
2. `RateLimitError` → `[限流 429] ...`
3. `APITimeoutError` → `[请求超时] ...`
4. `APIConnectionError` → `[连接失败] ...`
5. `APIStatusError as exc` → `[API 错误] HTTP {status_code} ...`
6. `Exception as exc` → `[调用失败] {异常类型}: {信息}`（最后兜底）

## 五、踩坑记录

- `messages = [` 多了 4 个空格 → `IndentationError`；要和 `main()` 内其它语句对齐
- 在 PowerShell 的 `PS ...>` 提示符下输入中文是给 PowerShell 的命令；只有看到 `你：` 才是在和聊天程序对话
- `ask()` 已经逐块打印，`main()` 又 `print(answer)` 会重复两遍，必须删掉旧的打印块
- 新加的 `from openai import (...)` 不能放在模块注释 / `from __future__ import annotations` 之前，否则 `SyntaxError`
- `RateLimitError`、`APITimeoutError` 不能放在 `Exception` 后面：子类异常必须排在父类前面，否则永远轮不到专用处理

## 六、当前结果

- `chat.py` 编译通过
- 正常对话成功，回答流式逐段出现一次
- 3 轮上下文记忆测试通过
- Key 错误测试返回 `[认证失败]` 并退出程序，无 traceback
- 流式版目前不打印 token 用量（`usage=None`），如需要可后续用 `stream_options={"include_usage": True}` 获取

## 七、下一步

周六 Day 4：提示词 + 结构化 JSON 输出 + 评测（本周重头）。

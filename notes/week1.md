# 第 1 周学习复盘

> 时间：2026-12-21 ～ 2026-12-24（提前完成第 1 周）
> 方向：Java 后端转大模型应用工程

## 一、本周交付

- 仓库：<https://github.com/peiguanbiao/llm-week1>
- `hello_llm.py`：最小可运行脚本——读 `.env`、调用模型、打印回答和 token 用量。
- `ask.py`：**单轮**问答，用 argparse 接收一个位置参数；有参数校验、token 统计和异常处理。
- `chat.py`：`stream=True` 流式输出；`while` 循环多轮对话；每轮把 `user` 和 `assistant` 消息追加到 `messages`；输入 `exit` 退出；超时、429、Key 错误有可读提示并有限重试。
- `json_qa.py`：要求模型按 `answer / citations / uncertain / reason` 四个字段返回 JSON；Pydantic 校验，失败时把校验错误发回模型，最多重试 2 次（总共最多尝试 3 次）。
- `run_eval.py` + `eval/questions.json`：10 道评测题，5 道资料里能答、5 道资料里没有答案；运行结果保存在 `eval/results.json`。
- `llm_cli.py`：统一入口，根据第一个参数 `ask / chat / json` 调用对应模块的 `main()`，不是把文档合在一起。
- `prompts/`：普通问答和 JSON 问答两套 system prompt。
- `notes/day1.md`～`day4.md`、本复盘：学习记录。

## 二、我现在能用自己的话讲清楚的概念

### 1. token
token 是模型处理文本和计费的计量单位，不完全等于字或词。输入和输出都计 token，中英文切分方式不一样。调用返回的 `usage` 里能看到 `prompt_tokens`、`completion_tokens`、`total_tokens`。

### 2. messages 与多轮“记忆”
模型 API 本身是无状态的，它不会自动记得上一轮。是我在客户端维护一个 `messages` 列表：每一轮把 `system` 规则、历史的 `user` 问题、历史的 `assistant` 回答和新问题一起发过去，模型才能根据上文回答。

- 只追加 user 还不够，**上一轮 assistant 的回答也要追加回去**，否则下一轮模型可能不认自己刚才说过什么。
- `input()` 的提示符是 `你：`；只有在程序启动后、看到这个提示符时输入的文字，才是给聊天程序的。

### 3. temperature
temperature 控制采样随机性，不是“正确率开关”。0 更稳定、保守，但不保证每次都一样、也不保证一定正确；1 更多样。我的实验里，temperature=0 的 3 次输出也不一样，所以“0 就是完全固定答案”不准确。

### 4. 流式输出
`stream=True` 后，模型是一小段一小段返回的。用 `for chunk in stream` 读取 `chunk.choices[0].delta.content`，有内容就立刻 `print(..., end="", flush=True)`，同时用列表收起来，最后 `"".join(parts)` 得到完整回答。作用是让用户不用干等，改善体验，并不改变回答本身。

### 5. Prompt 的规则
system prompt 是给模型的规则说明书，要说清：角色、只能依据哪些资料、结论必须引用什么格式、不确定时怎么拒答、输出格式是什么。模型**看不到本地路径**，资料原文必须放进 `messages`；不能写“资料不足就自己去查询最新政策”。

### 6. JSON mode + Pydantic + 重试
这三层分工不同：

- JSON mode（`response_format={"type":"json_object"}`）：保证返回的是**合法 JSON 语法**。
- Pydantic 的 `Answer` 模型：检查字段是否齐全、类型是否正确，例如 `citations` 是否为字符串数组、`uncertain` 是否为布尔值。
- 重试：如果校验失败，把模型刚才不合格的输出和 `ValidationError` 文本一起追加回 messages，让模型改正，最多重试 2 次。

做过一个实验：故意删掉第一次 JSON 最后一个 `}` → 第 1 次校验报 `json_invalid` → 模型收到错误后第二次返回合法 JSON。显式重试发生在 `json_qa.py`，`run_eval.py` 只是批量跑题和记录结果。

### 7. 评测集
不是“定义一些文案来测评”，而是准备有明确预期行为的题：

- `answerable`：资料里有答案，应该正常作答并给出引用；
- `unanswerable`：资料里没有答案，应该返回 `uncertain=true`、`citations=[]`、回答“根据现有资料无法回答”。

如果只放能答的题，模型“什么都敢编”也可能看起来全对；放不能答的题才能测出幻觉/拒答。本次还发现一个轻微问题：Q09 的 `reason` 举了资料中没有的例子，说明“reason 也不能拿资料外知识补充”。

### 8. 对网页版 AI 的认识
豆包、千问等网页版不只是“把 API 可视化”。它在模型 API 外面还有产品层：会话保存、系统提示词、长上下文管理、联网/RAG、安全过滤、UI 等。网页版比我们的命令行工具多的不只是“记忆更强”。

## 三、我遇到的问题和解决

### 1. GitHub 新建仓库报错
- 现象：网页显示 `Something went wrong!`，名字检查也卡在 `Checking availability...`。
- 原因：GitHub 网页创建仓库时的临时故障/页面状态问题，**不是 Git 无法创建本地目录**。
- 解决：刷新/重试后在 GitHub 网页创建成功；用 GitHub API 确认仓库存在，然后本地 `git remote add origin`、`git push -u origin main`。
- 另外：公开前把提交作者邮箱从工作邮箱改成了已绑定 GitHub 的 `1139153949@qq.com`，避免公开工作邮箱。

### 2. 代码报错：缩进和位置
- `messages = [` 多了 4 个空格 → `IndentationError: unexpected indent`。函数体内的语句要同样缩进，`messages` 要和上面的 `print` 对齐。
- 把 Pydantic 校验块插到了 `ask()` 之前（`answer` 还不存在）→ 代码顺序错误，必须“先 `answer, usage = ask(...)` → 再校验 `answer` → 最后打印”。
- 新 import 插到了文件最顶部 → `SyntaxError: from __future__ imports must occur at the beginning of the file`。`from __future__ import annotations` 必须在其它 import 之前。

### 3. 异常顺序
`RateLimitError` 是 `APIStatusError` 的子类，`APITimeoutError` 是 `APIConnectionError` 的子类。一开始把它们放到 `except Exception` 后面，永远不会执行。正确顺序是从具体到宽泛：

`AuthenticationError` → `RateLimitError` → `APITimeoutError` → `APIConnectionError` → `APIStatusError` → `Exception`

### 4. PowerShell 引号问题
用双引号传长文本时，资料里的中文弯引号 `“4.3.1公共信息要素”` 被 PowerShell 当成引号，参数被截断，`argparse` 报 `unrecognized arguments`。改用 here-string 最稳：

```powershell
$q = @'
长文本……
'@
.\.venv\Scripts\python.exe json_qa.py $q
```

### 5. 重复打印与环境变量
- `ask()` 已经边收边 `print(delta)`，`main()` 末尾又 `print(answer)`，所以答案出现两遍；删掉 `main()` 里的旧打印块即可。
- 测试错误 Key 时设置了 `$env:LLM_API_KEY="sk-wrong-key"`，测试完要 `Remove-Item Env:LLM_API_KEY`；否则当前终端后续调用都还是认证失败。

## 四、本周数据

- 10 题评测：合法 JSON **10/10**；应作答 **5/5** 正确；应拒答 **5/5** 全部拒答。
- 评测局限：只有 `资料1` 一个来源，不能证明多来源时能选对引用；题也比较容易。
- 本周学习脚本调用（仅自己的 `.env` Key，不含 DSH 对话工具本身）：约 **39 次成功调用、12,167 tokens**。
  - 有明确 usage 的 21 次：5,977 tokens，按官方价直接计算约 ¥0.0260。
  - 8 次流式 chat 调用和 10 次 eval 调用没有记录 usage，按文本长度估算约 6,190 tokens。
  - DeepSeek Flash 高峰价：输入缓存未命中 ¥2/百万 tokens、输出 ¥8/百万 tokens；空闲时段半价。本周估算 **约 ¥0.05（不到 1 毛钱）**。实际以 DeepSeek 平台用量页为准。
- 最大收获：模型 API 只是能力底座；一个可用的应用还需要上下文管理、提示词约束、结构化输出校验、错误重试和评测来保证可靠。**模型负责生成，程序负责约束和验收。**

## 五、学习反思 / 还不太熟的地方

1. 本周多数时候是照着详细步骤做，遇到报错后通过修改和结果理解了“为什么”。但脱离步骤独立从零写，还不够熟；下周要**先自己写一版再对照**。
2. 需要继续练的地方：
   - 不看笔记，自己重新解释 `messages`、`temperature`、`Pydantic`、评测集分别解决什么问题；
   - 多来源引用：如何让 `citations` 指向正确的 `资料1/2/3`；
   - Function Calling 的调用循环和工具失败处理；
   - FastAPI 的 SSE 流式接口与本周 `stream=True` 的区别；
   - 不要只会用 AI 生成的步骤，下一步要能自己看报错、定位和改代码。

## 六、下周目标

第 2 周主题：**工具调用 + 服务化**，交付一个带 1 个工具（计算器/日期）的小服务。

1. 学懂 Function Calling：能说明模型返回 `tool_calls` 后，程序如何执行工具、把结果回传、让模型给最终回答；自己手写一遍工具调用循环。
2. 用 FastAPI 写一个 `/chat` 接口，支持 SSE 流式输出；用 curl/浏览器验证。
3. 跑通 Spring AI 或 LangChain4j 的入门示例，并与 Python 版做对比。

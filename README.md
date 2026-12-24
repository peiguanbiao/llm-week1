# llm-week1 — 第 1 周 LLM 命令行工具

第 1 周学习产出：从 0 到 1 跑通 OpenAI 兼容的大模型 API，并实现一个支持「单轮问答 / 多轮流式对话 / 结构化 JSON」的命令行工具。

## 功能

- `ask`：单轮命令行问答，打印回答和 token 用量
- `chat`：多轮流式对话，保留上下文，输入 `exit` 退出
- `json`：基于给定资料回答，返回 Pydantic 校验过的 JSON
- `run_eval.py`：运行 10 道评测题并保存结果

## 目录结构

```text
llm-week1/
├─ llm_cli.py            # 统一入口：ask / chat / json
├─ hello_llm.py          # Day 1：最小 API 调用
├─ ask.py                # Day 2：argparse 单轮问答 + 错误处理
├─ chat.py               # Day 3：流式 + 多轮 + 异常处理
├─ json_qa.py            # Day 4：JSON mode + Pydantic 校验 + 重试
├─ run_eval.py           # 运行评测集
├─ prompts/
│  ├─ finance_qa_system.txt
│  └─ finance_qa_json_system.txt
├─ eval/
│  ├─ questions.json     # 10 道题：5 可答 / 5 应拒答
│  └─ results.json       # 评测结果
├─ notes/                # Day 1～4 笔记 + week1.md 周复盘
├─ requirements.txt
├─ .env.example          # 只提交它，不提交 .env
└─ .gitignore
```

## 环境

- Python 3.14
- 依赖见 `requirements.txt`

## 安装

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 配置

复制 `.env.example` 为 `.env`，填入自己的配置：

```dotenv
LLM_API_KEY=replace-with-your-api-key
LLM_BASE_URL=https://api.deepseek.com
LLM_MODEL=deepseek-flash
```

> 不要把 `.env` 提交到 Git，也不要把真实 Key 发到聊天里。

## 用法

```powershell
# 查看用法
.\.venv\Scripts\python.exe llm_cli.py

# 单轮问答
.\.venv\Scripts\python.exe llm_cli.py ask "什么是 RAG？"

# 多轮流式对话，输入 exit 退出
.\.venv\Scripts\python.exe llm_cli.py chat

# 结构化 JSON 问答（把资料和问题作为一条参数）
$q = "【资料1】数据库表要素是对4.2节数据库表字段进行整理、去重形成的库表要素…… 问题：什么是数据库表要素？"
.\.venv\Scripts\python.exe llm_cli.py json $q

# 运行 10 题评测
.\.venv\Scripts\python.exe run_eval.py
```

## 输出示例

`ask`：

```text
模型回复：
大模型 API 已成功连通。

Token 用量：
  prompt_tokens: 58
  completion_tokens: 9
  total_tokens: 67
```

`json`：

```json
{
  "answer": "数据库表要素是对4.2节数据库表字段进行整理、去重形成的库表要素，并从值域、要素说明、参考来源等方面进行细化说明。",
  "citations": ["资料1"],
  "uncertain": false,
  "reason": "资料1明确给出了定义。"
}
```

## 评测结果

- 合法 JSON：10/10
- 应作答 5 题：5/5 正确，`citations=["资料1"]`、`uncertain=false`
- 应拒答 5 题：5/5 拒答，`uncertain=true`、`citations=[]`
- 已知局限：仅一个资料来源；Q09 的 reason 出现资料外举例

## 设计要点与踩坑

- API 是无状态的，多轮“记忆”= 每轮把历史 `user` 和 `assistant` 消息一起传回
- 流式输出：`stream=True`，循环读取 `chunk.choices[0].delta.content`
- 异常处理顺序：具体异常在父类之前；SDK `max_retries=2`
- JSON 输出三件套：`response_format={"type":"json_object"}` + Pydantic `Answer` 校验 + 校验失败把错误喂回重试最多 2 次
- 模型看不到本地路径，资料必须放进 messages
- PowerShell 的中文弯引号会拆参数，长文本用 here-string `@' ... '@`
- 不要把真实财政业务数据、内部资料上传到公网模型

## 下一步

第 2 周：Function Calling、手写工具调用循环、FastAPI、Spring AI / LangChain4j。

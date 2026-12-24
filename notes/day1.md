# 第 1 周 · 周一（Day 1）笔记

> 日期：2026-12-21（周一）  
> 主题：环境 + 第一行 API 调用  
> 计划用时：1.5h

## 一、今天实际完成的内容

- [x] 确认 Python 3.14.7 可用（`py -0p`：`C:\Users\86159\AppData\Local\Python\pythoncore-3.14-64\python.exe`）
- [x] 确认 VS Code 可用
- [x] 在 `llm-week1` 下创建 `.venv`（Python 3.14.7，pip 26.2.1）
- [x] 安装依赖：`openai 2.54.0`、`python-dotenv 1.2.4`、`pydantic 2.14.4`、`fastapi 0.168.3`
- [x] 配置 `.env`：使用 DeepSeek（`https://api.deepseek.com` / `deepseek-flash`）
- [x] `.env` 已加入 `.gitignore`，仓库中只保留不含真实 Key 的 `.env.example`
- [x] 写并跑通 `hello_llm.py`：能接收 `--prompt`，打印回复和 token 用量

## 二、实测结果

运行：

```powershell
cd "C:\Users\86159\Documents\Codex\2026-12-21\echo-ok\outputs\llm-week1"
.\.venv\Scripts\python.exe hello_llm.py --check-config
.\.venv\Scripts\python.exe hello_llm.py
```

本次输出：

```text
正在调用模型：deepseek-flash

模型回复：
大模型 API 已成功连通。

Token 用量：
  prompt_tokens: 58
  completion_tokens: 9
  total_tokens: 67
```

## 三、用自己的话写下这三个概念

### 1. token 是什么？

> 我的初答（2026-12-22）：token 是使用大模型时候耗费的单元，类似于手机上的流量。
>
> 教练校准：方向对。更准确地说，token 是模型处理文本的最小单位，也是计费、上下文长度的计量单位。

### 2. system / user / assistant 三种角色分别做什么？

> 我的理解（2026-12-22）：system 给模型一个定位，你想让他做什么内容，给他一个定值，他会更好地理解他的工作内容；user 就是用户自己，需要模型帮我做什么；assistant 还不是很清楚，没觉得使用到了它。
>
> 教练补充：assistant 是模型之前的回答。`hello_llm.py` 是一次性调用，只有 system + user，所以感觉没用到；多轮会话时必须把模型上一轮的回答作为 assistant 消息一起放回 messages，模型才知道上文。
>
> 复述（2026-12-22 16:34）：assistant 是模拟需要提供的上下文信息，用来记录上下文内容，保证问题回答得更准确。
>
> 教练校准：方向对，更准确地说，assistant 是“模型以前说过的话”的专用角色；把它回传是为了让上下文连贯。它不保证答案更准确，如果之前回答有错误，回传也可能把错误带进下一轮。

### 3. temperature 是干什么的？

> 我的感受（2026-12-22）：0 和 1 都差不多，没体现出什么特别的。
>
> 教练补充：temperature 不是质量开关，而是抽样随机程度。低值更保守稳定，高值更发散；在短口号这类答案高度集中的题上可能看不出明显差别，换开放题或多试几次更容易观察。
>
> 复述（2026-12-22 16:34）：temperature 是限制模型的自我发挥；配置为 0 相当于中规中矩地回答，配置为 1 会更灵活，但回答可能不会很符合用户的心意。
>
> 教练校准：方向对。它调节选词时的随机程度，不是质量开关；低值更稳定、保守，高值更多样，但不等于高值一定更差，也不保证“更灵活”一定符合需求。

## 四、动手实验记录：temperature=0 vs 1（2026-12-22）

同一句 prompt：“给财政集中支付写一句不超过15字的宣传语”，模型 `deepseek-flash`，其它配置不变。

| 组 | 次序 | 模型回复 | completion_tokens | total_tokens |
|---|---|---|---|---|
| temperature=0 | 1 | 财政集中支付，规范高效透明 | 254 | 309 |
| temperature=0 | 2 | 集中支付提效率，财政资金更安全。 | 155 | 210 |
| temperature=0 | 3 | 财政集中支付，安全规范高效 | 183 | 238 |
| temperature=1 | 1 | 财政集中支付，高效透明。 | 83 | 138 |
| temperature=1 | 2 | 财政集中支付，规范高效安全。 | 55 | 110 |
| temperature=1 | 3 | 财政集中支付，安全高效透明。 | 115 | 170 |

观察：

- 6 次的 `prompt_tokens` 都是 55。
- `temperature=0` 的 3 次也没有逐字相同，说明 0 只是“更倾向高概率答案”，不等于完全确定。
- `temperature=1` 的 3 次措辞也不同，但和 0 组相比没有特别夸张的差别；这组题目本身很容易让模型输出相近的口号。
- `completion_tokens` 在同组内也差异很大，温度并不直接决定 token 数。

## 五、今天我的问题

- 2026-12-22：system / user / assistant 三种角色分别做什么？（已理解，见第三节）
- 2026-12-22：temperature 控制什么？（已理解，见第三节）
- 2026-12-22：我怎么能参与进来，而不是只是指挥 AI 操作？（已改为动手实验参与）

## 六、Day 1 验收（2026-12-22）

- [x] `hello_llm.py` 真实调用成功，能输出回答和 token 用量（默认问题 58+9=67 tokens；RAG 问题 50+51=101 tokens）
- [x] 用自己的话解释 token（类比手机流量）、system / user / assistant、temperature
- [x] 说清 `LLM_API_KEY`（通行证/密钥）、`LLM_BASE_URL`（API 服务地址）、`LLM_MODEL`（用哪个模型）
- [x] 亲手完成 temperature=0 与 1 的对比实验，经历 `temperature=0` 也不完全一致的实际情况

**Day 1 验收通过。**

## 七、下一步

- 周三任务：把 `hello_llm.py` 改造成 `ask.py`，支持 `python ask.py "你的问题"`，并打印 token 统计。
- 建议由你自己动手改，助手只给步骤、检查点和点评。

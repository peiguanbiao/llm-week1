# 第 1 周 · 周六（Day 4）笔记

> 日期：2026-12-24（周四，提前完成）  
> 主题：提示词 + 结构化 JSON 输出 + 评测（本周重头）  
> 计划用时：4h

## 一、完成内容

- [x] 写出财政/预算管理问答的 system prompt，并实际测试引用与拒答
- [x] 写出 JSON 版 system prompt（含字段说明、格式示例、`json` 关键词）
- [x] 新建 `json_qa.py`，启用 `response_format={"type": "json_object"}`
- [x] 定义 Pydantic 模型 `Answer` 并校验模型返回的 JSON
- [x] 校验失败时把错误喂回模型，最多重试 2 次（共尝试 3 次）
- [x] 故意破坏第一次的 JSON（删掉最后一个 `}`），实测触发 `ValidationError(json_invalid)`，重试后自动修复
- [x] 建 10 条评测集 `eval/questions.json`（5 条能答、5 条应拒答）
- [x] 写 `run_eval.py` 跑完 10 题，保存 `eval/results.json`

## 二、Prompt 迭代记录

- v1 提到“资料不足时查询国家发布的政策”：`chat.py` 没有联网/检索工具，模型做不到，也会和“只能依据资料”矛盾 → 删掉，改为明确拒答
- “国家最新发布的标准”不够具体，模型看不到磁盘路径 → 改为：只依据本次消息提供的资料编号；需写明具体的标准版本（如 V2.0）
- “来源：部标”太粗 → 要求 `[资料1]`、`[资料1·第X条]`，且只能引用我提供的编号
- DeepSeek JSON 模式要求：设置 `response_format={"type":"json_object"}`，提示词中出现 `json` 字样并提供格式示例（官方文档：https://api-docs.deepseek.com/zh-cn/guides/json_mode/）
- 最终普通版 prompt：`prompts/finance_qa_system.txt`；JSON 版：`prompts/finance_qa_json_system.txt`

## 三、 Prompt 测试结果（普通文本）

- `【资料1】数据库表要素...` + 问题 → 结论正确，引用 `[资料1]`，还引用了原文
- `【资料1】...区块链共识算法？` → “根据现有资料无法回答”，说明资料没有区块链内容
- 注意：Windows PowerShell 会把中文弯引号 `“”` 当引号导致参数拆分，长文本用 here-string `@' ... '@` 传参

## 四、结构化 JSON

Pydantic 模型：

```python
class Answer(BaseModel):
    answer: str
    citations: list[str]
    uncertain: bool
    reason: str
```

- `json_qa.py` 使用 `response_format={"type": "json_object"}`，system 使用 `finance_qa_json_system.txt`
- `Answer.model_validate_json(answer)` 校验
- 重试逻辑：`for attempt in range(3)`；失败时把不合格的 assistant 输出和 `ValidationError` 文本追加回 messages，再调用一次模型；第 3 次失败才 `return 1`
- 故意删除第一个回答的最后一个 `}` → 第 1 次校验报 `Invalid JSON: EOF while parsing an object` → 模型收到错误后修正 → 第二次校验通过（该次重试 `prompt_tokens=577`，因为上下文里多了错误信息）
- 清掉临时破坏代码后恢复正常（`prompt_tokens=348`）
- 资料不足的 JSON 测试：`answer=根据现有资料无法回答`，`citations=[]`，`uncertain=True`，`reason` 说明缺少区块链资料

## 五、评测集与结果（2026-12-24）

`eval/questions.json` 使用一段公开财政部资料（关于支付更正）作为 `资料1`，共 10 题：

- Q01～Q05：`answerable`（应作答）
- Q06～Q10：`unanswerable`（资料没有答案，应拒答）

`run_eval.py` 读取资料和题目，逐题调用 `json_qa.py`，把结果写入 `eval/results.json`。

**结果：**

- 合法 JSON：**10 / 10**（Pydantic 校验全部通过）
- 应作答 5 题：**5 / 5** 回答正确，均有 `citations=["资料1"]`，`uncertain=false`
- 应拒答 5 题：**5 / 5** 返回 `uncertain=true`、`citations=[]`、`answer="根据现有资料无法回答"`，`reason` 说明资料缺失
- 引用合规（作答有引用、拒答无引用）：10 / 10
- 本次没有出现“该拒答没拒答”“编造出处”“JSON 不合法”等硬失败

## 六、失败/风险分析

1. **JSON 不合法**：已通过故意删 `}` 实验触发过。原因属于模型生成格式偶发失败；改法是 JSON mode + Pydantic 校验 + 把错误喂回重试最多 2 次。
2. **越界补充（轻微）**：Q09 的 `answer` 正确拒答，但 `reason` 出现“库款保障水平、支付前库款校验”等资料1没有的举例。属于提示词约束不够细的轻微问题，不是结论错误。改法：在 prompt 增加“`answer`、`citations`、`reason` 所有字段都只能使用资料中出现的内容，reason 也不得举资料外的例子”。
3. **引用准确性未充分测试**：本次只有 `资料1` 一个编号，模型只要引用唯一的资料编号就能“通过”，不能证明它能在多个资料中选对出处。改法：增加 `资料2`、`资料3`（含相关和不相关片段），核对 citations 是否指向正确编号。
4. **引用粒度较粗**：当前只写 `[资料1]`，没有到条款号或原文短句。改法：给每段资料加编号/条款号；prompt 要求 `[资料1·第X条]`；并在代码里检查 citation 是否属于允许的编号集合。
5. **评测输出未记录 token 成本**：`run_eval.py` 只解析了 JSON 内容，没有把每题的 usage 写入 results.json。改进：让 `json_qa.py` 输出可机读的 usage，`run_eval.py` 汇总总 token 与平均耗时。
6. **题目难度偏低**：5 道应作答题几乎都出自同一小段的同义改写；5 道拒答题都是明显不在资料里的业务词。可加入“资料里有一半相关但没有明确答案”的边界题，检验是否该拒答。

## 七、经验

- 提示词不是“写得长”，而是把**规则说清楚**：只能依据哪些资料、必须怎么引用、不确定怎么说、输出格式是什么
- 模型看不到本地文件路径；必须把资料原文放进 messages（后续用 RAG 自动检索再放进去）
- 结构化输出要“JSON mode + Pydantic 校验 + 错误反馈重试”三层合起来，不能只靠“请返回 JSON”
- 评测集要同时有该答和不该答的题，否则模型“什么都敢答”也能得高分

## 八、下一步

周日 Day 5：整合成 LLM 命令行工具 + 发布 GitHub + 周复盘。

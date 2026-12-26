---
name: evidence-anchored-paper-notes
description: 从真实论文（PDF/DOCX/MD/HTML）生成章节对齐、字段化、可复核的结构化笔记：单脚本完成文档模型、抽取式证据草稿、16 字段 result.json 与质量复核；每个关键结论带 page + 逐字 quote。用于文献总结、论文阅读、信息抽取、证据核验与结构化笔记任务。
version: 4.0.0
---

# 证据锚定的文献结构化笔记 v4

## 0. 运行契约

- 输入：`/input/case.json` + `task.md` + 材料；工作 `/app/work`；产物 `/app/output`。
- Skill 根目录：`/skills/weekly-skill`；唯一脚本 `scripts/notes.py`，所有命令从它进。
- 预算：900s / 64 请求；先写 partial，再逐块覆盖，最后 finalize。

## 1. 五步流程

```bash
SKILL=/skills/weekly-skill
python3 "$SKILL/scripts/notes.py" prepare --input /input --work /app/work --output /app/output
python3 "$SKILL/scripts/notes.py" draft --work /app/work
# Agent 读 work/draft.md，把 section_notes 改写成 prose，填 answers.json / agent_output.json
python3 "$SKILL/scripts/notes.py" compose --input /input --work /app/work --output /app/output
python3 "$SKILL/scripts/notes.py" validate --input /input --work /app/work --output /app/output
python3 "$SKILL/scripts/notes.py" review --input /input --work /app/work --output /app/output
```

`prepare` 建 `document.json/blocks.jsonl/sections/`；`draft` 产出章节笔记、论文卡片、证据账本；`compose` 组装 **16 字段** `result.json`；`validate` 查 contract/quote/page；`review` 查是不是“quote dump”。

## 2. 高质量笔记标准

每节至少回答：

1. **目的**：这一节为什么存在。
2. **方法/数据/条件**：材料、设计、参数、对照。
3. **结果**：数字 + 指标 + 比较对象。
4. **限制**：author_stated 或 reviewer_inferred。
5. **承接**：与上下节关系。

最终 `section_notes[]` 用 prose + evidence：

```json
{
  "section_id": "S6",
  "heading": "3.2.1 Scaled Dot-Product Attention",
  "page_start": 4,
  "page_end": 4,
  "type": "methods",
  "purpose": "定义本文使用的 attention 形式，并解释 scaling 的原因。",
  "methods": "query 与 key 做点积、除以 √dk、softmax 加权 value；与 additive attention 对比。",
  "results": "dk 很大时点积幅值变大，softmax 进入梯度极小区域，因此需要 scaling。",
  "limitations": "结论依赖 dk 的取值；论文没有给出所有 dk 下的实测曲线。",
  "connection": "下一节把单头扩展到多头。",
  "evidence": [{"page": 4, "quote": "We call our particular attention \"Scaled Dot-Product Attention\" (Figure 2)."}]
}
```

**不要**把 draft 的 `purpose/methods/results` 数组原样交；`review` 会标 `raw quote list`。改写时保留 quote 在 `evidence`。

## 3. contract 与 16 字段

`output_contract` 可能是对象/数组/`fields`/JSON Schema：每个键顶层回填，不改名、不删键；空值 `null`/`[]`。

`result.json` 必须有 16 字段：

`case_id, status, summary, artifacts, primary_result, evidence, sources, coverage, verification, uncertainty, pending_human, errors, degradations, changes, runtime, output_contract`

- `output_contract` 原样回填输入。
- `status` 由覆盖率规则决定：核心章节覆盖 ≥75%、已笔记章节 ≥3、证据 ≥2 才 `ok`，否则 `partial`。
- `artifacts` 用真实 `/app/output/...` 路径；`runtime` 填真实值。

## 4. 证据与锚点

- `quote` 逐字连续 8–400 字符；`page` 物理页；`anchor` 用 `pN`。
- 图表：`kind: figure/table` + label + page + 图注原文；公式保留符号；无法解析标 `formula_unparsed`。
- 三种缺口：`not_reported`（论文没报告）/ `extraction_failed`（读不出）/ `source_conflict`（冲突）。
- 推断标 `reviewer_inferred` + 依据，不能写进 quote。

## 5. 异常与降级

| 情况 | 处理 |
|---|---|
| 扫描件无文本层 | OCR；失败 `partial` + `ocr_needed`，只做可读页 |
| 加密/损坏 | `input_error`，写 `errors`，不编造 |
| 双栏错序 | 标题/语义修复；写 `two_column_order` |
| 章节无块 | `missing_sections`，Agent 读 section pack 补 |
| 时间不足 | 先 prepare+draft+compose，交 partial；缺口写清楚 |

## 6. 提交前自检

- [ ] `notes.py prepare/draft/compose/validate/review` 全 exit 0。
- [ ] `result.json` 16 字段、contract 键齐全、`case_id` 正确。
- [ ] section_notes 至少 3 节、覆盖率 ≥75%、证据 ≥2。
- [ ] 每条关键结论有 page + quote；`review` 的 `raw quote list` 为 0。
- [ ] 扫描件/缺页/冲突写入 `degradations`/`uncertainty`。
- [ ] 包体 6 文件/约 150KB；无 `__pycache__`。

## 7. 参考

- `references/method.md` — 章节对齐、容器章节、证据规则。
- `references/example.md` — Attention 论文好/坏笔记对照。
- `scripts/core.py` — 内嵌实现（prepare/draft/compose/validate/review）。
- `scripts/notes.py` — 唯一命令入口与 selftest。

## 8. 为什么这样

- **对得上**：按论文原章节切；容器节聚合子节。
- **留得住**：抽取值保留数字/单位/条件。
- **找得回**：page + 逐字 quote + anchor。
- **用得上**：16 字段 JSON + 笔记 + 证据账本。
- **稳**：6 文件 / 2 脚本 / 纯标准库；无重依赖。

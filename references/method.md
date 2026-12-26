# 方法：章节对齐 + 抽取式证据草稿

## 1. 文档模型

`prepare.py` 生成 `work/document.json`：

```json
{
  "doc_id": "sha256:...",
  "sections": [{"id": "S1", "heading": "Abstract", "page_start": 1, "page_end": 1, "type": "abstract"}],
  "blocks": [{"id": "p6.b1", "page": 6, "section_id": "S13", "type": "caption",
              "locator": "doc:sha256:.../page:6/block:1", "text": "Table 1: ..."}]
}
```

- `block.type`：`paragraph | heading | caption | table | formula | reference`。
- `locator`：`doc:{doc_id}/page:{n}/block:{m}`，稳定回链。
- 非分页来源（DOCX/HTML/MD）：`page_kind: synthetic`，以 section/paragraph 为主锚点。

## 2. 章节对齐

PDF 文本抽取经常把多个标题和段落塞进一个 block。`draft.py` 的 `split_blocks_by_headings` 做二次切分：

1. 用 `sections[].heading` 建标题到 section id 的映射。
2. 在 block 文本中查找标题（允许行首/行中，要求前后词边界），在标题处切成子块。
3. 子块继承父 block 的 `id`/`locator`，只改 `section_id`/`text`；证据仍指父 locator。
4. 标题后没有正文的容器章节（如 “6 Results”）不强行写空笔记，而是聚合其子节（6.1/6.2/6.3）的 results/key_quotes，标 `container: true`。

这样解决三类常见错位：

- 标题与正文同块 → 按标题切。
- 多级标题连续出现 → 容器聚合。
- 页边界/双栏 → 以标题和 block 顺序为准，不按固定页范围硬切。

## 3. 抽取式草稿

`draft.py` 对每个 section 的候选句打分：

- 含数字/单位：+2；含 result 词：+2；含 data/dataset 词：+2；含 limitation 词：+2。
- 方法节里的 method 句、结果节里的 result 句、摘要里的 question/result 句：额外加分。
- 长度 60–300、以 We/Here/This/Our 开头：小幅加分。
- 过滤版权/作者贡献/arXiv 页脚等 boilerplate；过滤明显截断句（以 `(`、`Fig.`、`and` 等结尾）。

每个 section 取 top 6，按原文顺序输出：

- `purpose`：question/background 1 条。
- `methods`：method 2 条。
- `results`：result/conclusion 2 条。
- `limitations`：limitation 1 条。
- `key_quotes`：前 4 条。

同一句不会同时塞进 purpose/methods/results；类别去重。

## 4. 论文卡片字段

| 字段 | 取法 | 说明 |
|---|---|---|
| title/authors/year/doi/arxiv | 元数据 + 首页块解析 | arXiv ID 前缀推年份（1706→2017） |
| research_question | abstract/introduction 的 question 句 | 没有则 `not_reported` |
| data | abstract/introduction/methods 的 data 句 | 优先带 dataset/ImageNet/WMT 等 |
| methods | methods 的 method 句，排除 data | 保留参数/条件 |
| main_findings | results/abstract 的 result 句 | 保留数字/指标 |
| conclusions | conclusion/discussion 的 result 句 | **不回退**到 intro，避免把背景当结论 |
| limitations | discussion/conclusion 的 limitation 句 | **不回退**，没有就 `not_reported` |
| reproducibility | methods/conclusion 的 code/data 句 | 没有就 `not_reported` |

每个字段 `{value, status, basis:"extractive", evidence:[{page,quote,locator}]}`。Agent 可以改写 `value`，但 evidence 不动。

## 5. 证据规则

- `quote` 从原 block 文本逐字截取；`validate.py` 会在页面文本中查找（归一化空白/连字符）。
- `page` 用 PDF 物理页；`printed_page` 只在印刷页不同时写。
- 子块证据沿用父 block locator，避免 locator 悬空。
- 图表证据用 caption 原文，不猜表格单元格。
- 冲突用 `source_conflict`，不静默择一。

## 6. 容器章节

“6 Results”“3 Model Architecture”“5 Training”这类标题可能没有直接正文，正文在子节。处理：

1. 若标题有子节（数字前缀 + `.`），把子节 notes 的 results/key_quotes 聚合到容器 note。
2. 容器 note 标 `container: true`、`child_sections`。
3. `coverage.sections_with_notes` 计入容器；不算虚假覆盖，因为子节证据真实存在。

## 7. 本地对照（非官方分数）

| 案例 | 页数 | sections | notes | evidence | 字段 | 结果 |
|---|---:|---:|---:|---:|---:|---|
| Attention | 15 | 23 | 23 | 98 | 6/6 | VALIDATION_OK |
| ResNet | 8 | 12 | 12 | 48 | 4/6 | VALIDATION_OK |
| 1 页 Markdown | 1 | 7 | 6 | 13 | 5/6 | VALIDATION_OK |
| 扫描 PDF | — | 0 | 0 | 0 | 0/6 | partial + ocr_needed |
| DOCX | 1 | 6 | 5 | 3 | 2/6 | VALIDATION_OK |
| HTML | 1 | 5 | 4 | 2 | 1/6 | VALIDATION_OK |

这些是功能验证，不是平台分数；官方分数以 Playground scoring log 为准。

## 8. 已知边界

- 抽取式句子可能生硬、含引用编号；Agent 改写时保留 quote，正文可去掉 `[n]`。
- PDF 表格被线性化时，quote 可能是表头/单元格拼接；优先用 caption。
- 没有 OCR 时扫描件只能 partial；不假装读过。
- 容器聚合可能把子节结果重复到父节；这是有意的“可读入口”，不是新事实。

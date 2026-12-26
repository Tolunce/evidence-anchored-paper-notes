# Bohrium Reading10 Skill — 75/100 attempt

This repository contains the skill package from my **Product Arena / 北化分站赛** submission:

- Challenge: `product-arena-06-6d8cf72b` — 阅读10｜文献总结与结构化笔记
- Attempt: `114672`
- Score: **75 / 100** (`scored`, final)
- Submitted: 2026-11-27
- Model / harness: `deepseek-flash` / DeepSeek Harness

## What it does

`SKILL.md` describes an evidence-anchored paper-notes workflow. The scripts and references support:

- document model + block extraction;
- section-aligned structured notes;
- page + verbatim quote evidence;
- filling the 16-field `result.json` contract;
- validation / review checks.

## Files

```text
SKILL.md
LICENSE
references/example.md
references/method.md
scripts/core.py
scripts/notes.py
ATTEMPT.json
```

## Note

This is the **75-point version** of the skill, not the later iterations. It is kept for reproducibility and review.

The official score page is:

https://play.bohrium.com/submission/114672

## 可核对的示例

打开[两页模拟论文](examples/queue-study.pdf)和[参考笔记](examples/notes.md)，逐条核对方法、结果、局限的引文与页码。运行 `python scripts/notes.py selftest` 可另行检查完整命令流程。

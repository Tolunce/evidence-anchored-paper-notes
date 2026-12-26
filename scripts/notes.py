#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Single entry point: notes.py <prepare|draft|compose|validate|review|selftest>."""
import json
import pathlib
import subprocess
import sys
import tempfile

from core import load_all

HELP = """usage: notes.py <command> [options]
commands: prepare draft compose validate review selftest
"""


def selftest():
    root = pathlib.Path(__file__).resolve().parents[1]
    paper = """# A Tiny Paper

## Abstract
We study grain growth in alloy X using isothermal annealing.

## 1 Introduction
Grain size controls strength and ductility in polycrystalline metals [1].

## 2 Methods
Twelve cast samples of alloy X were annealed at 300, 400, and 500 C for two hours.

## 3 Results
The mean grain size increased from 12.4 to 28.9 micrometers as temperature rose from 300 to 500 C.

## 4 Conclusion
Grain size increases with annealing temperature in alloy X.

## References
[1] A. Author. Grain growth in alloys. Journal of Materials, 2020.
"""
    with tempfile.TemporaryDirectory(prefix="notes-v4-") as td:
        rootp = pathlib.Path(td); inp = rootp / "input"; work = rootp / "work"; out = rootp / "output"
        (inp / "materials").mkdir(parents=True); out.mkdir()
        (inp / "materials" / "paper.md").write_text(paper, encoding="utf-8")
        (inp / "task.md").write_text("# Task\nSummarize.\n", encoding="utf-8")
        (inp / "case.json").write_text(json.dumps({
            "case_id": "selftest-v4", "task": "Summarize.",
            "output_contract": {"paper_card": "object", "section_notes": "array",
                                "knowledge_points": "array", "answers": "array"},
            "materials": ["materials/paper.md"]}, ensure_ascii=False), encoding="utf-8")
        cmds = [
            ["prepare", "--input", str(inp), "--work", str(work), "--output", str(out), "--quiet"],
            ["draft", "--work", str(work)],
            ["compose", "--input", str(inp), "--work", str(work), "--output", str(out)],
            ["validate", "--input", str(inp), "--work", str(work), "--output", str(out), "--no-fail"],
            ["review", "--input", str(inp), "--work", str(work), "--output", str(out)],
        ]
        for c in cmds[:2]:
            p = subprocess.run([sys.executable, str(__file__), *c], capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=120)
            if p.returncode != 0:
                print("SELFTEST_FAIL", c[0], p.stdout, p.stderr)
                return 1
        draft = json.loads((work / "draft.json").read_text(encoding="utf-8"))
        synth = []
        for n in draft.get("section_notes", []):
            note = dict(n)
            for key in ("purpose", "methods", "results", "limitations"):
                v = n.get(key)
                if isinstance(v, list):
                    texts = [(x.get("text") or x.get("quote") or "") for x in v if isinstance(x, dict)]
                    note[key] = " ".join(texts)[:500] or None
            note["connection"] = "与下一节衔接。"
            note["evidence"] = n.get("key_quotes") or []
            synth.append(note)
        (work / "agent_output.json").write_text(
            json.dumps({"section_notes": synth}, ensure_ascii=False, indent=2), encoding="utf-8")
        for c in cmds[2:]:
            p = subprocess.run([sys.executable, str(__file__), *c], capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=120)
            if p.returncode != 0:
                print("SELFTEST_FAIL", c[0], p.stdout, p.stderr)
                return 1
            if c[0] == "validate" and "VALIDATION_OK" not in p.stdout:
                print("SELFTEST_FAIL validate", p.stdout)
                return 1
        print("SELFTEST_OK")
        return 0


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(HELP)
        return 0
    cmd = sys.argv[1]
    if cmd == "selftest":
        return selftest()
    if cmd not in ("prepare", "draft", "compose", "validate", "review"):
        print(HELP)
        return 2
    mods = load_all()
    sys.argv = [cmd] + sys.argv[2:]
    return mods[cmd].main()


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Scan prompts, SKILL.md, AGENTS.md, and API configs for GPT-6.3 Astra anti-patterns.

Checks rules directly from OpenAI's official GPT-6.3 Astra guides:
- Overlong SKILL.md descriptions (risk of truncation when many skills exist)
- Mandatory "read all docs before every edit" instructions
- Broad formatting filler (e.g. "always include a summary and next steps")
- Overly timid ask-before-every-step guardrails or redundant test reminders
- Deprecated/conflicting GPT-6.3 API fields (pro mode, ultrafast tier, effort + persistent)
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "dist", "build", ".venv", "venv", "__pycache__", "vendor"}
TEXT_EXTS = {".md", ".mdx", ".txt", ".mdc"}
CODE_EXTS = {".py", ".ts", ".tsx", ".js", ".jsx", ".json", ".yaml", ".yml"}

PROSE_RULES: list[tuple[str, re.Pattern[str], str]] = [
    (
        "WARN",
        re.compile(
            r"(?:before\s+(?:every|each|any)\s+(?:edit|change|task).{0,40}\bread\b|always\s+read\s+.{0,40}\bbefore\s+(?:editing|making)|每次(?:编辑|修改)前.{0,20}(?:必须|务必|先)阅读)",
            re.I,
        ),
        "Forces reading docs before every edit; replace with contextual pointers (e.g. 'Use database.md for schema changes').",
    ),
    (
        "WARN",
        re.compile(
            r"(?:always\s+(?:include|end\s+with)\s+(?:a\s+)?summary(?:\s+and\s+next\s+steps)?|每次(?:结尾|回复末尾).{0,16}(?:总结|下一步))",
            re.I,
        ),
        "Broad formatting boilerplate explicitly flagged for removal in OpenAI's GPT-6.3 guide unless the app strictly requires it.",
    ),
    (
        "INFO",
        re.compile(
            r"(?:always\s+run\s+(?:all\s+)?tests\s+and\s+check\s+your\s+work|每次改完都(?:必须|要)跑完整测试)",
            re.I,
        ),
        "GPT-6.3 Astra checks and tests its work natively; repeating generic nudges can cause unnecessary test loops.",
    ),
    (
        "WARN",
        re.compile(
            r"(?:ask\s+(?:the\s+user\s+)?(?:for\s+)?(?:approval|permission)\s+(?:before|at)\s+(?:every|each)\s+step|每(?:一)?步都(?:必须|要|先)(?:请示|征求|等待).{0,10}(?:同意|批准|确认))",
            re.I,
        ),
        "Overly cautious ask-first wording can make highly aligned GPT-6.3 Astra stop prematurely; grant explicit permission for safe local workflows.",
    ),
    (
        "INFO",
        re.compile(
            r"(?:stop\s+(?:for|and\s+wait\s+for)\s+(?:user\s+)?review\s+after\s+(?:the\s+)?first\s+implementation|完成第一版后先停下)",
            re.I,
        ),
        "Early-stop gate pulls GPT-6.3 Astra toward stopping before full completion; verify whether a manual checkpoint is truly needed.",
    ),
]


def extract_skill_description(text: str) -> str | None:
    fm = re.match(r"^---\s*\r?\n(.*?)\r?\n---", text, re.S)
    if not fm:
        return None
    block = fm.group(1)
    # Match single-line or folded/block scalar description
    m = re.search(
        r"^description:\s*(?:[>|]-?\s*\r?\n((?:[ \t]+.+\r?\n?)+)|(.+))$",
        block,
        re.M,
    )
    if not m:
        return None
    raw = m.group(1) if m.group(1) is not None else m.group(2)
    return " ".join(line.strip() for line in raw.strip().splitlines()).strip().strip("\"'")


NEGATED_CONTEXT = re.compile(
    r"(?:^\s*\|\s*\*\*Bad\*\*|\b(?:remove|delete|avoid|don't|do not)\b|删除|移除|反模式|避免|不要写)",
    re.I,
)


def check_markdown(path: Path, max_desc_chars: int) -> list[tuple[str, str]]:
    findings: list[tuple[str, str]] = []
    text = path.read_text(encoding="utf-8-sig", errors="replace")

    if path.name.lower() == "skill.md":
        desc = extract_skill_description(text)
        if desc is None:
            findings.append(("WARN", "SKILL.md missing YAML frontmatter `description`."))
        elif len(desc) > max_desc_chars:
            findings.append(
                (
                    "WARN",
                    f"SKILL.md description is {len(desc)} chars (> {max_desc_chars}); long descriptions risk truncation when many skills are loaded.",
                )
            )

    active_lines = [
        line for line in text.splitlines() if not NEGATED_CONTEXT.search(line)
    ]
    active_text = "\n".join(active_lines)

    for level, pattern, msg in PROSE_RULES:
        if pattern.search(active_text):
            findings.append((level, msg))

    return findings


def check_code_config(path: Path) -> list[tuple[str, str]]:
    findings: list[tuple[str, str]] = []
    text = path.read_text(encoding="utf-8-sig", errors="replace")

    if "gpt-6.2-astra" in text:
        findings.append(("INFO", "References `gpt-6.2-astra`; verify migration to `gpt-6.3-astra`."))

    if "gpt-6.3-astra" in text or "gpt-6.2-astra" in text or "responses.create" in text:
        if re.search(r"""['"]?mode['"]?\s*[:=]\s*['"]pro['"]""", text):
            findings.append(
                ("WARN", "`reasoning.mode: 'pro'` is not supported on `gpt-6.3-astra`; remove `mode` to use default standard mode.")
            )
        if re.search(r"""['"]?service_tier['"]?\s*[:=]\s*['"]ultrafast['"]""", text):
            findings.append(
                ("WARN", "`service_tier: 'ultrafast'` is not supported on `gpt-6.3-astra`; switch to `'fast'` or omit (or `'auto'`/`null` in Agents API).")
            )
        if re.search(r"persistent", text) and re.search(r"""['"]?effort['"]?\s*[:=]""", text):
            # Check if both appear near a reasoning block
            if re.search(r"reasoning[\s\S]{0,200}(?:persistent[\s\S]{0,120}effort|effort[\s\S]{0,120}persistent)", text):
                findings.append(
                    ("WARN", "Both `reasoning.effort` and `persistent` detected together; omit `reasoning.effort` when using persistent reasoning.")
                )

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check prompts, SKILL.md, AGENTS.md, and API configs against GPT-6.3 Astra guidance."
    )
    parser.add_argument("target", nargs="?", default=".", help="File or directory to scan.")
    parser.add_argument(
        "--max-desc-chars",
        type=int,
        default=240,
        help="Warn when SKILL.md description exceeds this character count (default: 240).",
    )
    args = parser.parse_args()

    root = Path(args.target).resolve()
    if not root.exists():
        print(f"Error: path not found: {root}", file=sys.stderr)
        return 1

    files: list[Path] = []
    if root.is_file():
        files = [root]
    else:
        for p in sorted(root.rglob("*")):
            if any(part in SKIP_DIRS for part in p.parts):
                continue
            if p.is_file() and p.suffix.lower() in (TEXT_EXTS | CODE_EXTS):
                files.append(p)

    warns = 0
    infos = 0
    for f in files:
        # Skip scanning this checker script's own regex literals
        if f.resolve() == Path(__file__).resolve():
            continue
        ext = f.suffix.lower()
        findings = (
            check_markdown(f, args.max_desc_chars)
            if ext in TEXT_EXTS
            else check_code_config(f)
        )
        if not findings:
            continue
        rel = f.name if root.is_file() else f.relative_to(root).as_posix()
        print(f"\n[{rel}]")
        for level, msg in findings:
            print(f"  - {level}: {msg}")
            if level == "WARN":
                warns += 1
            else:
                infos += 1

    print(f"\nScanned {len(files)} file(s): {warns} warning(s), {infos} info note(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

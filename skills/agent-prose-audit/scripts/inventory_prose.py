#!/usr/bin/env python3
"""Inventory agent-facing unstructured prose files in a repository.

Outputs each file's relative path, category, byte size, and line count so
Phase 1 triage can account for every byte competing for context-window budget.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

SKIP_DIRS = {
    ".git",
    "node_modules",
    "vendor",
    "dist",
    "build",
    "out",
    "target",
    ".venv",
    "venv",
    "__pycache__",
    ".next",
    ".nuxt",
    ".cache",
    ".turbo",
    "coverage",
}

AGENT_ROOT_FILES = {
    "agents.md",
    "claude.md",
    "gemini.md",
    "copilot.md",
    "copilot-instructions.md",
    ".cursorrules",
    ".windsurfrules",
    ".clinerules",
}

SPEC_DIR_SEGMENTS = {
    "docs",
    "doc",
    "spec",
    "specs",
    "architecture",
    "arch",
    "design",
    "adr",
    "adrs",
    "rfc",
    "rfcs",
    "guidelines",
    "guides",
}

SPEC_NAME_PATTERN = re.compile(
    r"(arch|spec|design|adr|rfc|guide|guideline|convention|rule|style|prompt|agent|context|workflow|playbook|runbook)",
    re.IGNORECASE,
)


@dataclass
class ProseItem:
    path: str
    category: str
    bytes: int
    lines: int


def classify_file(rel_path: Path, include_all_md: bool) -> str | None:
    posix = rel_path.as_posix()
    lower_posix = posix.lower()
    parts_lower = [p.lower() for p in rel_path.parts]
    name_lower = rel_path.name.lower()
    suffix_lower = rel_path.suffix.lower()

    if name_lower in AGENT_ROOT_FILES:
        return "agent-instructions"

    if name_lower == "skill.md" or (
        "skills" in parts_lower and suffix_lower in {".md", ".mdx", ".txt"}
    ):
        return "skill"

    if (
        ".cursor/rules" in lower_posix
        or ".agents/rules" in lower_posix
        or ".claude/rules" in lower_posix
        or ".github/instructions" in lower_posix
        or suffix_lower == ".mdc"
    ):
        return "ide-rule"

    if any(p in {".agents", ".agent", ".claude", ".cursor"} for p in parts_lower):
        if suffix_lower in {".md", ".mdx", ".txt", ".mdc"}:
            return "agent-config-doc"

    if suffix_lower in {".md", ".mdx"}:
        if any(seg in SPEC_DIR_SEGMENTS for seg in parts_lower[:-1]):
            return "arch-or-spec-doc"
        if SPEC_NAME_PATTERN.search(rel_path.stem):
            return "arch-or-spec-doc"
        if include_all_md:
            return "other-markdown"

    return None


def count_lines(path: Path) -> int:
    try:
        with path.open("rb") as f:
            data = f.read()
        if not data:
            return 0
        return data.count(b"\n") + (0 if data.endswith(b"\n") else 1)
    except OSError:
        return 0


def scan_repo(root: Path, include_all_md: bool) -> list[ProseItem]:
    items: list[ProseItem] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        current = Path(dirpath)
        for filename in filenames:
            full_path = current / filename
            try:
                rel_path = full_path.relative_to(root)
            except ValueError:
                continue
            category = classify_file(rel_path, include_all_md)
            if category is None:
                continue
            try:
                size = full_path.stat().st_size
            except OSError:
                continue
            items.append(
                ProseItem(
                    path=rel_path.as_posix(),
                    category=category,
                    bytes=size,
                    lines=count_lines(full_path),
                )
            )
    items.sort(key=lambda item: (-item.bytes, item.path))
    return items


def render_markdown(items: list[ProseItem], root: Path) -> str:
    total_bytes = sum(i.bytes for i in items)
    total_lines = sum(i.lines for i in items)
    by_category: dict[str, int] = {}
    for item in items:
        by_category[item.category] = by_category.get(item.category, 0) + item.bytes

    out = [
        f"# Agent Prose Inventory (`{root.as_posix()}`)",
        "",
        f"- **Files**: {len(items)}",
        f"- **Total Bytes**: {total_bytes:,}",
        f"- **Total Lines**: {total_lines:,}",
        "",
        "## Category Breakdown",
        "",
        "| Category | Bytes | Share |",
        "| :--- | ---: | ---: |",
    ]
    for cat, cat_bytes in sorted(by_category.items(), key=lambda kv: -kv[1]):
        share = (cat_bytes / total_bytes * 100.0) if total_bytes else 0.0
        out.append(f"| `{cat}` | {cat_bytes:,} | {share:.1f}% |")

    out.extend(
        [
            "",
            "## File Inventory",
            "",
            "| File | Category | Bytes | Lines | Triage Notes |",
            "| :--- | :--- | ---: | ---: | :--- |",
        ]
    )
    for item in items:
        out.append(
            f"| `{item.path}` | `{item.category}` | {item.bytes:,} | {item.lines:,} | |"
        )
    return "\n".join(out) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inventory agent-facing prose files and their byte sizes."
    )
    parser.add_argument(
        "repo_root",
        nargs="?",
        default=".",
        help="Path to the repository root (default: current directory).",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format (default: markdown).",
    )
    parser.add_argument(
        "--all-markdown",
        action="store_true",
        help="Include all Markdown files in addition to agent/spec docs.",
    )
    args = parser.parse_args()

    root = Path(args.repo_root).resolve()
    if not root.is_dir():
        print(f"Error: directory not found: {root}", file=sys.stderr)
        return 1

    items = scan_repo(root, include_all_md=args.all_markdown)
    if args.format == "json":
        payload = {
            "repo_root": root.as_posix(),
            "file_count": len(items),
            "total_bytes": sum(i.bytes for i in items),
            "total_lines": sum(i.lines for i in items),
            "items": [asdict(i) for i in items],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(render_markdown(items, root), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

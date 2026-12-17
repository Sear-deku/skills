#!/usr/bin/env python3
"""Blind diffs and build artifacts for independent ablation judging.

Strips commit SHAs, git index hashes, branch names, and optional condition
labels, then writes randomized anonymous samples alongside a sealed key file.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

DEFAULT_REDACTIONS: list[tuple[re.Pattern[str], str]] = [
    # Git format-patch / show / log header lines (run before bare-SHA redaction)
    (re.compile(r"^From [0-9a-f]+ .*$", re.MULTILINE), "From [REDACTED]"),
    (re.compile(r"^commit [0-9a-f]+.*$", re.MULTILINE), "commit [REDACTED]"),
    (re.compile(r"^Author:.*$", re.MULTILINE), "Author: [REDACTED]"),
    (re.compile(r"^Date:.*$", re.MULTILINE), "Date: [REDACTED]"),
    # Git diff index lines (contain blob SHAs)
    (re.compile(r"^index [0-9a-f]+\.\.[0-9a-f]+(?: [0-9]+)?$", re.MULTILINE), "index [REDACTED]"),
    # Full 40-char git commit SHAs anywhere else
    (re.compile(r"\b[0-9a-f]{40}\b", re.IGNORECASE), "[REDACTED_SHA]"),
    # Branch decorations and refs
    (re.compile(r"\(HEAD -> [^)]+\)"), "(HEAD -> [REDACTED_BRANCH])"),
    (re.compile(r"\brefs/(?:heads|remotes|tags)/[^\s,;)'\"]+"), "[REDACTED_REF]"),
    (re.compile(r"\b(?:origin|upstream)/[A-Za-z0-9._/-]+"), "[REDACTED_REMOTE_BRANCH]"),
    # Common ablation condition markers
    (re.compile(r"\bcondition[-_ ]?[ABC]\b", re.IGNORECASE), "[REDACTED_CONDITION]"),
]


def sanitize_text(text: str, extra_patterns: list[re.Pattern[str]]) -> str:
    result = text
    for pattern, replacement in DEFAULT_REDACTIONS:
        result = pattern.sub(replacement, result)
    for pattern in extra_patterns:
        result = pattern.sub("[REDACTED]", result)
    return result


def collect_runs(input_dir: Path) -> list[Path]:
    entries = sorted(p for p in input_dir.iterdir() if not p.name.startswith("."))
    if not entries:
        return []
    # Treat each subdirectory as a run bundle; if flat files exist, treat each file as a run.
    subdirs = [p for p in entries if p.is_dir()]
    if subdirs:
        return subdirs
    return [p for p in entries if p.is_file()]


def process_run(
    src: Path,
    dest_root: Path,
    blind_id: str,
    extra_patterns: list[re.Pattern[str]],
) -> list[str]:
    written: list[str] = []
    if src.is_file():
        out_dir = dest_root / blind_id
        out_dir.mkdir(parents=True, exist_ok=True)
        content = src.read_text(encoding="utf-8-sig", errors="replace")
        out_file = out_dir / f"artifact{src.suffix or '.txt'}"
        out_file.write_text(sanitize_text(content, extra_patterns), encoding="utf-8")
        written.append(out_file.relative_to(dest_root).as_posix())
        return written

    out_dir = dest_root / blind_id
    out_dir.mkdir(parents=True, exist_ok=True)
    for file_path in sorted(src.rglob("*")):
        if not file_path.is_file():
            continue
        rel = file_path.relative_to(src)
        # Skip raw transcripts or metadata files that could reveal conditions
        if any(
            tok in rel.name.lower()
            for tok in ("transcript", "prompt", "metadata", "condition", "notes")
        ):
            continue
        content = file_path.read_text(encoding="utf-8-sig", errors="replace")
        target = out_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(sanitize_text(content, extra_patterns), encoding="utf-8")
        written.append(target.relative_to(dest_root).as_posix())
    return written


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sanitize and randomize run artifacts for blinded judging."
    )
    parser.add_argument(
        "--input-dir",
        required=True,
        help="Directory containing one subdirectory or file per experimental run.",
    )
    parser.add_argument(
        "--output-dir",
        required=True,
        help="Directory to write blinded samples/ and sealed-key.json.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional RNG seed for reproducible blind ID shuffling.",
    )
    parser.add_argument(
        "--strip-pattern",
        action="append",
        default=[],
        help="Additional regex pattern to redact (may be passed multiple times).",
    )
    args = parser.parse_args()

    input_dir = Path(args.input_dir).resolve()
    output_dir = Path(args.output_dir).resolve()
    if not input_dir.is_dir():
        print(f"Error: input directory not found: {input_dir}", file=sys.stderr)
        return 1

    runs = collect_runs(input_dir)
    if not runs:
        print(f"Error: no run files or subdirectories found in {input_dir}", file=sys.stderr)
        return 1

    extra_patterns = [re.compile(p, re.IGNORECASE) for p in args.strip_pattern]
    rng = random.Random(args.seed)
    shuffled = list(runs)
    rng.shuffle(shuffled)

    samples_dir = output_dir / "samples"
    samples_dir.mkdir(parents=True, exist_ok=True)

    mapping: list[dict[str, object]] = []
    for idx, run_path in enumerate(shuffled, start=1):
        blind_id = f"sample-{idx:02d}"
        files = process_run(run_path, samples_dir, blind_id, extra_patterns)
        mapping.append(
            {
                "blind_id": blind_id,
                "source": run_path.name,
                "files": files,
            }
        )

    key_path = output_dir / "sealed-key.json"
    key_payload = {
        "warning": "DO NOT share this file with the judge model before all scores are locked.",
        "seed": args.seed,
        "mapping": mapping,
    }
    key_path.write_text(
        json.dumps(key_payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"Blinded {len(mapping)} runs -> {samples_dir.as_posix()}")
    print(f"Sealed key saved -> {key_path.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

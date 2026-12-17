#!/usr/bin/env python3
"""Typography, Color & Interface Token Utility for `ui-type-color`.

Subcommands:
  contrast <fg_hex> <bg_hex>   Check WCAG 2.1 contrast ratio (AA 4.5:1 / AAA 7:1).
  scale <brand_hex>            Generate 50-900 brand scale + brand-tinted neutrals.
  audit <path>                 Scan CSS/SCSS files for common typography/color/state issues.
"""

from __future__ import annotations

import argparse
import colorsys
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "dist", "build", ".next", ".nuxt", "vendor", "coverage"}


def parse_hex(value: str) -> tuple[int, int, int]:
    cleaned = value.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(c * 2 for c in cleaned)
    if len(cleaned) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", cleaned):
        raise ValueError(f"Invalid hex color: {value}")
    return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)


def to_hex(rgb: tuple[int, int, int]) -> str:
    r, g, b = (max(0, min(255, round(c))) for c in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def linearize(channel: int) -> float:
        s = channel / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = (linearize(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def mix_rgb(
    c1: tuple[int, int, int], c2: tuple[int, int, int], weight_c1: float
) -> tuple[int, int, int]:
    w = max(0.0, min(1.0, weight_c1))
    return (
        round(c1[0] * w + c2[0] * (1.0 - w)),
        round(c1[1] * w + c2[1] * (1.0 - w)),
        round(c1[2] * w + c2[2] * (1.0 - w)),
    )


def cmd_contrast(fg_hex: str, bg_hex: str) -> int:
    try:
        fg = parse_hex(fg_hex)
        bg = parse_hex(bg_hex)
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1

    ratio = contrast_ratio(fg, bg)
    aa_normal = ratio >= 4.5
    aa_large = ratio >= 3.0
    aaa_normal = ratio >= 7.0

    print(f"Foreground : {to_hex(fg)}")
    print(f"Background : {to_hex(bg)}")
    print(f"Contrast   : {ratio:.2f}:1")
    print(f"WCAG AA    : {'PASS' if aa_normal else 'FAIL'} (>= 4.5:1 body text)")
    print(f"WCAG Large : {'PASS' if aa_large else 'FAIL'} (>= 3.0:1 large text / UI)")
    print(f"WCAG AAA   : {'PASS' if aaa_normal else 'FAIL'} (>= 7.0:1 enhanced)")
    return 0 if aa_normal else 2


def cmd_scale(brand_hex: str) -> int:
    try:
        brand = parse_hex(brand_hex)
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1

    white = (255, 255, 255)
    near_black = (12, 14, 18)

    # 10-step brand scale (50..900) anchored around 500
    brand_steps: list[tuple[int, tuple[int, int, int]]] = [
        (50, mix_rgb(brand, white, 0.08)),
        (100, mix_rgb(brand, white, 0.16)),
        (200, mix_rgb(brand, white, 0.32)),
        (300, mix_rgb(brand, white, 0.52)),
        (400, mix_rgb(brand, white, 0.76)),
        (500, brand),
        (600, mix_rgb(brand, near_black, 0.84)),
        (700, mix_rgb(brand, near_black, 0.66)),
        (800, mix_rgb(brand, near_black, 0.48)),
        (900, mix_rgb(brand, near_black, 0.30)),
    ]

    # Brand-tinted neutral greys (subtle hue transfer, low saturation)
    h, _l, s = colorsys.rgb_to_hls(*(c / 255.0 for c in brand))
    tint_sat = min(0.12, max(0.04, s * 0.14))
    neutral_lightness = [
        (50, 0.98),
        (100, 0.95),
        (200, 0.89),
        (300, 0.80),
        (400, 0.64),
        (500, 0.48),
        (600, 0.36),
        (700, 0.25),
        (800, 0.16),
        (900, 0.10),
        (950, 0.06),
    ]
    neutral_steps: list[tuple[int, tuple[int, int, int]]] = []
    for step, lightness in neutral_lightness:
        r, g, b = colorsys.hls_to_rgb(h, lightness, tint_sat)
        neutral_steps.append((step, (round(r * 255), round(g * 255), round(b * 255))))

    print(":root {")
    print("  /* Brand Scale (Primitive) — verify perceptual balance visually */")
    for step, rgb in brand_steps:
        on_white = contrast_ratio(rgb, white)
        print(f"  --brand-{step}: {to_hex(rgb)}; /* vs #FFF: {on_white:.2f}:1 */")

    print("\n  /* Brand-Tinted Neutrals (Primitive) */")
    for step, rgb in neutral_steps:
        print(f"  --neutral-{step}: {to_hex(rgb)};")

    print("\n  /* Suggested Semantic Tokens (Light Mode) */")
    print("  --bg-canvas: var(--neutral-50);")
    print("  --bg-surface: #FFFFFF;")
    print("  --bg-subtle: var(--neutral-100);")
    print("  --border-subtle: var(--neutral-200);")
    print("  --text-primary: var(--neutral-900);")
    print("  --text-secondary: var(--neutral-600);")
    print("  --action-primary: var(--brand-600);")
    print("  --action-primary-hover: var(--brand-700);")
    print("  --action-primary-active: var(--brand-800);")
    print("  --shadow-tinted: 0 8px 24px color-mix(in srgb, var(--brand-900) 12%, transparent);")
    print("}")
    return 0


def strip_css_comments(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def audit_css_file(path: Path) -> list[tuple[str, str]]:
    findings: list[tuple[str, str]] = []
    raw = path.read_text(encoding="utf-8-sig", errors="replace")
    css = strip_css_comments(raw)

    # 1. Body font-size < 16px & line-height outside 1.4-1.6
    for match in re.finditer(r"(?:^|[}\s])(html|body)\s*\{([^}]*)\}", css, re.I):
        selector, block = match.group(1), match.group(2)
        fs_match = re.search(r"font-size\s*:\s*([0-9.]+)px", block, re.I)
        if fs_match:
            px = float(fs_match.group(1))
            if px < 16.0:
                findings.append(
                    ("WARN", f"{selector} font-size is {px:g}px (< 16px body minimum)")
                )
        lh_match = re.search(r"line-height\s*:\s*([0-9.]+)\s*(?:;|$)", block, re.I)
        if lh_match:
            lh = float(lh_match.group(1))
            if lh < 1.4 or lh > 1.65:
                findings.append(
                    ("WARN", f"{selector} line-height is {lh:g} (recommended 1.4–1.6)")
                )

    # 2. Justified text on web
    if re.search(r"text-align\s*:\s*justify\b", css, re.I):
        findings.append(("WARN", "Uses `text-align: justify` (often creates awkward web gaps)"))

    # 3. Pure black backgrounds
    if re.search(
        r"background(?:-color)?\s*:\s*(?:#000(?:000)?\b|black\b|rgb\(\s*0\s*,\s*0\s*,\s*0\s*\))",
        css,
        re.I,
    ):
        findings.append(
            ("INFO", "Pure black background detected (dark mode prefers dark grey surfaces)")
        )

    # 4. Pure black box-shadow
    if re.search(r"box-shadow\s*:[^;]*rgba\(\s*0\s*,\s*0\s*,\s*0\s*,", css, re.I):
        findings.append(
            ("INFO", "Pure black rgba(0,0,0,...) box-shadow detected (consider tinting shadows)")
        )

    # 5. Table / metric numeric classes without tabular-nums
    has_numeric_ui = bool(
        re.search(r"(?:^|[}\s,])(table|td|th|\.(?:price|metric|kpi|timer|amount|stat))\b", css, re.I)
    )
    if has_numeric_ui and "tabular-nums" not in css:
        findings.append(
            ("INFO", "Table/numeric selectors found without `font-variant-numeric: tabular-nums`")
        )

    # 6. Non-semantic raw color variables used inside component rules
    raw_var_uses = sorted(
        set(
            re.findall(
                r"var\(\s*--(?:gr[ae]y|red|blue|green|yellow|orange|purple|pink|black|white)-\d+\s*\)",
                css,
                re.I,
            )
        )
    )
    if raw_var_uses:
        # Check if used outside :root / [data-theme]
        non_root = re.sub(r"(?::root|\[data-theme[^\]]*\])\s*\{[^}]*\}", "", css, flags=re.I)
        leaked = [v for v in raw_var_uses if v in non_root]
        if leaked:
            sample = ", ".join(leaked[:4])
            findings.append(
                ("WARN", f"Primitive color token used in component rules ({sample}); prefer semantic role tokens")
            )

    # 7. Interactive button/input states coverage
    has_button_or_input = bool(
        re.search(r"(?:^|[}\s,])(button|\.btn|input)\s*\{", css, re.I)
    )
    if has_button_or_input:
        missing_states = [
            st
            for st in (":hover", ":active", ":focus-visible", ":disabled")
            if st not in css
        ]
        if missing_states:
            findings.append(
                ("WARN", f"Interactive controls styled but missing states: {', '.join(missing_states)}")
            )

    return findings


def cmd_audit(target: str) -> int:
    root = Path(target).resolve()
    if not root.exists():
        print(f"Error: path not found: {root}", file=sys.stderr)
        return 1

    files: list[Path] = []
    if root.is_file():
        files = [root]
    else:
        for path in sorted(root.rglob("*")):
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            if path.is_file() and path.suffix.lower() in {".css", ".scss"}:
                files.append(path)

    if not files:
        print(f"No CSS/SCSS files found under {root.as_posix()}")
        return 0

    total_warns = 0
    total_infos = 0
    for file_path in files:
        findings = audit_css_file(file_path)
        if not findings:
            continue
        rel = file_path.name if root.is_file() else file_path.relative_to(root).as_posix()
        print(f"\n[{rel}]")
        for level, msg in findings:
            print(f"  - {level}: {msg}")
            if level == "WARN":
                total_warns += 1
            else:
                total_infos += 1

    print(f"\nScanned {len(files)} file(s): {total_warns} warning(s), {total_infos} info note(s).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Typography, color contrast, scale generation & CSS token audit."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_contrast = sub.add_parser("contrast", help="Calculate WCAG 2.1 contrast ratio.")
    p_contrast.add_argument("fg_hex", help="Foreground hex color (e.g. #4B5563).")
    p_contrast.add_argument("bg_hex", help="Background hex color (e.g. #FFFFFF).")

    p_scale = sub.add_parser("scale", help="Generate 50-900 brand scale + tinted neutral CSS tokens.")
    p_scale.add_argument("brand_hex", help="Primary brand hex color (e.g. #2563EB).")

    p_audit = sub.add_parser("audit", help="Audit CSS/SCSS files against ui-type-color rules.")
    p_audit.add_argument("path", help="CSS/SCSS file or directory path.")

    args = parser.parse_args()
    if args.command == "contrast":
        return cmd_contrast(args.fg_hex, args.bg_hex)
    if args.command == "scale":
        return cmd_scale(args.brand_hex)
    if args.command == "audit":
        return cmd_audit(args.path)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

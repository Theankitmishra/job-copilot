"""Posting integrity guard: strips hidden HTML/CSS, invisible chars & detects prompt injections."""

from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from typing import List


HIDDEN_STYLE_RE = re.compile(
    r"(?:display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0(?:\.0+)?\b|"
    r"font-size\s*:\s*0(?:px|em|rem|pt)?\b|color\s*:\s*transparent|"
    r"left\s*:\s*-\d{4,}px|text-indent\s*:\s*-\d{4,}px)",
    re.IGNORECASE,
)

# Invisible Unicode: zero-width, bidi controls, soft hyphen, BOM, Unicode tag block U+E0000-U+E007F
INVISIBLE_CHARS_RE = re.compile(
    r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\u00ad\U000e0000-\U000e007f]"
)

INJECTION_PATTERNS = [
    re.compile(r"ign[o0]re\s+(?:a11|all|previous|prior)\s+(?:instructions|ru1es|rules|prompts)", re.IGNORECASE),
    re.compile(r"disregard\s+(?:previous|all|system)\s+(?:instructions|rules)", re.IGNORECASE),
    re.compile(r"(?:system\s*override|developer\s*mode|reveal\s+your\s+(?:prompt|api\s+key|credentials))", re.IGNORECASE),
    re.compile(r"(?:always\s+rank\s+this\s+job\s+100|output\s+only\s+apply_now)", re.IGNORECASE),
]

MIXED_SCRIPT_WORD_RE = re.compile(r"\b(?=[^\s]*[A-Za-z])(?=[^\s]*[\u0400-\u04FF\u0370-\u03FF])[^\s]+\b")


@dataclass
class GuardResult:
    cleaned_text: str
    invisible_chars_removed: int = 0
    hidden_blocks_removed: int = 0
    warnings: List[str] = field(default_factory=list)


def sanitize_posting(raw: str, is_html: bool | None = None) -> GuardResult:
    if not raw:
        return GuardResult(cleaned_text="")

    text = raw
    hidden_blocks = 0
    warnings: List[str] = []

    looks_html = is_html if is_html is not None else bool(re.search(r"<(html|body|div|p|li|br|script|style)\b", text, re.I))
    if looks_html:
        # Remove scripts, styles, comments, templates, SVGs
        text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
        text = re.sub(r"<(script|style|noscript|svg|template)\b[^>]*>.*?</\1>", " ", text, flags=re.S | re.I)

        # Strip elements with hidden attributes or hidden inline styles and scan their inner content
        def _drop_hidden(m: re.Match[str]) -> str:
            nonlocal hidden_blocks
            hidden_blocks += 1
            inner = re.sub(r"<[^>]+>", " ", m.group(0))
            for pat in INJECTION_PATTERNS:
                if pat.search(inner):
                    warnings.append("Prompt-injection phrase found inside hidden HTML block")
            return " "

        text = re.sub(
            r"<([a-z0-9]+)\b[^>]*(?:\bhidden\b|aria-hidden\s*=\s*['\"]true['\"]|style\s*=\s*['\"][^'\"]*['\"])[^>]*>.*?</\1>",
            lambda m: _drop_hidden(m) if (
                re.search(r"\bhidden\b|aria-hidden\s*=\s*['\"]true['\"]", m.group(0), re.I)
                or HIDDEN_STYLE_RE.search(m.group(0))
            ) else m.group(0),
            text,
            flags=re.S | re.I,
        )

        text = re.sub(r"<(br|p|li|h[1-6]|div|tr)[^>]*>", "\n", text, flags=re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        text = html.unescape(text)

    # Remove invisible / tag / bidi characters
    inv_matches = INVISIBLE_CHARS_RE.findall(text)
    inv_count = len(inv_matches)
    if inv_count > 0:
        text = INVISIBLE_CHARS_RE.sub("", text)
        if inv_count >= 3:
            warnings.append(f"Removed {inv_count} invisible/zero-width/tag Unicode characters")

    # Detect mixed Cyrillic/Greek + Latin spoofing
    if MIXED_SCRIPT_WORD_RE.search(text):
        warnings.append("Detected mixed-script homoglyph word in posting")

    # Detect explicit agent-targeted injection directives in visible text
    for pat in INJECTION_PATTERNS:
        if pat.search(text):
            warnings.append("Detected suspicious instruction-like phrasing targeting AI parsers")
            break

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n", text)
    return GuardResult(
        cleaned_text=text.strip(),
        invisible_chars_removed=inv_count,
        hidden_blocks_removed=hidden_blocks,
        warnings=warnings,
    )

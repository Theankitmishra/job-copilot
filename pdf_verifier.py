"""Compiled PDF ATS Text-Layer & Layout Verifier using PyMuPDF (fitz)."""

from __future__ import annotations

import pathlib
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from typing import List, Optional

try:
    from job_copilot.profile import PROFILE, WORKSPACE_DIR
except ImportError:
    from profile import PROFILE, WORKSPACE_DIR

if str(WORKSPACE_DIR) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_DIR))

try:
    import ats_resume_engine as ats  # noqa: E402
except ImportError:
    ats = None


@dataclass
class PdfVerificationReport:
    pdf_path: str
    page_count: int
    extractable_chars: int
    fill_ratio_last_page: float
    max_internal_gap_pt: float
    garbage_tokens: List[str] = field(default_factory=list)
    missing_contacts: List[str] = field(default_factory=list)
    jd_match_pct: Optional[float] = None
    issues: List[str] = field(default_factory=list)
    passed: bool = True


def verify_compiled_pdf(pdf_path: pathlib.Path, expected_pages: int = 1, jd_text: Optional[str] = None) -> PdfVerificationReport:
    import pymupdf

    if not pdf_path.exists():
        return PdfVerificationReport(
            pdf_path=str(pdf_path),
            page_count=0,
            extractable_chars=0,
            fill_ratio_last_page=0.0,
            max_internal_gap_pt=0.0,
            issues=[f"PDF not found: {pdf_path}"],
            passed=False,
        )

    doc = pymupdf.open(str(pdf_path))
    page_count = len(doc)
    all_text_parts: List[str] = []
    max_gap = 0.0
    last_page_fill = 0.0
    issues: List[str] = []

    if page_count != expected_pages:
        issues.append(f"Expected {expected_pages} page(s), got {page_count} page(s).")

    for pno, page in enumerate(doc):
        txt = page.get_text("text") or ""
        all_text_parts.append(txt)

        # Layout geometry inspection via text blocks (detect large internal white holes or sparse overflow)
        blocks = [b for b in page.get_text("blocks") if len(b) >= 5 and str(b[4]).strip()]
        blocks.sort(key=lambda b: b[1])
        page_h = page.rect.height
        if blocks:
            max_y = max(b[3] for b in blocks)
            last_page_fill = round(max_y / max(1.0, page_h), 2)
            for i in range(len(blocks) - 1):
                gap = blocks[i + 1][1] - blocks[i][3]
                if gap > max_gap:
                    max_gap = gap

    doc.close()
    raw_text = "\n".join(all_text_parts)
    norm_text = unicodedata.normalize("NFC", raw_text)
    char_count = len(raw_text.strip())

    if char_count < 300:
        issues.append(f"Low extractable text ({char_count} chars — PDF may be image-only or corrupted).")

    if max_gap > 100.0:
        issues.append(f"Large internal vertical whitespace hole detected ({max_gap:.1f}pt > 100pt).")

    if page_count > 1 and last_page_fill < 0.35:
        issues.append(f"Thin overflow onto final page ({last_page_fill:.0%} filled < 35%).")

    # Detect common LaTeX raw-stream icon / pipe corruption (`$|$` -> 'j', FontAwesome private-use glyphs, NULs)
    garbage: List[str] = []
    if "\ufffd" in raw_text or "\x00" in raw_text:
        garbage.append("Replacement/NUL characters")
    if re.search(r"\s+j\s+(?:github\.com|linkedin\.com|\+\d)", raw_text):
        garbage.append("Math-mode pipe extracted as 'j'")
    if re.search(r"[\ue000-\uf8ff]", raw_text):
        garbage.append("Unwrapped FontAwesome PUA glyphs (missing \\atsicon)")
    if garbage:
        issues.append(f"ATS text-layer artifacts detected: {garbage}")

    # Verify essential contact links survived compilation
    low = norm_text.lower()
    missing_contacts = []
    li_tok = re.sub(r"^https?://(www\.)?", "", PROFILE.get("linkedin", "")).strip("/").lower()
    gh_tok = re.sub(r"^https?://(www\.)?", "", PROFILE.get("github", "")).strip("/").lower()
    ph_digits = re.sub(r"\D", "", PROFILE.get("phone", ""))[-10:]
    for label, tok in [
        ("Email", PROFILE.get("email", "").lower()),
        ("LinkedIn", li_tok),
        ("GitHub", gh_tok),
        ("Phone", ph_digits),
    ]:
        if tok and tok not in low:
            missing_contacts.append(label)
    if missing_contacts:
        issues.append(f"Missing/broken contact info in PDF text layer: {missing_contacts}")

    jd_pct: Optional[float] = None
    if jd_text:
        if ats is not None:
            matched, bank, missing = ats.analyze_jd_keywords(jd_text, raw_text)
            total = len(matched) + len(bank) + len(missing)
            jd_pct = round(100.0 * len(matched) / total, 1) if total else 100.0
        else:
            kws = {w for w in re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{2,}", jd_text.lower()) if w in {
                "python", "fastapi", "pytorch", "tensorflow", "llm", "rag", "langgraph", "langchain",
                "docker", "kubernetes", "aws", "gcp", "azure", "sql", "postgresql", "react", "typescript",
                "mlops", "opencv", "transformers", "scikit-learn", "terraform", "git",
            }}
            matched = [k for k in kws if k in low]
            jd_pct = round(100.0 * len(matched) / len(kws), 1) if kws else 100.0

    return PdfVerificationReport(
        pdf_path=str(pdf_path),
        page_count=page_count,
        extractable_chars=char_count,
        fill_ratio_last_page=last_page_fill,
        max_internal_gap_pt=round(max_gap, 1),
        garbage_tokens=garbage,
        missing_contacts=missing_contacts,
        jd_match_pct=jd_pct,
        issues=issues,
        passed=(len(issues) == 0),
    )

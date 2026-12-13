"""Fit Scoring, Eligibility/Knockout Guard & Track Router powered by ats_resume_engine."""

from __future__ import annotations

import pathlib
import re
import sys
from typing import Any, Dict, List, Tuple

try:
    from job_copilot.profile import PROFILE, SPECIALIZED_RESUMES, VERIFIED_PROJECTS, WORKSPACE_DIR
except ImportError:
    from profile import PROFILE, SPECIALIZED_RESUMES, VERIFIED_PROJECTS, WORKSPACE_DIR

if str(WORKSPACE_DIR) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_DIR))

try:
    import ats_resume_engine as ats  # noqa: E402
except ImportError:
    ats = None


RELEVANT_ROLE_TERMS = (
    "ai", "ml", "machine learning", "deep learning", "llm", "genai", "generative ai",
    "agent", "agentic", "python", "data scientist", "data analyst", "data engineer",
    "mlops", "nlp", "computer vision", "backend", "software engineer", "fde",
    "forward deployed", "devops", "cloud", "automation", "security",
)

TITLE_SENIORITY_PENALTY_RE = re.compile(
    r"\b(senior|sr\.?|staff|principal|director|vp|head\s+of|manager|lead|architect|distinguished|cto|cio|ceo|co-?founder|founder|partner)\b",
    re.IGNORECASE,
)

TITLE_NON_TECH_ROLE_RE = re.compile(
    r"\b(business\s+development|sales|account\s+executive|marketing|recruiter|talent\s+acquisition|hr\b|video\s+trailer|content\s+specialist|designer|copywriter)\b",
    re.IGNORECASE,
)

NON_INDIA_ONSITE_CITY_RE = re.compile(
    r"\b(berlin|munich|hamburg|frankfurt|germany|paris|france|london|united kingdom|uk|amsterdam|netherlands|europe|zurich|zürich|lausanne|switzerland|austria|vienna|new york|san francisco|austin|seattle|usa|united states|canada|toronto|singapore|dubai|sydney|australia|ireland|spain|madrid|barcelona|argentina|poland|italy)\b",
    re.IGNORECASE,
)

SENIOR_YOE_RE = re.compile(
    r"(?:minimum|at\s+least|min\.?|with)?\s*(\d+)\s*(?:\+|-\s*\d+|to\s*\d+)?\s*\+?\s*years?\s+(?:of\s+)?(?:experience|exp|relevant|industry|work|python|ml|ai|devops|cloud|data)?",
    re.IGNORECASE,
)


def classify_track(title: str, jd_text: str) -> str:
    low = f"{title}\n{jd_text}".lower()
    if re.search(r"\b(offensive|agentic ai security|mcp|red team|vulnerability research)\b", low):
        return "agentic_security"
    if re.search(r"\b(adas|computer vision|opencv|object detection|yolo|perception)\b", low):
        return "computer_vision"
    if re.search(r"\b(devops|sre|site reliability|infrastructure engineer|terraform|platform engineer)\b", low) and "llm" not in title.lower():
        return "devops"
    if re.search(r"\b(data scientist|data analyst|power bi|tableau|eda|kpi|hypothesis testing|bagging|boosting)\b", low):
        return "data_scientist"
    if re.search(r"\b(backend|software engineer|fastapi|microservices)\b", low) and not re.search(r"\b(ai|ml|genai|llm)\b", title.lower()):
        return "backend_sde"
    return "ai_ml"


def detect_knockouts(title: str, location: str, jd_text: str, seniority_list: List[str] | None = None) -> Tuple[List[str], List[str], float]:
    knockouts: List[str] = []
    green_flags: List[str] = []
    combined = f"{title}\n{location}\n{jd_text}"
    low = combined.lower()

    # 1. Experience requirement scan
    max_yoe_found = 0
    for m in SENIOR_YOE_RE.finditer(combined):
        val = int(m.group(1))
        if 1 <= val <= 20:
            max_yoe_found = max(max_yoe_found, val)
    if max_yoe_found >= 4:
        knockouts.append(f"Requires {max_yoe_found}+ yrs experience")
    elif max_yoe_found == 3 and not any(w in low for w in ("1-3", "0-3", "2-3", "intern", "graduate", "fresher")):
        knockouts.append("Requires 3+ yrs experience")

    title_low = title.lower()
    if TITLE_SENIORITY_PENALTY_RE.search(title) and not re.search(r"\b(graduate|intern|internship|entry|junior|associate|fresher)\b", title_low):
        knockouts.append("Senior / Lead / Executive title")
    if TITLE_NON_TECH_ROLE_RE.search(title):
        knockouts.append("Non-engineering role title")

    if seniority_list:
        s_low = " ".join(seniority_list).lower()
        if any(s in s_low for s in ("senior", "staff", "principal", "lead", "director", "manager")) and not any(s in s_low for s in ("junior", "entry", "mid", "intern")):
            knockouts.append(f"Seniority tag: {', '.join(seniority_list)}")

    # 2. Degree knockouts
    if re.search(r"\bph\.?d\.?\s*(?:degree\s*)?(?:is\s+)?(?:required|mandatory|only)\b|\bdoctorate\s*\(ph\.?d\.?\)\s*[–-]?\s*required\b", low):
        knockouts.append("Ph.D. required")
    if re.search(r"\bfull[- ]?time\s+mba\b|\bmba\s+(?:is\s+)?required\b", low):
        knockouts.append("MBA required")

    # 3. Geographic / work-auth knockouts
    loc_low = f"{location} {jd_text[:1500]}".lower()
    loc_only = location.lower()
    if any(p in loc_low for p in (
        "us citizens only", "must be authorized to work in the united states",
        "no sponsorship in the us", "security clearance required", "eu work permit required",
        "must reside in the us", "us only", "usa only", "canada only", "uk only", "germany only",
    )):
        if "india" not in loc_low and "worldwide" not in loc_low and "anywhere" not in loc_low:
            knockouts.append("Non-India work authorization restriction")
    elif NON_INDIA_ONSITE_CITY_RE.search(loc_only) and not any(w in loc_only for w in ("india", "remote", "worldwide", "anywhere", "global")):
        knockouts.append(f"Non-India onsite location ({location})")

    # 4. Unrelated core-tool knockouts
    if any(t in low for t in ("alteryx", "workday consultant", "sap abap", "peoplesoft")):
        knockouts.append("Requires unrelated primary enterprise tool (e.g. Alteryx/SAP)")

    # 5. Green flags & location affinity (Delhi NCR -> India Hubs -> Global Remote)
    loc_tier_bonus = 0.0
    if any(w in low for w in ("intern", "internship", "fresher", "graduate", "entry-level", "entry level", "new grad", "trainee", "0-2", "0–2", "1-2", "ppo")):
        green_flags.append("Early-career / Intern friendly")
    if any(w in loc_only for w in ("new delhi", "delhi", "ncr", "gurugram", "gurgaon", "noida", "faridabad")):
        green_flags.append("Near New Delhi / NCR")
        loc_tier_bonus = 18.0
    elif any(w in loc_only for w in ("india", "bengaluru", "bangalore", "hyderabad", "pune", "mumbai", "chennai")):
        green_flags.append("India location")
        loc_tier_bonus = 13.0
    elif any(w in loc_only for w in ("worldwide", "anywhere", "global", "remote")):
        green_flags.append("Remote accessible")
        loc_tier_bonus = 8.0
    if any(w in low for w in ("m.tech", "master", "postgraduate")):
        green_flags.append("M.Tech friendly")

    return knockouts, green_flags, loc_tier_bonus


def evaluate_job(job: Dict[str, Any]) -> Dict[str, Any]:
    title = str(job.get("title", "")).strip()
    company = str(job.get("company", "")).strip()
    location = str(job.get("location", "")).strip()
    jd_text = str(job.get("description", "")).strip()
    seniority = job.get("seniority") or []

    track = classify_track(title, jd_text)
    best_tex = SPECIALIZED_RESUMES.get(track, WORKSPACE_DIR / "resume.tex")
    if not best_tex.exists():
        best_tex = WORKSPACE_DIR / "resume.tex"

    if ats is not None and best_tex.exists():
        audit = ats.score_tex(best_tex, f"{title}\n{jd_text}")
        overall_score = audit.overall_score
        kw_pct = audit.jd_match_pct if audit.jd_match_pct is not None else 75.0
        jd_matched = audit.jd_matched
        jd_in_bank = audit.jd_in_bank
        jd_not_in_profile = audit.jd_not_in_profile
    else:
        prof_corpus = f"{PROFILE.get('teaching_role', '')} {PROFILE.get('resume_summary', '')} " + " ".join(
            " ".join(p.get("stack", [])) + " " + p.get("summary", "") for p in VERIFIED_PROJECTS.values()
        )
        prof_low = prof_corpus.lower()
        jd_low = f"{title}\n{jd_text}".lower()
        tech_vocab = (
            "python", "fastapi", "flask", "django", "pytorch", "tensorflow", "scikit-learn",
            "xgboost", "sql", "postgresql", "mongodb", "docker", "kubernetes", "aws", "gcp", "azure",
            "terraform", "git", "linux", "llm", "rag", "langgraph", "langchain", "openai", "gemini",
            "anthropic", "mlops", "opencv", "transformers", "react", "typescript", "node.js", "rest api",
        )
        jd_reqs = [t for t in tech_vocab if re.search(rf"\b{re.escape(t)}\b", jd_low)]
        jd_matched = [t for t in jd_reqs if t in prof_low]
        jd_not_in_profile = [t for t in jd_reqs if t not in prof_low]
        jd_in_bank = []
        kw_pct = round(100.0 * len(jd_matched) / len(jd_reqs), 1) if jd_reqs else 75.0
        overall_score = 100

    knockouts, green_flags, loc_tier_bonus = detect_knockouts(title, location, jd_text, seniority)

    # Keyword score + domain density + Delhi NCR / India proximity bonus
    relevant_hits = sum(1 for kw in RELEVANT_ROLE_TERMS if re.search(rf"\b{re.escape(kw)}\b", f"{title} {jd_text}".lower()))

    score = 0.56 * kw_pct + min(20.0, relevant_hits * 2.5) + min(14.0, len(green_flags) * 5.0) + loc_tier_bonus
    if any(w in title.lower() for w in ("ai", "ml", "llm", "genai", "python", "data", "agent", "backend", "fde", "devops")):
        score += 8.0

    # Penalties for knockouts & heavy non-profile stacks
    score -= len(knockouts) * 28.0
    score -= len(jd_not_in_profile) * 6.0
    fit_score = int(max(5, min(99, round(score))))

    if not knockouts and fit_score >= 68:
        verdict = "APPLY_NOW"
    elif fit_score >= 48 and len(knockouts) <= 1:
        verdict = "STRETCH_FIT"
    else:
        verdict = "SKIP_KNOCKOUT"

    return {
        "track": track,
        "recommended_tex": best_tex.name,
        "recommended_tex_path": str(best_tex),
        "ats_score": overall_score,
        "jd_match_pct": round(kw_pct, 1),
        "matched_skills": jd_matched,
        "verified_bank_only": jd_in_bank,
        "missing_skills": jd_not_in_profile,
        "knockouts": knockouts,
        "green_flags": green_flags,
        "fit_score": fit_score,
        "verdict": verdict,
    }

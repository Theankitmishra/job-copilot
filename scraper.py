"""ToS-safe job ingestion from official India/Global ATS JSON APIs (Greenhouse, Lever, Ashby, Remotive) + manual JD add."""

from __future__ import annotations

import hashlib
import json
import pathlib
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

try:
    from job_copilot.evaluator import evaluate_job
    from job_copilot.guard import sanitize_posting
except ImportError:
    from evaluator import evaluate_job
    from guard import sanitize_posting

COPILOT_DIR = pathlib.Path(__file__).resolve().parent
JOBS_DB_PATH = COPILOT_DIR / "jobs_db.json"

COMPANY_SUFFIX_RE = re.compile(r"\b(inc|llc|ltd|limited|gmbh|ag|b\.?v\.?|pvt|private|corp|corporation|co)\b\.?", re.I)

AI_PYTHON_FILTER_RE = re.compile(
    r"\b(ai|ml|machine learning|deep learning|llm|genai|generative|agent|agentic|rag|"
    r"python|fastapi|data scientist|data analyst|mlops|nlp|computer vision|devops|cloud|fde|forward deployed|pytorch|software engineer|backend)\b",
    re.IGNORECASE,
)

INDIA_OR_GLOBAL_LOC_RE = re.compile(
    r"\b(india|new delhi|delhi|ncr|gurgaon|gurugram|noida|faridabad|bengaluru|bangalore|"
    r"hyderabad|pune|mumbai|chennai|ind\b|worldwide|anywhere|global)\b",
    re.IGNORECASE,
)

# Verified official public ATS boards with active India / Delhi NCR engineering roles
GREENHOUSE_INDIA_BOARDS = [
    ("Enterpret", "enterpret"),
    ("Entrupy", "entrupy"),
    ("Tower Research Capital", "towerresearchcapital"),
    ("Databricks", "databricks"),
    ("Twilio", "twilio"),
    ("GitLab", "gitlab"),
    ("Rubrik", "rubrik"),
    ("Zscaler", "zscaler"),
    ("Harness", "harnessinc"),
]

LEVER_INDIA_BOARDS = [
    ("Level AI", "levelai"),
    ("Paytm", "paytm"),
    ("Meesho", "meesho"),
    ("CRED", "cred"),
]

ASHBY_INDIA_BOARDS = [
    ("Sarvam AI", "sarvam"),
]


def clean_html(raw: str) -> str:
    return sanitize_posting(raw, is_html=True).cleaned_text


def _norm_company(company: str) -> str:
    c = COMPANY_SUFFIX_RE.sub("", company.lower())
    return re.sub(r"[^a-z0-9]+", " ", c).strip()


def make_job_id(company: str, title: str, url: str) -> str:
    t = re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()
    norm = f"{_norm_company(company)}|{t}"
    return hashlib.sha1(norm.encode("utf-8")).hexdigest()[:10]


def make_slug(company: str, title: str, job_id: str) -> str:
    raw = f"{company}_{title}".lower()
    raw = re.sub(r"[^a-z0-9]+", "_", raw).strip("_")[:48]
    return f"{raw}_{job_id[:6]}"


def _fetch_json(url: str, timeout: int = 12) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": "AnkitJobCopilot/1.0 (+https://github.com/Theankitmishra)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _is_india_or_global_accessible(loc: str) -> bool:
    return bool(INDIA_OR_GLOBAL_LOC_RE.search(loc or ""))


def fetch_greenhouse_board(company: str, slug: str) -> List[Dict[str, Any]]:
    jobs: List[Dict[str, Any]] = []
    try:
        data = _fetch_json(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true", timeout=12)
    except Exception:
        return jobs

    for item in data.get("jobs", []):
        title = item.get("title", "")
        loc = (item.get("location") or {}).get("name", "")
        if not _is_india_or_global_accessible(loc):
            continue
        if not AI_PYTHON_FILTER_RE.search(title):
            continue
        desc = clean_html(item.get("content", ""))
        jobs.append(
            {
                "source": f"greenhouse:{slug}",
                "title": title,
                "company": company,
                "location": loc,
                "apply_url": item.get("absolute_url", ""),
                "salary": "",
                "posted_at": item.get("updated_at") or "",
                "seniority": [],
                "description": desc,
            }
        )
    return jobs


def fetch_lever_board(company: str, slug: str) -> List[Dict[str, Any]]:
    jobs: List[Dict[str, Any]] = []
    try:
        arr = _fetch_json(f"https://api.lever.co/v0/postings/{slug}?mode=json", timeout=12)
    except Exception:
        return jobs

    for item in (arr or []):
        title = item.get("text", "")
        cats = item.get("categories") or {}
        loc = cats.get("location") or item.get("workplaceType") or ""
        all_locs = ", ".join(cats.get("allLocations") or []) if isinstance(cats.get("allLocations"), list) else loc
        loc_display = loc or all_locs
        if not _is_india_or_global_accessible(f"{loc_display} {all_locs}"):
            continue
        if not AI_PYTHON_FILTER_RE.search(title):
            continue
        lists_txt = "\n".join(
            f"{blk.get('text', '')}\n{clean_html(blk.get('content', ''))}"
            for blk in (item.get("lists") or [])
        )
        desc = f"{item.get('descriptionPlain') or clean_html(item.get('description', ''))}\n{lists_txt}".strip()
        jobs.append(
            {
                "source": f"lever:{slug}",
                "title": title,
                "company": company,
                "location": loc_display,
                "apply_url": item.get("hostedUrl") or item.get("applyUrl") or "",
                "salary": "",
                "posted_at": str(item.get("createdAt") or ""),
                "seniority": [],
                "description": desc,
            }
        )
    return jobs


def fetch_ashby_board(company: str, slug: str) -> List[Dict[str, Any]]:
    jobs: List[Dict[str, Any]] = []
    try:
        data = _fetch_json(f"https://api.ashbyhq.com/posting-api/job-board/{slug}", timeout=12)
    except Exception:
        return jobs

    for item in data.get("jobs", []):
        title = item.get("title", "")
        loc = item.get("location") or ""
        sec_locs = ", ".join(
            str(s.get("location", "")) for s in (item.get("secondaryLocations") or []) if isinstance(s, dict)
        )
        loc_combined = f"{loc} {sec_locs}".strip()
        if not _is_india_or_global_accessible(loc_combined):
            continue
        if not AI_PYTHON_FILTER_RE.search(title):
            continue
        desc = item.get("descriptionPlain") or clean_html(item.get("descriptionHtml", ""))
        jobs.append(
            {
                "source": f"ashby:{slug}",
                "title": title,
                "company": company,
                "location": loc or loc_combined,
                "apply_url": item.get("applyUrl") or item.get("jobUrl") or "",
                "salary": "",
                "posted_at": item.get("publishedAt") or "",
                "seniority": [],
                "description": desc,
            }
        )
    return jobs


def fetch_remotive_global(limit: int = 30) -> List[Dict[str, Any]]:
    jobs: List[Dict[str, Any]] = []
    for cat in ("software-dev", "data", "devops"):
        try:
            data = _fetch_json(f"https://remotive.com/api/remote-jobs?category={cat}&limit={limit}")
        except Exception:
            continue
        for item in data.get("jobs", []):
            title = item.get("title", "")
            loc = item.get("candidate_required_location") or ""
            if not _is_india_or_global_accessible(loc):
                continue
            tags = " ".join(item.get("tags") or [])
            if not AI_PYTHON_FILTER_RE.search(f"{title} {tags}"):
                continue
            jobs.append(
                {
                    "source": f"remotive:{cat}",
                    "title": title,
                    "company": item.get("company_name", "Unknown"),
                    "location": loc,
                    "apply_url": item.get("url", ""),
                    "salary": item.get("salary") or "",
                    "posted_at": item.get("publication_date") or "",
                    "seniority": [],
                    "description": clean_html(item.get("description", "")),
                }
            )
    return jobs


def load_jobs_db() -> Dict[str, Any]:
    if JOBS_DB_PATH.exists():
        try:
            return json.loads(JOBS_DB_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"updated_at": "", "jobs": {}}


def save_jobs_db(db: Dict[str, Any]) -> None:
    db["updated_at"] = datetime.now(timezone.utc).isoformat()
    JOBS_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    JOBS_DB_PATH.write_text(json.dumps(db, indent=2), encoding="utf-8")


def upsert_evaluated_job(db: Dict[str, Any], raw_job: Dict[str, Any], status_override: Optional[str] = None) -> Dict[str, Any]:
    jid = make_job_id(raw_job["company"], raw_job["title"], raw_job.get("apply_url", ""))
    slug = make_slug(raw_job["company"], raw_job["title"], jid)
    guard_res = sanitize_posting(raw_job.get("description", ""))
    clean_job = dict(raw_job)
    clean_job["description"] = guard_res.cleaned_text
    eval_res = evaluate_job(clean_job)

    existing = db["jobs"].get(jid, {})
    status = status_override or existing.get("status") or "NEW"

    record = {
        "job_id": jid,
        "slug": slug,
        "source": raw_job.get("source", "manual"),
        "title": raw_job["title"],
        "company": raw_job["company"],
        "location": raw_job.get("location", "India / Remote"),
        "apply_url": raw_job.get("apply_url", ""),
        "salary": raw_job.get("salary", ""),
        "posted_at": raw_job.get("posted_at", ""),
        "status": status,
        "description": guard_res.cleaned_text[:12000],
        "guard_warnings": guard_res.warnings,
        "evaluation": eval_res,
        "added_at": existing.get("added_at") or datetime.now(timezone.utc).isoformat(),
    }
    db["jobs"][jid] = record
    return record


def scrape_all_sources(limit_per_source: int = 30) -> List[Dict[str, Any]]:
    db = load_jobs_db()
    raw_list: List[Dict[str, Any]] = []

    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = []
        for comp, slug in GREENHOUSE_INDIA_BOARDS:
            futs.append(pool.submit(fetch_greenhouse_board, comp, slug))
        for comp, slug in LEVER_INDIA_BOARDS:
            futs.append(pool.submit(fetch_lever_board, comp, slug))
        for comp, slug in ASHBY_INDIA_BOARDS:
            futs.append(pool.submit(fetch_ashby_board, comp, slug))
        futs.append(pool.submit(fetch_remotive_global, limit_per_source))

        for fut in as_completed(futs):
            try:
                raw_list.extend(fut.result())
            except Exception:
                pass

    for item in raw_list:
        if not item.get("apply_url") or not item.get("title"):
            continue
        upsert_evaluated_job(db, item)

    save_jobs_db(db)
    ranked = sorted(
        db["jobs"].values(),
        key=lambda x: (0 if x["evaluation"]["verdict"] == "APPLY_NOW" else 1, -x["evaluation"]["fit_score"]),
    )
    return ranked

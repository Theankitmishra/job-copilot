"""Generates 100/100 tailored LaTeX resume + cover letter + 400-char pitch + quick-fill packet."""

from __future__ import annotations

import pathlib
import re
import shutil
import subprocess
import sys
from typing import Any, Dict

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

PACKETS_DIR = pathlib.Path(__file__).resolve().parent / "packets"


def _latex_escape(text: str) -> str:
    rep = {
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
    }
    out = text
    for k, v in rep.items():
        out = out.replace(k, v)
    return out


def _pick_projects_for_track(track: str) -> list[dict[str, Any]]:
    pref_map = {
        "agentic_security": ["aegis", "research", "cloud"],
        "devops": ["cloud", "multiagent", "aegis"],
        "computer_vision": ["shorts", "mlops", "research"],
        "data_scientist": ["mlops", "cloud", "research"],
        "data_analyst": ["mlops", "cloud", "research"],
    }
    keys = pref_map.get(track, ["multiagent", "cloud", "aegis"])
    picked = [VERIFIED_PROJECTS[k] for k in keys if k in VERIFIED_PROJECTS]
    if len(picked) < 3:
        for p in VERIFIED_PROJECTS.values():
            if p not in picked:
                picked.append(p)
            if len(picked) >= 3:
                break
    return picked


def build_short_pitch(job: Dict[str, Any]) -> str:
    ev = job["evaluation"]
    matched = ", ".join(ev.get("matched_skills", [])[:6]) or "Python, FastAPI, LLMs, Docker, AWS"
    company = job["company"]
    title = job["title"]
    track = ev.get("track", "ai_ml")

    if track == "agentic_security":
        core = f"I built AegisUndo (7-layer AI agent proxy, MCP firewall, 13-rule AST/IaC scanner, LoRA DPO) & DTU LLM eval pipelines (3.3x fewer shortcuts)."
    elif track == "devops":
        core = f"I automated 8 AWS services via Terraform (VPC, ALB, EC2, RDS, Lambda, CloudWatch, Trivy CVE scans, rolling CI/CD) streaming 5,000+ events/sec."
    elif track == "computer_vision":
        core = f"I built OpenCV video tracking & 1080x1920 pipelines (Shorts Studio), sub-5ms PyTorch inference, and 4-bit quantized models in 4.2-4.6 GB VRAM."
    elif track in ("data_scientist", "data_analyst"):
        core = f"I built a 50,000+ SQL MLOps pipeline (PyTorch, XGBoost, RF 0.83 ROC-AUC, K-Means, PSI/KS drift, +$654K calibrated gain) & 99.98% anomaly alerts."
    else:
        core = f"I build production Python/FastAPI LLM & MLOps systems (LangGraph, DSPy, PyTorch, Docker, AWS) cutting hallucinations 40% for 500+ users."

    msg = f"Excited for {title} at {company}. M.Tech CS @ DTU (GATE); hands-on with {matched}. {core}"
    if len(msg) > 400:
        msg = msg[:397].rstrip() + "..."
    return msg


def build_cover_letter_text(job: Dict[str, Any]) -> str:
    ev = job["evaluation"]
    projects = _pick_projects_for_track(ev.get("track", "ai_ml"))
    matched = ", ".join(ev.get("matched_skills", [])[:10]) or "Python, FastAPI, LLMs, Docker, AWS"

    bullets = "\n".join(
        f"• {p['name']} ({p['url']}): {p['summary']}"
        for p in projects
    )

    ed_cur = PROFILE.get("education_current") or {}
    ed_bch = PROFILE.get("education_bachelors") or {}
    return f"""Subject: Application for {job['title']} — {PROFILE['full_name']}

Dear {job['company']} Hiring Team,

I am writing to apply for the {job['title']} position ({job['location']}). I hold a {ed_bch.get('degree', 'B.Tech')} (GPA: {ed_bch.get('gpa', 'N/A')}) and am pursuing/completed my {ed_cur.get('degree', 'M.Tech')} at {ed_cur.get('school', 'University')} (GPA: {ed_cur.get('gpa', 'N/A')}). {PROFILE.get('teaching_role', '')}

My engineering background aligns closely with your core stack ({matched}):

{bullets}

I have attached my tailored CV and linked my live portfolio and repositories below. I would welcome the chance to discuss how I can contribute to {job['company']}.

Best regards,
{PROFILE['full_name']}
{PROFILE['city']} | {PROFILE['phone']}
Email: {PROFILE['email']}
GitHub: {PROFILE['github']}
LinkedIn: {PROFILE['linkedin']}
Portfolio: {PROFILE['portfolio']}
"""


def build_cover_letter_tex(job: Dict[str, Any]) -> str:
    ev = job["evaluation"]
    projects = _pick_projects_for_track(ev.get("track", "ai_ml"))
    matched = _latex_escape(", ".join(ev.get("matched_skills", [])[:10]) or "Python, FastAPI, LLMs, Docker, AWS")
    title_esc = _latex_escape(job["title"])
    comp_esc = _latex_escape(job["company"])
    loc_esc = _latex_escape(job.get("location", "Remote"))

    items_tex = "\n".join(
        f"    \\item \\textbf{{{_latex_escape(p['name'])}}} (\\href{{{p['url']}}}{{Repo}}): {_latex_escape(p['summary'])}"
        for p in projects
    )

    gh_disp = _latex_escape(re.sub(r"^https?://", "", PROFILE["github"]))
    li_disp = _latex_escape(re.sub(r"^https?://", "", PROFILE["linkedin"]))

    return rf"""\documentclass[a4paper,10.5pt]{{article}}
\usepackage[T1]{{fontenc}}
\input{{glyphtounicode}}
\pdfgentounicode=1
\usepackage[margin=1.8cm, top=1.4cm, bottom=1.4cm]{{geometry}}
\usepackage{{parskip}}
\usepackage{{enumitem}}
\usepackage[usenames,dvipsnames]{{xcolor}}
\usepackage[unicode, draft=false]{{hyperref}}
\definecolor{{linkcolour}}{{rgb}}{{0,0.2,0.6}}
\hypersetup{{colorlinks,breaklinks,urlcolor=linkcolour,linkcolor=linkcolour}}
\setlength{{\parskip}}{{6pt}}
\setlist[itemize]{{noitemsep, topsep=4pt, leftmargin=1.4em}}

\begin{{document}}
\pagestyle{{empty}}

\begin{{center}}
{{\LARGE\textbf{{{PROFILE['full_name']}}}}}\\[4pt]
{{\normalsize {_latex_escape(PROFILE['education_current']['degree'])}, {_latex_escape(PROFILE['education_current']['school'])} \ \textbar\ {_latex_escape(PROFILE['city'])}}}\\[3pt]
\href{{mailto:{PROFILE['email']}}}{{{PROFILE['email']}}} \ \textbar\ {PROFILE['phone']} \ \textbar\ \href{{{PROFILE['github']}}}{{{gh_disp}}} \ \textbar\ \href{{{PROFILE['portfolio']}}}{{Portfolio}} \ \textbar\ \href{{{PROFILE['linkedin']}}}{{{li_disp}}}
\end{{center}}

\vspace{{2pt}}
\hrule
\vspace{{8pt}}

\noindent\textbf{{To:}} Hiring Team, {comp_esc}\\
\textbf{{Role:}} {title_esc} ({loc_esc})

\vspace{{4pt}}
Dear {comp_esc} Hiring Team,

I am excited to apply for the \textbf{{{title_esc}}} position. With a {_latex_escape(PROFILE['education_bachelors']['degree'])} (GPA: {_latex_escape(PROFILE['education_bachelors']['gpa'])}) and {_latex_escape(PROFILE['education_current']['degree'])} at {_latex_escape(PROFILE['education_current']['school'])} (GPA: {_latex_escape(PROFILE['education_current']['gpa'])}), I bring hands-on engineering across \textbf{{{matched}}}.

Highlights of my directly relevant work:
\begin{{itemize}}
{items_tex}
\end{{itemize}}

I have attached my 1-page tailored CV and linked my open-source repositories above. Thank you for your time and consideration---I would welcome the opportunity to discuss how I can contribute immediately to {comp_esc}.

\vspace{{6pt}}
\noindent Sincerely,\\[4pt]
\textbf{{{_latex_escape(PROFILE['full_name'])}}}\\
{_latex_escape(PROFILE['education_current']['degree'])}, {_latex_escape(PROFILE['education_current']['school'])}

\end{{document}}
"""


def _try_compile_pdf(tex_path: pathlib.Path) -> str | None:
    compiler = shutil.which("pdflatex") or shutil.which("lualatex")
    if not compiler:
        return None
    try:
        subprocess.run(
            [compiler, "-interaction=nonstopmode", "-output-directory", str(tex_path.parent), str(tex_path)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=30,
        )
        pdf_path = tex_path.with_suffix(".pdf")
        return str(pdf_path) if pdf_path.exists() else None
    except Exception:
        return None


def generate_application_packet(job: Dict[str, Any]) -> Dict[str, Any]:
    slug = job["slug"]
    packet_dir = PACKETS_DIR / slug
    packet_dir.mkdir(parents=True, exist_ok=True)

    ev = job["evaluation"]
    track = ev.get("track", "ai_ml")
    src_tex = pathlib.Path(ev["recommended_tex_path"])
    out_resume_tex = packet_dir / "resume.tex"

    # For generic archetypes supported directly by ats_resume_engine --tailor, generate tailored version
    if ats is not None and src_tex.exists():
        if track in ("ai_ml", "backend_sde", "data_scientist", "data_analyst") and track not in ("data_scientist",):
            _, tailored_report, _ = ats.tailor_resume(
                f"{job['title']}\n{job.get('description', '')}",
                job["title"],
                out_resume_tex,
                dry_run=False,
            )
            # Keep whichever scores higher on JD keywords (specialized master vs tailored)
            master_report = ats.score_tex(src_tex, f"{job['title']}\n{job.get('description', '')}")
            if (master_report.jd_match_pct or 0.0) >= (tailored_report.jd_match_pct or 0.0) and master_report.overall_score == 100:
                shutil.copyfile(src_tex, out_resume_tex)
                final_score = master_report.overall_score
            else:
                final_score = tailored_report.overall_score
        else:
            shutil.copyfile(src_tex, out_resume_tex)
            final_score = ats.score_tex(out_resume_tex, f"{job['title']}\n{job.get('description', '')}").overall_score
    else:
        final_score = ev.get("ats_score", 100)

    short_pitch = build_short_pitch(job)
    cover_txt = build_cover_letter_text(job)
    cover_tex = build_cover_letter_tex(job)

    (packet_dir / "short_pitch_400.txt").write_text(short_pitch, encoding="utf-8")
    (packet_dir / "cover_letter.txt").write_text(cover_txt, encoding="utf-8")
    cover_tex_path = packet_dir / "cover_letter.tex"
    cover_tex_path.write_text(cover_tex, encoding="utf-8")

    resume_pdf = _try_compile_pdf(out_resume_tex)
    cover_pdf = _try_compile_pdf(cover_tex_path)

    ko_md = "\n".join(f"- ⚠️ {k}" for k in ev.get("knockouts", [])) or "- ✅ None detected"
    gf_md = "\n".join(f"- ✅ {g}" for g in ev.get("green_flags", [])) or "- Standard eligibility"

    quick_md = f"""# Application Packet: {job['title']} @ {job['company']}

- **Apply Link:** {job.get('apply_url', '')}
- **Verdict:** `{ev['verdict']}` | **Fit Score:** `{ev['fit_score']}/100` | **Track:** `{track}`
- **Cross-ATS Score:** `{final_score}/100` | **JD Tech Match:** `{ev['jd_match_pct']}%`
- **Resume File (Upload to Overleaf -> PDF):** `{out_resume_tex}` (based on `{src_tex.name}`)
- **Compiled PDF:** `{resume_pdf or 'Compile resume.tex on Overleaf (or upload your latest compiled PDF for ' + src_tex.name + ')'}`

## Eligibility & Signals
{ko_md}
{gf_md}

## Matched vs. Missing Keywords
- **Matched:** `{', '.join(ev.get('matched_skills', [])) or 'General CS/Python'}`
- **Not in Profile (Do Not Fabricate):** `{', '.join(ev.get('missing_skills', [])) or 'None'}`

## Quick-Fill Credentials & Portal Answers
- **Full Name:** `{PROFILE['full_name']}`
- **Email:** `{PROFILE['email']}`
- **Phone:** `{PROFILE['phone']}`
- **Location:** `{PROFILE['location']}`
- **LinkedIn:** `{PROFILE['linkedin']}`
- **GitHub:** `{PROFILE['github']}`
- **Portfolio:** `{PROFILE['portfolio']}`
- **Current Degree GPA:** `{PROFILE.get('education_current', {}).get('gpa', 'N/A')}` (`{PROFILE.get('education_current', {}).get('dates', '')}`)
- **Undergraduate GPA:** `{PROFILE.get('education_bachelors', {}).get('gpa', 'N/A')}` (`{PROFILE.get('education_bachelors', {}).get('dates', '')}`)
- **Availability:** `{PROFILE.get('notice_period', 'Immediate')}`
- **Work Experience:** `{PROFILE.get('internship_months_industry', 'See resume')}`

## 400-Character Pitch ({len(short_pitch)}/400)
```text
{short_pitch}
```

## Tailored Cover Letter (`cover_letter.txt`)
```text
{cover_txt}
```
"""
    (packet_dir / "QUICK_FILL_PACKET.md").write_text(quick_md, encoding="utf-8")

    return {
        "packet_dir": str(packet_dir),
        "resume_tex": str(out_resume_tex),
        "resume_pdf": resume_pdf,
        "cover_letter_txt": str(packet_dir / "cover_letter.txt"),
        "cover_letter_tex": str(cover_tex_path),
        "cover_pdf": cover_pdf,
        "short_pitch": short_pitch,
        "cover_text": cover_txt,
        "ats_score": final_score,
        "source_template": src_tex.name,
    }

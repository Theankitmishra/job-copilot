"""Candidate profile & project registry with optional user JSON overrides (zero personal data in defaults)."""

from __future__ import annotations

import json
import pathlib
from typing import Any, Dict

COPILOT_DIR = pathlib.Path(__file__).resolve().parent
WORKSPACE_DIR = COPILOT_DIR.parent
PROFILE_CONFIG_PATH = COPILOT_DIR / "profile_config.json"

DEFAULT_PROFILE = {
    "full_name": "Candidate Name",
    "email": "you@example.com",
    "phone": "+1 0000000000",
    "location": "New Delhi / Bengaluru, India",
    "city": "New Delhi, India",
    "linkedin": "https://linkedin.com/in/your-handle",
    "github": "https://github.com/your-handle",
    "portfolio": "https://your-portfolio.example.com",
    "education_current": {
        "degree": "Master of Technology (M.Tech) in Computer Science",
        "school": "Your University",
        "dates": "Aug 2025 -- May 2027",
        "gpa": "8.00/10.0",
        "status": "Pursuing / Immediate",
    },
    "education_bachelors": {
        "degree": "Bachelor of Technology (B.Tech) in Computer Science",
        "school": "Your Undergraduate University",
        "dates": "Aug 2020 -- May 2024",
        "gpa": "8.20/10.0",
    },
    "work_eligibility_india": "Authorized to work in India",
    "teaching_role": "Teaching / Research Assistant or Software Engineering experience summary.",
    "internship_months_industry": "Configure your internship duration in profile_config.json",
    "notice_period": "Immediate",
}

VERIFIED_PROJECTS = {
    "multiagent": {
        "name": "Multi-Agent AI Workflow System",
        "url": "https://github.com/your-handle/multi-agent-system",
        "stack": ["Python", "LangGraph", "LangChain", "FastAPI", "Docker"],
        "summary": "Stateful multi-agent orchestration service with FastAPI and Docker.",
    },
    "aegis": {
        "name": "Agent Security Proxy & Scanner",
        "url": "https://github.com/your-handle/agent-security",
        "stack": ["Python", "MCP", "FastAPI", "AST"],
        "summary": "Runtime proxy and static analysis scanner for LLM tool calls.",
    },
    "mlops": {
        "name": "End-to-End MLOps Drift & Scoring Engine",
        "url": "https://github.com/your-handle/mlops-engine",
        "stack": ["Python", "SQL", "PyTorch", "XGBoost", "FastAPI"],
        "summary": "Production ML training and drift monitoring pipeline with automated gating.",
    },
    "cloud": {
        "name": "Cloud Infrastructure & Anomaly Pipeline",
        "url": "https://github.com/your-handle/cloud-analytics",
        "stack": ["AWS", "Terraform", "Docker", "GitHub Actions", "FastAPI", "PostgreSQL"],
        "summary": "Infrastructure-as-code cloud deployment with real-time anomaly detection.",
    },
    "shorts": {
        "name": "Media & Vision Processing Pipeline",
        "url": "https://github.com/your-handle/media-pipeline",
        "stack": ["Python", "OpenCV", "FFmpeg", "FastAPI"],
        "summary": "Automated video ingestion, transcription, and framing pipeline.",
    },
    "research": {
        "name": "LLM Research & Evaluation Benchmark",
        "url": "https://github.com/your-handle/llm-research",
        "stack": ["Python", "PyTorch", "Hugging Face", "4-bit Quantization"],
        "summary": "Quantized open-weight LLM evaluation pipeline and AST filtering.",
    },
}

SPECIALIZED_RESUMES = {
    "ai_ml": WORKSPACE_DIR / "resume.tex",
    "data_scientist": WORKSPACE_DIR / "resume_ds_ml_masters.tex",
    "data_analyst": WORKSPACE_DIR / "resume_ds_ml_masters.tex",
    "backend_sde": WORKSPACE_DIR / "resume.tex",
    "devops": WORKSPACE_DIR / "resume_arth_devops.tex",
    "agentic_security": WORKSPACE_DIR / "resume_agentic_security.tex",
    "computer_vision": WORKSPACE_DIR / "resume_novus_adas_ai.tex",
}


def load_profile_config(config_path: pathlib.Path = PROFILE_CONFIG_PATH) -> Dict[str, Any]:
    """Loads optional local profile_config.json overrides without storing personal info in defaults."""
    if not config_path.exists():
        return {"profile": dict(DEFAULT_PROFILE), "projects": dict(VERIFIED_PROJECTS), "llm": {}}
    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"profile": dict(DEFAULT_PROFILE), "projects": dict(VERIFIED_PROJECTS), "llm": {}}

    merged_profile = dict(DEFAULT_PROFILE)
    if isinstance(data.get("profile"), dict):
        merged_profile.update({k: v for k, v in data["profile"].items() if v is not None})

    merged_projects = dict(VERIFIED_PROJECTS)
    if isinstance(data.get("projects"), dict):
        merged_projects.update(data["projects"])

    llm_cfg = data.get("llm") if isinstance(data.get("llm"), dict) else {}
    return {"profile": merged_profile, "projects": merged_projects, "llm": llm_cfg}


_LOADED_CFG = load_profile_config()
PROFILE: Dict[str, Any] = _LOADED_CFG["profile"]
VERIFIED_PROJECTS = _LOADED_CFG["projects"]
LLM_OVERRIDES: Dict[str, Any] = _LOADED_CFG["llm"]

"""Provider-agnostic LLM client supporting Open-Weight Models (Groq, OpenRouter, Ollama), OpenAI, Gemini, Anthropic Claude, or Zero-Key Heuristic Mode."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, Optional

PROVIDER_DEFAULTS: Dict[str, Dict[str, str]] = {
    "none": {
        "label": "Built-in Heuristic Engine (No API Key)",
        "model": "heuristic-v1",
        "base_url": "",
        "env_key": "",
    },
    "groq": {
        "label": "Groq (Open Models: Llama 3.3 / Qwen)",
        "model": "llama-3.3-70b-versatile",
        "base_url": "https://api.groq.com/openai/v1/chat/completions",
        "env_key": "GROQ_API_KEY",
    },
    "openrouter": {
        "label": "OpenRouter (Qwen 2.5 / Llama / DeepSeek / Any)",
        "model": "qwen/qwen-2.5-72b-instruct",
        "base_url": "https://openrouter.ai/api/v1/chat/completions",
        "env_key": "OPENROUTER_API_KEY",
    },
    "ollama": {
        "label": "Ollama (100% Local Open Weights)",
        "model": "qwen2.5:7b",
        "base_url": "http://localhost:11434/v1/chat/completions",
        "env_key": "",
    },
    "openai": {
        "label": "OpenAI / Custom Compatible",
        "model": "gpt-4o-mini",
        "base_url": "https://api.openai.com/v1/chat/completions",
        "env_key": "OPENAI_API_KEY",
    },
    "gemini": {
        "label": "Google Gemini API",
        "model": "gemini-2.5-flash",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/models",
        "env_key": "GEMINI_API_KEY",
    },
    "anthropic": {
        "label": "Anthropic Claude API",
        "model": "claude-sonnet-4-20250514",
        "base_url": "https://api.anthropic.com/v1/messages",
        "env_key": "ANTHROPIC_API_KEY",
    },
}


@dataclass
class LLMConfig:
    provider: str = "none"
    model: str = ""
    api_key: str = ""
    base_url: str = ""


def resolve_llm_config(overrides: Optional[Dict[str, Any]] = None) -> LLMConfig:
    ov = overrides or {}
    provider = (ov.get("provider") or os.environ.get("LLM_PROVIDER") or "").strip().lower()

    if not provider:
        for cand, meta in PROVIDER_DEFAULTS.items():
            env_name = meta.get("env_key", "")
            if env_name and os.environ.get(env_name):
                provider = cand
                break
        if not provider:
            provider = "none"

    if provider not in PROVIDER_DEFAULTS:
        provider = "openai"

    defaults = PROVIDER_DEFAULTS[provider]
    model = (ov.get("model") or os.environ.get("LLM_MODEL") or defaults["model"]).strip()
    base_url = (ov.get("base_url") or os.environ.get("LLM_BASE_URL") or defaults["base_url"]).strip()
    env_key_name = defaults.get("env_key", "")
    api_key = (
        ov.get("api_key")
        or os.environ.get("LLM_API_KEY")
        or (os.environ.get(env_key_name) if env_key_name else "")
        or ""
    ).strip()

    return LLMConfig(provider=provider, model=model, api_key=api_key, base_url=base_url)


def build_provider_request(
    cfg: LLMConfig,
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.3,
    max_tokens: int = 900,
) -> Dict[str, Any]:
    """Builds HTTP URL, headers, and JSON body for the selected provider."""
    p = cfg.provider.lower()
    if p == "gemini":
        url = f"{cfg.base_url.rstrip('/')}/{cfg.model}:generateContent?key={cfg.api_key}"
        headers = {"Content-Type": "application/json"}
        body = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
        }
        return {"url": url, "headers": headers, "body": body, "kind": "gemini"}

    if p == "anthropic":
        headers = {
            "Content-Type": "application/json",
            "x-api-key": cfg.api_key,
            "anthropic-version": "2023-06-01",
        }
        body = {
            "model": cfg.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        return {"url": cfg.base_url, "headers": headers, "body": body, "kind": "anthropic"}

    # OpenAI-compatible (Groq, OpenRouter, Ollama, OpenAI, Custom)
    headers = {"Content-Type": "application/json"}
    if cfg.api_key:
        headers["Authorization"] = f"Bearer {cfg.api_key}"
    elif p == "ollama":
        headers["Authorization"] = "Bearer ollama"
    body = {
        "model": cfg.model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    return {"url": cfg.base_url, "headers": headers, "body": body, "kind": "openai_compat"}


def extract_provider_text(kind: str, payload: Dict[str, Any]) -> str:
    if kind == "gemini":
        cands = payload.get("candidates") or []
        parts = ((cands[0].get("content") or {}).get("parts") or []) if cands else []
        return "".join(p.get("text", "") for p in parts).strip()
    if kind == "anthropic":
        blocks = payload.get("content") or []
        return "".join(b.get("text", "") for b in blocks if b.get("type") == "text").strip()
    choices = payload.get("choices") or []
    if not choices:
        return ""
    msg = choices[0].get("message") or {}
    return str(msg.get("content", "")).strip()


def call_llm(
    system_prompt: str,
    user_prompt: str,
    config: Optional[LLMConfig] = None,
    timeout: int = 30,
) -> Optional[str]:
    """Calls any configured provider cleanly; returns None in 'none' mode or missing key."""
    cfg = config or resolve_llm_config()
    if cfg.provider == "none":
        return None
    if cfg.provider != "ollama" and not cfg.api_key:
        return None

    spec = build_provider_request(cfg, system_prompt, user_prompt)
    data = json.dumps(spec["body"]).encode("utf-8")
    req = urllib.request.Request(spec["url"], data=data, headers=spec["headers"], method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        return extract_provider_text(spec["kind"], raw)
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError):
        return None

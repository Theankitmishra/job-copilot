# Job Command Center

**Model-agnostic automated job search, zero-fabrication resume router, and Awwwards-inspired editorial cockpit.**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-jobcopilot--alpha.vercel.app-E8092B?style=for-the-badge)](https://jobcopilot-alpha.vercel.app)
[![Models](https://img.shields.io/badge/AI%20Engines-Groq%20%7C%20Qwen%20%7C%20Ollama%20%7C%20Gemini%20%7C%20OpenAI%20%7C%20Claude-F7E363?style=for-the-badge&labelColor=09090B)](https://jobcopilot-alpha.vercel.app)
[![Zero Key Mode](https://img.shields.io/badge/Offline%20Mode-Zero%20API%20Key%20Required-5EFF88?style=for-the-badge&labelColor=09090B)](#supported-ai-providers--open-models)

Unlike Claude-only job copilot scripts, **Job Command Center lets anyone plug in their own resume, API keys, and any open-weight or proprietary model** — or run 100% locally with zero API keys.

---

## Interactive Walkthrough

> **Watch it in action:** Hero Spotlight Deck, scroll-triggered editorial feed, **`⚙ Setup`** (BYOK Resume + 8 AI providers), **`✨ Tailor JD`**, and **Noir / Crimson / Studio** live theme switching.

![Job Command Center Walkthrough](assets/demo_walkthrough.gif)

* **Try the live web app:** [https://jobcopilot-alpha.vercel.app](https://jobcopilot-alpha.vercel.app)
* **Full 4K UHD Walkthrough Video (`3840×2400` · 60fps MP4):** [assets/demo_walkthrough_4k.mp4](assets/demo_walkthrough_4k.mp4)
* **4K Hero Capture:** [assets/hero_preview_4k.png](assets/hero_preview_4k.png)

---

## Three Live Awwwards Themes (Zero Cyan)

Toggle between **`Noir`** (Carlos Sainz dark telemetry), **`Crimson`** (oxblood editorial), and **`Studio`** (Premotio warm plaster) right from the top navigation pill:

![Three Live Awwwards Themes — Noir, Crimson, Studio](assets/themes_gallery_4k.png)

---

## Multi-Location Choices & Filtering

Both the live dashboard UI and the local evaluation engine support filtering across multiple cities and regions:

* **Dashboard Location Filter Dropdown:** `All Locations`, `Delhi NCR (Gurgaon / Noida / Delhi)`, `Bengaluru / Karnataka`, `Hyderabad / Pune / Mumbai / Chennai`, `All India`, `Remote / Global`, and `US / UK / Europe / International`.
* **Local Scraper & Proximity Scoring (`scraper.py` · `evaluator.py`):** Pulls live roles from Greenhouse, Lever, Ashby, and Remotive across Delhi NCR (`+18` priority boost), Indian tech hubs (`+13`), and Global Remote (`+8`) while filtering out unrelated onsite restrictions automatically.

---

## Architecture Overview

```mermaid
flowchart LR
    A["Public ATS Boards\n(Greenhouse · Lever · Ashby · Remotive)\n+ Manual JD URL / Paste"] --> B["Prompt-Injection & SSRF Guard\n(guard.py · url_fetcher.py)"]
    B --> C["Fit Evaluator & Track Router\n(Proximity · Knockouts · 100/100 CV)"]
    C --> D{"AI Engine Choice\n(BYOK / Local / Cloud)"}
    D -->|"Zero Key"| E["Built-in Heuristic Engine"]
    D -->|"Open Weights"| F["Groq (Llama 3.3) · OpenRouter (Qwen 2.5) · Ollama Local"]
    D -->|"Proprietary / Custom"| G["Gemini · OpenAI · Claude · Custom URL"]
    E & F & G --> H["Editorial Dashboard UI\n(Noir / Crimson / Studio + Auto-Hide Checkpoints)"]
```

---

## How to Run (Choose Your Path)

### Path A — Use Live in Your Browser (30 Seconds, Zero Install)
1. Open **[https://jobcopilot-alpha.vercel.app](https://jobcopilot-alpha.vercel.app)**.
2. Click **`⚙ Setup`** in the top bar:
   * Paste your own **Name, Email, GitHub, LinkedIn, Portfolio**, and **Resume Text** (or click **Import File** to load `.txt` / `.md` / `.tex`).
   * Choose your **AI Provider** (Built-in Heuristic Engine, Groq, OpenRouter, Ollama, Gemini, OpenAI, Claude, or Custom) and paste your API key (*stored strictly in browser `localStorage`*).
3. Click **`✨ Tailor JD`** to score any job description and generate a **400-character hiring pitch** + **tailored cover letter**.
4. Click **`Apply ↗`** or **`✓ Done`** on any card to automatically hide finished applications from your daily queue (with 1-click Undo).

---

### Path B — Run Locally for Automated Daily Scraping & LaTeX/PDF Packets

1. **Clone & initialize your private config (git-ignored):**
   ```bash
   git clone git@github.com:Theankitmishra/job-copilot.git
   cd job-copilot
   python3 -m cli init   # or from repo parent: python3 -m job_copilot.cli init
   ```
   Edit the generated `profile_config.json` with your details, projects, and optional LLM settings (`.gitignore` prevents committing `profile_config.json`, `.env`, `jobs_db.json`, or `dashboard.html`).

2. **Optional — Install PDF verification support (`pymupdf`):**
   ```bash
   pip install -r requirements-local.txt
   ```

3. **Fetch fresh roles, score matches & generate packets:**
   ```bash
   # Pull latest jobs, prioritize your location/skills, and generate dashboard.html
   python3 -m job_copilot.cli top10 --refresh

   # Or add any single job posting manually
   python3 -m job_copilot.cli add \
     --title "AI Engineer" \
     --company "Acme AI" \
     --url "https://example.com/jobs/1" \
     --jd-file jd.txt
   ```

4. **Open your personal `dashboard.html`** locally — all links in the sticky `[CREDENTIALS]` dock and tailored cover letters use your local `profile_config.json`.

---

### Path C — Deploy Your Own Copy to Vercel
1. Fork this repository (`Theankitmishra/job-copilot`) or run inside the folder:
   ```bash
   npx vercel --prod
   ```
2. Optional server environment variables (if you want pre-configured AI on your Vercel URL instead of visitor BYOK):
   ```env
   LLM_PROVIDER=groq
   LLM_MODEL=llama-3.3-70b-versatile
   LLM_API_KEY=your_key_here
   ```

---

## Supported AI Providers & Open Models

| Provider | Default Model | Auth Required | Where It Runs |
| --- | --- | --- | --- |
| **Built-in Heuristic Engine** | `heuristic-v1` | **None** | Browser & CLI offline |
| **Groq** (Open Weights) | `llama-3.3-70b-versatile` | `GROQ_API_KEY` | Browser / `/api/tailor` / CLI |
| **OpenRouter** (Open Weights) | `qwen/qwen-2.5-72b-instruct` | `OPENROUTER_API_KEY` | Browser / `/api/tailor` / CLI |
| **Ollama** (Local Open Weights) | `qwen2.5:7b` / `llama3.1:8b` | **None** | Local machine (`localhost:11434`) |
| **Google Gemini** | `gemini-2.5-flash` | `GEMINI_API_KEY` | Browser / `/api/tailor` / CLI |
| **OpenAI** | `gpt-4o-mini` | `OPENAI_API_KEY` | Browser / `/api/tailor` / CLI |
| **Anthropic Claude** | `claude-sonnet-4-20250514` | `ANTHROPIC_API_KEY` | Browser / `/api/tailor` / CLI |
| **Custom Endpoint** | *Any model ID* | Optional Bearer token | Browser / `/api/tailor` / CLI |

---

## Keyboard Shortcuts & UI Features
* **`⌘K` / `Ctrl + K`**: Instant Command Palette across all roles, companies, and locations.
* **Three Live Themes**: Toggle **`Noir`** (`#070709` + `#E8092B`), **`Crimson`** (`#240408`), and **`Studio`** (`#EEECE6`) from the navbar.
* **Three Feed Densities**: Switch between **Editorial** (staggered magazine grid), **Compact**, and **Table** views.

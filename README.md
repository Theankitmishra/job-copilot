# Job Command Center — Multi-Model Open-Source Job Copilot

An automated job discovery, zero-fabrication resume router, and application packet generator with an Awwwards-inspired editorial dashboard.

Unlike Claude-only job search tools, **Job Command Center is model- and provider-agnostic** — bring **any** open-weight or proprietary model (or run 100% free with zero API keys):

| Provider | Default Model | Notes |
| --- | --- | --- |
| **Built-in Heuristic Engine** | `heuristic-v1` | Zero API key, offline, instant |
| **Groq** (Open Weights) | `llama-3.3-70b-versatile` | Fast open-model inference + free tier |
| **OpenRouter** (Open Weights) | `qwen/qwen-2.5-72b-instruct` | Qwen 2.5, Llama 3.3, DeepSeek, Mistral |
| **Ollama** (Local Open Weights) | `qwen2.5:7b` / `llama3.1:8b` | 100% private local GPU/CPU |
| **Google Gemini** | `gemini-2.5-flash` | Native Gemini REST adapter |
| **OpenAI / Custom Compatible** | `gpt-4o-mini` | Any `/v1/chat/completions` base URL |
| **Anthropic Claude** | `claude-sonnet-4-20250514` | Native Messages API support |

---

## Quick Start for Any User (GitHub / Local)

1. **Create your own profile config:**
   ```bash
   python3 -m job_copilot.cli init
   ```
   Edit `profile_config.json` (ignored by git) with your name, contact info, education, verified projects, and preferred LLM settings — **or configure everything directly inside the web UI via the `⚙ Setup` button** (uploads `.txt`/`.md`/`.tex` resumes right in the browser and stores API keys strictly in `localStorage`).

2. **Fetch live jobs & build your dashboard:**
   ```bash
   python3 -m job_copilot.cli top10 --refresh
   ```

3. **Add any manual job URL or JD:**
   ```bash
   python3 -m job_copilot.cli add --title "AI Engineer" --company "Acme" --url "https://..." --jd-file jd.txt
   ```

---

## Deploying Standalone to Vercel (From This Folder Only)

This folder (`job_copilot/`) includes `index.html`, `styles.css`, `vercel.json`, and `api/tailor.js`.

```bash
cd job_copilot
npx vercel --prod
```

- When deploying on Vercel, visitors can click **`⚙ Setup`** in the top navbar to enter their own resume text, choose any AI provider (`Groq / Llama 3.3`, `OpenRouter / Qwen 2.5`, `Gemini`, `OpenAI`, `Claude`, `Ollama`, or `Custom`), and paste their own API key (`BYOK` — saved only in browser `localStorage`).
- Optionally set server-side defaults in Vercel Environment Variables (`LLM_PROVIDER`, `LLM_MODEL`, `LLM_API_KEY`).

// Vercel Serverless Multi-Provider AI Endpoint (Bring Your Own Key or Server Env Vars)
// Supports: Groq (Open Models), OpenRouter (Qwen/Llama/DeepSeek), OpenAI, Google Gemini, Anthropic Claude

const PROVIDERS = {
  groq: {
    kind: "openai",
    url: "https://api.groq.com/openai/v1/chat/completions",
    defaultModel: "llama-3.3-70b-versatile",
    envKey: "GROQ_API_KEY",
  },
  openrouter: {
    kind: "openai",
    url: "https://openrouter.ai/api/v1/chat/completions",
    defaultModel: "qwen/qwen-2.5-72b-instruct",
    envKey: "OPENROUTER_API_KEY",
  },
  openai: {
    kind: "openai",
    url: "https://api.openai.com/v1/chat/completions",
    defaultModel: "gpt-4o-mini",
    envKey: "OPENAI_API_KEY",
  },
  gemini: {
    kind: "gemini",
    url: "https://generativelanguage.googleapis.com/v1beta/models",
    defaultModel: "gemini-2.5-flash",
    envKey: "GEMINI_API_KEY",
  },
  anthropic: {
    kind: "anthropic",
    url: "https://api.anthropic.com/v1/messages",
    defaultModel: "claude-sonnet-4-20250514",
    envKey: "ANTHROPIC_API_KEY",
  },
  custom: {
    kind: "openai",
    url: "",
    defaultModel: "gpt-4o-mini",
    envKey: "LLM_API_KEY",
  },
};

module.exports = async function handler(req, res) {
  if (req.method !== "POST") {
    return res.status(405).json({ error: "Method not allowed. Use POST." });
  }

  try {
    const body = typeof req.body === "string" ? JSON.parse(req.body) : (req.body || {});
    const provider = String(body.provider || process.env.LLM_PROVIDER || "groq").toLowerCase();
    const spec = PROVIDERS[provider] || PROVIDERS.custom;

    const apiKey = String(
      body.apiKey || process.env.LLM_API_KEY || (spec.envKey ? process.env[spec.envKey] : "") || ""
    ).trim();
    const model = String(body.model || process.env.LLM_MODEL || spec.defaultModel).trim();
    const baseUrl = String(body.baseUrl || process.env.LLM_BASE_URL || spec.url).trim();

    if (!apiKey) {
      return res.status(400).json({ error: `Missing API key for provider '${provider}'.` });
    }
    if (!baseUrl) {
      return res.status(400).json({ error: "Missing endpoint baseUrl for custom provider." });
    }

    const systemPrompt = String(
      body.systemPrompt ||
        "You are a precise technical career copilot. Never invent experience or metrics. Output plain clean text."
    );
    const userPrompt = String(body.userPrompt || "").slice(0, 14000);
    if (!userPrompt) {
      return res.status(400).json({ error: "Missing userPrompt." });
    }

    let text = "";
    if (spec.kind === "gemini") {
      const endpoint = `${baseUrl.replace(/\/$/, "")}/${encodeURIComponent(model)}:generateContent?key=${encodeURIComponent(apiKey)}`;
      const r = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          systemInstruction: { parts: [{ text: systemPrompt }] },
          contents: [{ role: "user", parts: [{ text: userPrompt }] }],
          generationConfig: { temperature: 0.35, maxOutputTokens: 900 },
        }),
      });
      const json = await r.json();
      if (!r.ok) return res.status(r.status).json({ error: json?.error?.message || "Gemini error" });
      text = (json?.candidates?.[0]?.content?.parts || []).map((p) => p.text || "").join("").trim();
    } else if (spec.kind === "anthropic") {
      const r = await fetch(baseUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "x-api-key": apiKey,
          "anthropic-version": "2023-06-01",
        },
        body: JSON.stringify({
          model,
          max_tokens: 900,
          temperature: 0.35,
          system: systemPrompt,
          messages: [{ role: "user", content: userPrompt }],
        }),
      });
      const json = await r.json();
      if (!r.ok) return res.status(r.status).json({ error: json?.error?.message || "Anthropic error" });
      text = (json?.content || []).filter((b) => b.type === "text").map((b) => b.text || "").join("").trim();
    } else {
      const r = await fetch(baseUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${apiKey}`,
        },
        body: JSON.stringify({
          model,
          temperature: 0.35,
          max_tokens: 900,
          messages: [
            { role: "system", content: systemPrompt },
            { role: "user", content: userPrompt },
          ],
        }),
      });
      const json = await r.json();
      if (!r.ok) return res.status(r.status).json({ error: json?.error?.message || "Provider error" });
      text = String(json?.choices?.[0]?.message?.content || "").trim();
    }

    return res.status(200).json({ provider, model, text });
  } catch (err) {
    return res.status(500).json({ error: err?.message || "Server error" });
  }
}

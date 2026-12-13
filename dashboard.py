"""Awwwards-grade Job Command Center (Asymmetric Editorial Split + Scroll-Driven Motion)."""

from __future__ import annotations

import json
import pathlib
import shutil
from typing import Any, Dict, List

try:
    from job_copilot.drafter import build_cover_letter_text, build_short_pitch
    from job_copilot.profile import DEFAULT_PROFILE, PROFILE
except ImportError:
    from drafter import build_cover_letter_text, build_short_pitch
    from profile import DEFAULT_PROFILE, PROFILE

COPILOT_DIR = pathlib.Path(__file__).resolve().parent
DASHBOARD_PATH = COPILOT_DIR / "dashboard.html"
INDEX_PATH = COPILOT_DIR / "index.html"
STYLES_PATH = COPILOT_DIR / "styles.css"

_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" data-theme="noir">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>JOB COMMAND CENTER</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Instrument+Serif:ital@0;1&family=Inter+Tight:wght@400;500;600;700&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="styles.css" />
</head>
<body>
<div class="scroll-progress-bar" aria-hidden="true"></div>

<div class="ticker-bar mono" aria-hidden="true">
  <div class="ticker-track">
    <span class="ticker-item"><span class="ticker-dot"></span> <span class="ticker-gold">TELEMETRY ACTIVE</span> DELHI NCR · INDIA REMOTE PRIORITY</span>
    <span class="ticker-item"><span class="ticker-dot"></span> CROSS-ATS CALIBRATION 100/100 · ZERO FABRICATION</span>
    <span class="ticker-item"><span class="ticker-dot"></span> <span class="ticker-gold">CHECKPOINT MODE</span> CLICK APPLY ↗ TO AUTO-HIDE</span>
    <span class="ticker-item"><span class="ticker-dot"></span> PRESS ⌘K / CTRL+K FOR INSTANT ROLE JUMP</span>
    <span class="ticker-item"><span class="ticker-dot"></span> <span class="ticker-gold">TELEMETRY ACTIVE</span> DELHI NCR · INDIA REMOTE PRIORITY</span>
    <span class="ticker-item"><span class="ticker-dot"></span> CROSS-ATS CALIBRATION 100/100 · ZERO FABRICATION</span>
    <span class="ticker-item"><span class="ticker-dot"></span> <span class="ticker-gold">CHECKPOINT MODE</span> CLICK APPLY ↗ TO AUTO-HIDE</span>
    <span class="ticker-item"><span class="ticker-dot"></span> PRESS ⌘K / CTRL+K FOR INSTANT ROLE JUMP</span>
  </div>
</div>

<div class="edge-ruler" aria-hidden="true"></div>
<div class="scroll-needle" id="scrollNeedle" aria-hidden="true"></div>

<div class="shell">
  <nav class="top-pill">
    <div class="brand">
      <span class="brand-mark mono">JC</span>
      <span>JOB COMMAND</span>
      <span class="mono" style="color:var(--hairline-strong);">/</span>
      <span class="mono" style="font-size:11px;color:var(--muted);" id="hudCount">READY</span>
    </div>
    <div class="nav-pills">
      <button class="nav-btn active" id="tab_TODO_APPLY" onclick="setTab('TODO_APPLY', this)">To Apply</button>
      <button class="nav-btn" id="tab_TODO_ALL" onclick="setTab('TODO_ALL', this)">Incl. Stretch</button>
      <button class="nav-btn" id="tab_DONE" onclick="setTab('DONE', this)">Applied</button>
      <button class="nav-btn" id="tab_SKIP_KNOCKOUT" onclick="setTab('SKIP_KNOCKOUT', this)">Filtered</button>
    </div>
    <div class="nav-right">
      <button class="cmd-btn mono" onclick="openTailor()">✨ Tailor JD</button>
      <button class="pill-btn mono" onclick="openSetup()">⚙ Setup</button>
      <button class="cmd-btn mono" onclick="openCmd()">Search <span class="kbd">⌘K</span></button>
      <button class="pill-btn mono" onclick="exportSync()">Sync</button>
      <button class="pill-btn mono" id="themeBtn" onclick="cycleTheme()">Theme: Noir</button>
    </div>
  </nav>

  <!-- Stage 1: Full-Bleed Editorial Hero + Interactive Spotlight Deck -->
  <section class="hero-stage">
    <div class="hero-watermark mono" aria-hidden="true">2026</div>
    <div class="hero-copy">
      <span class="hud-tag mono"><span class="live-dot"></span> [DELHI NCR · INDIA REMOTE · 100/100 ATS ENGINE]</span>
      <h1>
        Opportunity<br />
        <span class="serif-it">telemetry</span> deck.
      </h1>
      <div class="hero-sub">Asymmetric application cockpit tailored to your verified M.Tech CSE &amp; AI/ML profile. Click <strong>Apply ↗</strong> or <strong>✓ Done</strong> to glide finished postings out of your daily queue.</div>
    </div>

    <div class="spotlight-card" id="spotlightBox"></div>
  </section>

  <!-- Stage 2: Sticky Left Telemetry Rail + Staggered Scrolling Feed -->
  <div class="workspace-split">
    <aside class="rail">
      <div class="rail-panel">
        <div class="rail-title mono"><span>[01] PIPELINE TELEMETRY</span><span id="progressPct" style="color:var(--ok);">0%</span></div>
        <div class="rail-ring-row">
          <div>
            <div style="font-size:14px;font-weight:600;">Daily Progress</div>
            <div style="font-size:11.5px;color:var(--muted);">20-slot application matrix</div>
          </div>
          <div class="ring-wrap">
            <svg class="ring-svg" viewBox="0 0 62 62">
              <circle class="ring-bg" cx="31" cy="31" r="26"></circle>
              <circle class="ring-fg" id="ringFg" cx="31" cy="31" r="26"></circle>
            </svg>
            <div class="ring-label mono" id="ringPct">0%</div>
          </div>
        </div>
        <div class="rail-kpis">
          <div class="rkpi">
            <div class="rkpi-v mono" id="statTodo" style="color:var(--ok);">0</div>
            <div class="rkpi-k mono">OPEN</div>
          </div>
          <div class="rkpi">
            <div class="rkpi-v mono" id="statApplyNow" style="color:var(--accent);">0</div>
            <div class="rkpi-k mono">TOP FIT</div>
          </div>
          <div class="rkpi">
            <div class="rkpi-v mono" id="statDone" style="color:var(--accent-2);">0</div>
            <div class="rkpi-k mono">DONE</div>
          </div>
        </div>
        <div class="streak-grid" id="streakGrid"></div>
      </div>

      <div class="rail-panel">
        <div class="rail-title mono"><span>[02] FILTER &amp; LAYOUT</span><span>100/100</span></div>
        <input class="search-in" type="search" id="searchBox" placeholder="Role, company, city, skill..." oninput="render()" />
        <select class="f-select" id="locFilter" onchange="render()">
          <option value="ALL">All Locations</option>
          <option value="NCR">Delhi NCR (Gurgaon / Noida / Delhi)</option>
          <option value="BLR">Bengaluru / Karnataka</option>
          <option value="SOUTH_WEST">Hyderabad / Pune / Mumbai / Chennai</option>
          <option value="INDIA">All India</option>
          <option value="REMOTE">Remote / Global</option>
          <option value="INTL">US / UK / Europe / International</option>
        </select>
        <select class="f-select" id="trackFilter" onchange="render()">
          <option value="ALL">All Tracks</option>
          <option value="ai_ml">AI / ML &amp; GenAI</option>
          <option value="data_scientist">Data Science / MLOps</option>
          <option value="devops">Cloud &amp; DevOps</option>
          <option value="computer_vision">Computer Vision / ADAS</option>
          <option value="agentic_security">Agentic Security</option>
          <option value="backend_sde">Backend Python</option>
        </select>
        <div class="seg">
          <button id="vEdBtn" class="active" onclick="setView('editorial')">Editorial</button>
          <button id="vCompBtn" onclick="setView('compact')">Compact</button>
          <button id="vTableBtn" onclick="setView('table')">Table</button>
        </div>
        <button class="reset-btn mono" onclick="resetFilters()">Reset All Filters</button>
      </div>
    </aside>

    <section>
      <div class="feed-head">
        <div>
          <span class="mono" style="font-size:11px;color:var(--muted);letter-spacing:0.08em;">[LIVE ROLE FEED]</span>
          <h2 id="feedTitle">Recommended Applications</h2>
        </div>
        <span class="mono" style="font-size:11.5px;color:var(--muted);" id="feedCount">0 ROLES</span>
      </div>
      <main id="jobsContainer" class="editorial-grid stagger-on"></main>
    </section>
  </div>
</div>

<div class="dock">
  <span class="dock-tag mono">[CREDENTIALS]</span>
  <button class="btn-ghost" onclick="copyText(getActiveProfile().email, 'Email')">Email</button>
  <button class="btn-ghost" onclick="copyText(getActiveProfile().phone, 'Phone')">Phone</button>
  <button class="btn-ghost" onclick="copyText(getActiveProfile().github, 'GitHub')">GitHub</button>
  <button class="btn-ghost" onclick="copyText(getActiveProfile().linkedin, 'LinkedIn')">LinkedIn</button>
  <button class="btn-ghost" onclick="copyText(getActiveProfile().portfolio, 'Portfolio')">Portfolio</button>
  <button class="btn-ghost mono" onclick="copyText(getActiveProfile().gpa || '7.72', 'GPA')">GPA</button>
</div>

<div class="backdrop" id="detailModal" onclick="if(event.target===this) closeModal()">
  <div class="modal">
    <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:12px;">
      <div>
        <span class="hud-tag mono" id="mSub">[ROLE DETAIL]</span>
        <h2 style="margin:0; font-size:23px; letter-spacing:-0.02em;" id="mTitle"></h2>
      </div>
      <button class="pill-btn mono" onclick="closeModal()">ESC ✕</button>
    </div>
    <div class="modal-specs" id="mSpecs"></div>
    <div style="display:flex; justify-content:space-between; align-items:center; margin-top:12px;">
      <strong style="font-size:13px;">400-Character Pitch</strong>
      <button class="btn-ghost" id="mCopyPitch">Copy Pitch</button>
    </div>
    <pre class="copy-box" id="mPitch"></pre>
    <div style="display:flex; justify-content:space-between; align-items:center; margin-top:14px; gap:8px; flex-wrap:wrap;">
      <strong style="font-size:13px;">Tailored Cover Letter</strong>
      <div style="display:flex; gap:6px; flex-wrap:wrap;">
        <button class="accent-pill" id="mAiRewrite">✨ AI Rewrite</button>
        <button class="btn-ghost" id="mCopyCover">Copy Cover Letter</button>
      </div>
    </div>
    <pre class="copy-box" id="mCover"></pre>
  </div>
</div>

<!-- BYOK Resume & Multi-Model Provider Setup Modal (For GitHub / Open-Source Users) -->
<div class="backdrop" id="setupModal" onclick="if(event.target===this) closeSetup()">
  <div class="modal">
    <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:12px;">
      <div>
        <span class="hud-tag mono">[OPEN CONFIG · GITHUB &amp; BYOK]</span>
        <h2 style="margin:0; font-size:22px;">Resume, Credentials &amp; AI Model</h2>
      </div>
      <button class="pill-btn mono" onclick="closeSetup()">ESC ✕</button>
    </div>

    <div class="form-grid">
      <div class="field">
        <label class="mono">AI Provider (Not Locked to Claude)</label>
        <select id="cfgProvider" onchange="onProviderChange()">
          <option value="none">Built-in Heuristic Engine (No API Key)</option>
          <option value="groq">Groq (Open Models: Llama 3.3 / Qwen)</option>
          <option value="openrouter">OpenRouter (Qwen 2.5 / Llama / DeepSeek)</option>
          <option value="ollama">Ollama (100% Local Open Weights)</option>
          <option value="gemini">Google Gemini</option>
          <option value="openai">OpenAI</option>
          <option value="anthropic">Anthropic Claude</option>
          <option value="custom">Custom OpenAI-Compatible Endpoint</option>
        </select>
      </div>
      <div class="field">
        <label class="mono">Model Name</label>
        <input id="cfgModel" placeholder="e.g. llama-3.3-70b-versatile" />
      </div>
      <div class="field">
        <label class="mono">API Key (Stored Only in Browser)</label>
        <input id="cfgKey" type="password" placeholder="Optional for Built-in / Ollama" />
      </div>
      <div class="field">
        <label class="mono">Base Endpoint URL</label>
        <input id="cfgUrl" placeholder="Auto-filled per provider" />
      </div>

      <div class="field"><label class="mono">Full Name</label><input id="uName" /></div>
      <div class="field"><label class="mono">Email</label><input id="uEmail" /></div>
      <div class="field"><label class="mono">Phone</label><input id="uPhone" /></div>
      <div class="field"><label class="mono">GitHub URL</label><input id="uGithub" /></div>
      <div class="field"><label class="mono">LinkedIn URL</label><input id="uLinkedin" /></div>
      <div class="field"><label class="mono">Portfolio / Website</label><input id="uPortfolio" /></div>

      <div class="field full">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <label class="mono">Resume / Verified Experience Text (Or Upload .txt / .md / .tex)</label>
          <label class="btn-ghost mono" style="cursor:pointer;padding:3px 10px;">
            Import File
            <input type="file" accept=".txt,.md,.tex,.json" style="display:none;" onchange="importResumeFile(event)" />
          </label>
        </div>
        <textarea id="uResume" placeholder="Paste your resume summary, verified projects, and skills so AI tailoring stays 100% grounded..."></textarea>
      </div>
    </div>

    <div class="ai-bar">
      <div style="display:flex; gap:6px; flex-wrap:wrap;">
        <button class="btn-ghost mono" onclick="downloadProfileJson()">Export profile_config.json</button>
        <button class="btn-ghost mono" onclick="resetSetup()">Reset to Defaults</button>
      </div>
      <button class="accent-pill" onclick="saveSetup()">Save Config &amp; Apply</button>
    </div>
  </div>
</div>

<!-- Live Paste-JD Scoring & AI Tailor Modal -->
<div class="backdrop" id="tailorModal" onclick="if(event.target===this) closeTailor()">
  <div class="modal">
    <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:12px;">
      <div>
        <span class="hud-tag mono" id="tActiveAi">[ENGINE: BUILT-IN HEURISTIC]</span>
        <h2 style="margin:0; font-size:22px;">Paste Any JD → Tailor Packet</h2>
      </div>
      <button class="pill-btn mono" onclick="closeTailor()">ESC ✕</button>
    </div>

    <div class="form-grid">
      <div class="field"><label class="mono">Role Title</label><input id="tRole" placeholder="e.g. AI Engineer" /></div>
      <div class="field"><label class="mono">Company</label><input id="tCompany" placeholder="e.g. Level AI" /></div>
      <div class="field full">
        <label class="mono">Job Description Text</label>
        <textarea id="tJd" placeholder="Paste the job description here..."></textarea>
      </div>
    </div>

    <div class="ai-bar">
      <span class="mono" style="font-size:11px;color:var(--muted);" id="tMatchInfo">Ready to match against active resume</span>
      <button class="accent-pill" id="tRunBtn" onclick="runTailorJD()">✨ Score &amp; Generate</button>
    </div>

    <div id="tResultArea" style="display:none; margin-top:14px;">
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <strong style="font-size:13px;">400-Char Pitch</strong>
        <button class="btn-ghost" onclick="copyText(document.getElementById('tPitchOut').textContent, 'Pitch')">Copy Pitch</button>
      </div>
      <pre class="copy-box" id="tPitchOut"></pre>
      <div style="display:flex; justify-content:space-between; align-items:center; margin-top:10px;">
        <strong style="font-size:13px;">Tailored Cover Letter</strong>
        <button class="btn-ghost" onclick="copyText(document.getElementById('tCoverOut').textContent, 'Cover Letter')">Copy Cover</button>
      </div>
      <pre class="copy-box" id="tCoverOut"></pre>
    </div>
  </div>
</div>

<div class="backdrop" id="cmdModal" onclick="if(event.target===this) closeCmd()">
  <div class="modal cmd-modal">
    <input class="cmd-input" id="cmdInput" placeholder="Jump to job, company, city (e.g. Gurgaon, Entrupy, Level AI)..." oninput="renderCmd()" />
    <div id="cmdResults"></div>
  </div>
</div>

<div id="toast"></div>

<script>
const JOBS = __JOBS_JSON__;
const PROFILE = __PROFILE_JSON__;
const STATE_KEY = 'ankit_job_checkpoints_v2';
const THEME_KEY = 'ankit_copilot_theme_v3';
const THEMES = ['noir', 'crimson', 'studio'];
const STORE = JSON.parse(localStorage.getItem(STATE_KEY) || '{}');

let currentTab = 'TODO_APPLY';
let currentView = 'editorial';
let spotIdx = 0;
let revealObserver = null;

function applyTheme(name) {
  const t = THEMES.includes(name) ? name : 'noir';
  document.documentElement.setAttribute('data-theme', t);
  localStorage.setItem(THEME_KEY, t);
  document.getElementById('themeBtn').textContent = 'Theme: ' + t[0].toUpperCase() + t.slice(1);
}
function cycleTheme() {
  const cur = document.documentElement.getAttribute('data-theme') || 'noir';
  const nxt = THEMES[(THEMES.indexOf(cur) + 1) % THEMES.length];
  applyTheme(nxt);
}

function saveStore() { localStorage.setItem(STATE_KEY, JSON.stringify(STORE)); }
function getEntry(j) { return STORE[j.job_id] || { status: j.status || 'NEW', clickedAt: null }; }
function isFinished(j) {
  const st = getEntry(j).status;
  return st === 'APPLIED' || st === 'INTERVIEW' || st === 'REJECTED';
}

function markClickedAndHide(jobId, viaLink) {
  const prev = STORE[jobId] ? { ...STORE[jobId] } : null;
  STORE[jobId] = { status: 'APPLIED', clickedAt: new Date().toLocaleString() };
  saveStore();

  const cardEl = document.querySelector(`[data-job-id="${CSS.escape(jobId)}"]`);
  const commit = () => {
    render();
    showToast(viaLink ? 'Opened Apply link & marked Applied.' : 'Marked Applied & hidden from queue.', () => {
      if (prev) STORE[jobId] = prev; else delete STORE[jobId];
      saveStore();
      render();
    });
  };
  if (cardEl) {
    cardEl.classList.add('is-leaving');
    setTimeout(commit, 220);
  } else {
    commit();
  }
}

function restoreJob(jobId) {
  delete STORE[jobId];
  saveStore();
  render();
  showToast('Restored to active queue.');
}

function setTab(t, btn) {
  currentTab = t;
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  const titles = {
    TODO_APPLY: 'Recommended Applications',
    TODO_ALL: 'All Eligible Matches',
    DONE: 'Completed & Clicked Archive',
    SKIP_KNOCKOUT: 'Filtered Knockouts'
  };
  document.getElementById('feedTitle').textContent = titles[t] || 'Roles';
  render();
}

function setView(v) {
  currentView = v;
  document.getElementById('vEdBtn').classList.toggle('active', v === 'editorial');
  document.getElementById('vCompBtn').classList.toggle('active', v === 'compact');
  document.getElementById('vTableBtn').classList.toggle('active', v === 'table');
  render();
}

function resetFilters() {
  document.getElementById('searchBox').value = '';
  document.getElementById('locFilter').value = 'ALL';
  document.getElementById('trackFilter').value = 'ALL';
  render();
}

function showToast(msg, undoFn) {
  const t = document.getElementById('toast');
  t.innerHTML = '';
  const s = document.createElement('span');
  s.textContent = msg;
  t.appendChild(s);
  if (undoFn) {
    const b = document.createElement('button');
    b.textContent = 'Undo';
    b.onclick = () => { undoFn(); t.classList.remove('show'); };
    t.appendChild(b);
  }
  t.classList.add('show');
  clearTimeout(window._tt);
  window._tt = setTimeout(() => t.classList.remove('show'), 4500);
}

function copyText(txt, lbl) { navigator.clipboard.writeText(txt).then(() => showToast('Copied ' + lbl)); }

function exportSync() {
  const blob = new Blob([JSON.stringify(STORE, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'applied_sync.json';
  a.click();
  showToast('Exported applied_sync.json');
}

function esc(s) {
  return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
function initials(co) {
  return String(co || '?').split(/\s+/).slice(0, 2).map(w => w[0] || '').join('').toUpperCase() || '?';
}

const AI_STORAGE = 'ankit_copilot_ai_v1';
const USER_STORAGE = 'ankit_copilot_user_v1';
const AI_PRESETS = {
  none: { model: 'heuristic-v1', url: '' },
  groq: { model: 'llama-3.3-70b-versatile', url: 'https://api.groq.com/openai/v1/chat/completions' },
  openrouter: { model: 'qwen/qwen-2.5-72b-instruct', url: 'https://openrouter.ai/api/v1/chat/completions' },
  ollama: { model: 'qwen2.5:7b', url: 'http://localhost:11434/v1/chat/completions' },
  gemini: { model: 'gemini-2.5-flash', url: 'https://generativelanguage.googleapis.com/v1beta/models' },
  openai: { model: 'gpt-4o-mini', url: 'https://api.openai.com/v1/chat/completions' },
  anthropic: { model: 'claude-sonnet-4-20250514', url: 'https://api.anthropic.com/v1/messages' },
  custom: { model: 'gpt-4o-mini', url: '' }
};

function getActiveAI() {
  const saved = JSON.parse(localStorage.getItem(AI_STORAGE) || '{}');
  const p = saved.provider || 'none';
  const pre = AI_PRESETS[p] || AI_PRESETS.none;
  return { provider: p, model: saved.model || pre.model, apiKey: saved.apiKey || '', baseUrl: saved.baseUrl || pre.url };
}
function getActiveProfile() {
  const saved = JSON.parse(localStorage.getItem(USER_STORAGE) || '{}');
  return {
    full_name: saved.full_name || PROFILE.full_name || '',
    email: saved.email || PROFILE.email || '',
    phone: saved.phone || PROFILE.phone || '',
    github: saved.github || PROFILE.github || '',
    linkedin: saved.linkedin || PROFILE.linkedin || '',
    portfolio: saved.portfolio || PROFILE.portfolio || '',
    gpa: saved.gpa || (PROFILE.education_current && PROFILE.education_current.gpa ? PROFILE.education_current.gpa.split('/')[0] : ''),
    resumeText: saved.resumeText || (PROFILE.resume_summary || '')
  };
}

function onProviderChange() {
  const p = document.getElementById('cfgProvider').value;
  const pre = AI_PRESETS[p] || AI_PRESETS.none;
  document.getElementById('cfgModel').value = pre.model;
  document.getElementById('cfgUrl').value = pre.url;
}
function openSetup() {
  const ai = getActiveAI();
  const up = getActiveProfile();
  document.getElementById('cfgProvider').value = ai.provider;
  document.getElementById('cfgModel').value = ai.model;
  document.getElementById('cfgKey').value = ai.apiKey;
  document.getElementById('cfgUrl').value = ai.baseUrl;
  document.getElementById('uName').value = up.full_name;
  document.getElementById('uEmail').value = up.email;
  document.getElementById('uPhone').value = up.phone;
  document.getElementById('uGithub').value = up.github;
  document.getElementById('uLinkedin').value = up.linkedin;
  document.getElementById('uPortfolio').value = up.portfolio;
  document.getElementById('uResume').value = up.resumeText;
  document.getElementById('setupModal').classList.add('open');
}
function closeSetup() { document.getElementById('setupModal').classList.remove('open'); }
function saveSetup() {
  localStorage.setItem(AI_STORAGE, JSON.stringify({
    provider: document.getElementById('cfgProvider').value,
    model: document.getElementById('cfgModel').value.trim(),
    apiKey: document.getElementById('cfgKey').value.trim(),
    baseUrl: document.getElementById('cfgUrl').value.trim()
  }));
  localStorage.setItem(USER_STORAGE, JSON.stringify({
    full_name: document.getElementById('uName').value.trim(),
    email: document.getElementById('uEmail').value.trim(),
    phone: document.getElementById('uPhone').value.trim(),
    github: document.getElementById('uGithub').value.trim(),
    linkedin: document.getElementById('uLinkedin').value.trim(),
    portfolio: document.getElementById('uPortfolio').value.trim(),
    resumeText: document.getElementById('uResume').value.trim()
  }));
  closeSetup();
  showToast('Saved custom profile & AI model settings.');
}
function resetSetup() {
  localStorage.removeItem(AI_STORAGE);
  localStorage.removeItem(USER_STORAGE);
  closeSetup();
  showToast('Restored default config.');
}
function importResumeFile(ev) {
  const f = ev.target.files && ev.target.files[0];
  if (!f) return;
  const r = new FileReader();
  r.onload = () => {
    document.getElementById('uResume').value = String(r.result || '').slice(0, 12000);
    showToast('Loaded ' + f.name);
  };
  r.readAsText(f);
}
function downloadProfileJson() {
  const ai = getActiveAI();
  const up = getActiveProfile();
  const payload = {
    profile: { full_name: up.full_name, email: up.email, phone: up.phone, github: up.github, linkedin: up.linkedin, portfolio: up.portfolio, resume_summary: up.resumeText },
    llm: { provider: ai.provider, model: ai.model, base_url: ai.baseUrl }
  };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'profile_config.json';
  a.click();
  showToast('Exported profile_config.json');
}

async function callActiveLLM(systemPrompt, userPrompt) {
  const ai = getActiveAI();
  if (ai.provider === 'none') return null;
  if (ai.provider !== 'ollama' && !ai.apiKey) return null;

  if (location.protocol.startsWith('http') && ai.provider !== 'ollama') {
    try {
      const r = await fetch('/api/tailor', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...ai, systemPrompt, userPrompt })
      });
      if (r.ok) {
        const j = await r.json();
        if (j.text) return j.text;
      }
    } catch (_) {}
  }

  if (ai.provider === 'gemini') {
    const url = `${ai.baseUrl.replace(/\/$/, '')}/${encodeURIComponent(ai.model)}:generateContent?key=${encodeURIComponent(ai.apiKey)}`;
    const r = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        systemInstruction: { parts: [{ text: systemPrompt }] },
        contents: [{ role: 'user', parts: [{ text: userPrompt }] }],
        generationConfig: { temperature: 0.35, maxOutputTokens: 900 }
      })
    });
    const d = await r.json();
    if (!r.ok) throw new Error(d?.error?.message || 'Gemini request failed');
    return (d?.candidates?.[0]?.content?.parts || []).map(p => p.text || '').join('').trim();
  }

  if (ai.provider === 'anthropic') {
    const r = await fetch(ai.baseUrl, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-api-key': ai.apiKey,
        'anthropic-version': '2023-06-01',
        'anthropic-dangerous-direct-browser-access': 'true'
      },
      body: JSON.stringify({
        model: ai.model,
        max_tokens: 900,
        temperature: 0.35,
        system: systemPrompt,
        messages: [{ role: 'user', content: userPrompt }]
      })
    });
    const d = await r.json();
    if (!r.ok) throw new Error(d?.error?.message || 'Anthropic request failed');
    return (d?.content || []).filter(b => b.type === 'text').map(b => b.text || '').join('').trim();
  }

  const headers = { 'Content-Type': 'application/json' };
  if (ai.apiKey) headers.Authorization = `Bearer ${ai.apiKey}`;
  const r = await fetch(ai.baseUrl, {
    method: 'POST',
    headers,
    body: JSON.stringify({
      model: ai.model,
      temperature: 0.35,
      max_tokens: 900,
      messages: [{ role: 'system', content: systemPrompt }, { role: 'user', content: userPrompt }]
    })
  });
  const d = await r.json();
  if (!r.ok) throw new Error(d?.error?.message || 'Provider request failed');
  return String(d?.choices?.[0]?.message?.content || '').trim();
}

function openTailor() {
  const ai = getActiveAI();
  document.getElementById('tActiveAi').textContent = `[ENGINE: ${ai.provider.toUpperCase()} · ${ai.model}]`;
  document.getElementById('tailorModal').classList.add('open');
}
function closeTailor() { document.getElementById('tailorModal').classList.remove('open'); }

async function runTailorJD() {
  const role = document.getElementById('tRole').value.trim() || 'Software / AI Engineer';
  const comp = document.getElementById('tCompany').value.trim() || 'Hiring Team';
  const jd = document.getElementById('tJd').value.trim();
  if (!jd) { showToast('Paste a JD first.'); return; }

  const up = getActiveProfile();
  const btn = document.getElementById('tRunBtn');
  btn.disabled = true;
  btn.textContent = 'Tailoring...';

  const kws = ['python','fastapi','pytorch','tensorflow','llm','rag','langgraph','langchain','docker','kubernetes','aws','gcp','azure','sql','postgresql','react','typescript','mlops','opencv','transformers','scikit-learn'];
  const jdLow = jd.toLowerCase();
  const hits = kws.filter(k => jdLow.includes(k));
  const matchInfo = hits.length ? `Detected Stack: ${hits.slice(0, 8).join(', ')}` : 'General software/engineering alignment';
  document.getElementById('tMatchInfo').textContent = matchInfo;

  const fallbackPitch = `Excited for ${role} at ${comp}. Hands-on with ${hits.slice(0, 5).join(', ') || 'Python, AI/ML & Cloud'}. Proven end-to-end delivery — details at ${up.github}.`.slice(0, 400);
  const fallbackCover = `Dear ${comp} Hiring Team,\n\nI am applying for ${role}. My verified background aligns closely with your stack (${hits.join(', ') || 'Python, AI systems & backend APIs'}).\n\n${up.resumeText ? up.resumeText.slice(0, 700) + '\n\n' : ''}Best regards,\n${up.full_name}\n${up.email} | ${up.phone}\nGitHub: ${up.github}\nLinkedIn: ${up.linkedin}`;

  try {
    const sys = 'You are an expert technical career assistant. Write two sections strictly labeled PITCH_400: (<=390 chars) and COVER_LETTER: (concise 180 words). Use ONLY verified facts provided by the user. Never invent employers or metrics.';
    const usr = `Candidate:\nName: ${up.full_name}\nEmail: ${up.email}\nGitHub: ${up.github}\nLinkedIn: ${up.linkedin}\nVerified Resume Notes:\n${up.resumeText || JSON.stringify(PROFILE.teaching_role)}\n\nTarget Role: ${role} @ ${comp}\nJD:\n${jd.slice(0, 6000)}`;
    const aiOut = await callActiveLLM(sys, usr);
    if (aiOut) {
      const mP = aiOut.match(/PITCH_400:\s*([\s\S]*?)(?=COVER_LETTER:|$)/i);
      const mC = aiOut.match(/COVER_LETTER:\s*([\s\S]*)/i);
      document.getElementById('tPitchOut').textContent = (mP ? mP[1] : aiOut).trim().slice(0, 400);
      document.getElementById('tCoverOut').textContent = (mC ? mC[1] : aiOut).trim();
    } else {
      document.getElementById('tPitchOut').textContent = fallbackPitch;
      document.getElementById('tCoverOut').textContent = fallbackCover;
    }
    document.getElementById('tResultArea').style.display = 'block';
  } catch (err) {
    showToast('AI error (' + err.message + ') — used built-in engine.');
    document.getElementById('tPitchOut').textContent = fallbackPitch;
    document.getElementById('tCoverOut').textContent = fallbackCover;
    document.getElementById('tResultArea').style.display = 'block';
  } finally {
    btn.disabled = false;
    btn.textContent = '✨ Score & Generate';
  }
}

async function rewriteModalWithAI(jobId) {
  const j = JOBS.find(x => x.job_id === jobId);
  if (!j) return;
  const ai = getActiveAI();
  if (ai.provider === 'none' || (ai.provider !== 'ollama' && !ai.apiKey)) {
    openSetup();
    showToast('Select an AI provider (Groq/OpenRouter/Ollama/Gemini/OpenAI/Claude) & key first.');
    return;
  }
  const btn = document.getElementById('mAiRewrite');
  btn.disabled = true;
  btn.textContent = 'Rewriting...';
  try {
    const up = getActiveProfile();
    const out = await callActiveLLM(
      'Rewrite a crisp, grounded cover letter (~180 words) matching candidate strengths to this role. Never fabricate metrics.',
      `Candidate: ${up.full_name} (${up.email}, ${up.github})\nResume Notes: ${up.resumeText || PROFILE.teaching_role}\nRole: ${j.title} @ ${j.company} (${j.location})\nMatched Skills: ${(j.matched_skills || []).join(', ')}\nBase Draft:\n${j.cover_letter}`
    );
    if (out) {
      document.getElementById('mCover').textContent = out;
      showToast(`Rewritten using ${ai.provider} (${ai.model})`);
    }
  } catch (err) {
    showToast('AI rewrite failed: ' + err.message);
  } finally {
    btn.disabled = false;
    btn.textContent = '✨ AI Rewrite';
  }
}

function openModal(jobId) {
  const j = JOBS.find(x => x.job_id === jobId);
  if (!j) return;
  document.getElementById('mSub').textContent = `[${j.company.toUpperCase()} · ${j.track.toUpperCase()}]`;
  document.getElementById('mTitle').textContent = j.title;
  document.getElementById('mSpecs').innerHTML = `
    <div class="mspec"><div class="k mono">Fit Score</div><div class="v mono">${j.fit_score}/100 (${j.verdict})</div></div>
    <div class="mspec"><div class="k mono">Location</div><div class="v">${esc(j.location)}</div></div>
    <div class="mspec"><div class="k mono">100/100 CV</div><div class="v mono">${esc(j.recommended_tex)}</div></div>
    <div class="mspec"><div class="k mono">Stage</div><div class="v mono">${esc(getEntry(j).status)}</div></div>
  `;
  document.getElementById('mPitch').textContent = j.short_pitch;
  document.getElementById('mCover').textContent = j.cover_letter;
  document.getElementById('mCopyPitch').onclick = () => copyText(document.getElementById('mPitch').textContent, '400-Char Pitch');
  document.getElementById('mCopyCover').onclick = () => copyText(document.getElementById('mCover').textContent, 'Cover Letter');
  document.getElementById('mAiRewrite').onclick = () => rewriteModalWithAI(j.job_id);
  document.getElementById('detailModal').classList.add('open');
}
function closeModal() { document.getElementById('detailModal').classList.remove('open'); }

function openCmd() {
  document.getElementById('cmdModal').classList.add('open');
  const inp = document.getElementById('cmdInput');
  inp.value = '';
  renderCmd();
  setTimeout(() => inp.focus(), 40);
}
function closeCmd() { document.getElementById('cmdModal').classList.remove('open'); }
function renderCmd() {
  const q = document.getElementById('cmdInput').value.trim().toLowerCase();
  const hits = JOBS.filter(j => !q || `${j.title} ${j.company} ${j.location}`.toLowerCase().includes(q)).slice(0, 8);
  document.getElementById('cmdResults').innerHTML = hits.map(j => `
    <div class="cmd-item" onclick="closeCmd(); openModal('${j.job_id}')">
      <div><strong>${esc(j.title)}</strong> <span style="color:var(--muted);">@ ${esc(j.company)} · ${esc(j.location)}</span></div>
      <span class="mono" style="font-size:11px;color:var(--accent);">${j.fit_score}/100</span>
    </div>
  `).join('') || '<div class="cmd-item" style="color:var(--muted);">No matches</div>';
}

document.addEventListener('keydown', e => {
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault();
    openCmd();
  } else if (e.key === 'Escape') {
    closeModal();
    closeCmd();
    closeSetup();
    closeTailor();
  }
});

function animateCount(el, target) {
  const start = parseInt(el.textContent || '0', 10) || 0;
  if (start === target) { el.textContent = target; return; }
  const dur = 320;
  const t0 = performance.now();
  function step(now) {
    const p = Math.min(1, (now - t0) / dur);
    el.textContent = Math.round(start + (target - start) * (1 - Math.pow(1 - p, 3)));
    if (p < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

function stepSpotlight(delta) {
  const pool = JOBS.filter(j => !isFinished(j) && j.verdict === 'APPLY_NOW').slice(0, 5);
  if (!pool.length) return;
  spotIdx = (spotIdx + delta + pool.length) % pool.length;
  renderSpotlight();
}

function renderSpotlight() {
  const box = document.getElementById('spotlightBox');
  const pool = JOBS.filter(j => !isFinished(j) && j.verdict === 'APPLY_NOW').slice(0, 5);
  if (!pool.length) {
    box.innerHTML = `<div class="spot-head mono"><span>[SPOTLIGHT DECK]</span><span>0/0</span></div><h3 class="spot-title">All top fits completed</h3><div class="spot-meta">Switch to Incl. Stretch or Applied tabs to inspect other roles.</div>`;
    return;
  }
  if (spotIdx >= pool.length) spotIdx = 0;
  const j = pool[spotIdx];
  const skills = (j.matched_skills || []).slice(0, 4).map(s => `<span class="tag">${esc(s)}</span>`).join('');
  box.innerHTML = `
    <div class="spot-head mono">
      <span>[PRIORITY PICK · 0${spotIdx + 1} / 0${pool.length}]</span>
      <div class="spot-nav">
        <button onclick="stepSpotlight(-1)" aria-label="Previous pick">←</button>
        <button onclick="stepSpotlight(1)" aria-label="Next pick">→</button>
      </div>
    </div>
    <h3 class="spot-title">${esc(j.title)}</h3>
    <div class="spot-meta">${esc(j.company)} · ${esc(j.location)} · <span class="mono" style="color:var(--ok);">${j.fit_score}/100</span></div>
    <div class="tags">${skills}</div>
    <div class="spot-foot">
      <button class="btn-ghost" onclick="openModal('${j.job_id}')">Pitch &amp; Cover</button>
      <a class="apply-cta" href="${esc(j.apply_url)}" target="_blank" rel="noopener noreferrer" onclick="markClickedAndHide('${j.job_id}', true)">Apply Now <span class="arr">↗</span></a>
    </div>
  `;
}

function updateMeta() {
  let todoAll = 0, todoBest = 0, doneCnt = 0, skipCnt = 0;
  for (const j of JOBS) {
    if (isFinished(j)) doneCnt++;
    else if (j.verdict === 'SKIP_KNOCKOUT') skipCnt++;
    else {
      todoAll++;
      if (j.verdict === 'APPLY_NOW') todoBest++;
    }
  }
  animateCount(document.getElementById('statTodo'), todoAll);
  animateCount(document.getElementById('statApplyNow'), todoBest);
  animateCount(document.getElementById('statDone'), doneCnt);
  document.getElementById('hudCount').textContent = `QUEUE [${todoBest}] · APPLIED [${doneCnt}]`;
  document.getElementById('tab_TODO_APPLY').textContent = `To Apply (${todoBest})`;
  document.getElementById('tab_TODO_ALL').textContent = `Incl. Stretch (${todoAll})`;
  document.getElementById('tab_DONE').textContent = `Applied (${doneCnt})`;
  document.getElementById('tab_SKIP_KNOCKOUT').textContent = `Filtered (${skipCnt})`;

  const pct = Math.round((doneCnt / Math.max(1, todoAll + doneCnt)) * 100);
  document.getElementById('progressPct').textContent = `${pct}% DONE`;
  document.getElementById('ringPct').textContent = `${pct}%`;
  document.getElementById('ringFg').style.strokeDashoffset = 163.36 * (1 - pct / 100);

  const sample = JOBS.filter(j => j.verdict !== 'SKIP_KNOCKOUT').slice(0, 20);
  const cells = [];
  for (let i = 0; i < 20; i++) {
    const j = sample[i];
    const cls = !j ? 'cell' : (isFinished(j) ? 'cell done' : 'cell todo');
    cells.push(`<span class="${cls}" title="${j ? esc(j.title + ' @ ' + j.company) : ''}"></span>`);
  }
  document.getElementById('streakGrid').innerHTML = cells.join('');
}

function matchesLoc(j, locVal) {
  if (locVal === 'ALL') return true;
  const l = (j.location || '').toLowerCase();
  if (locVal === 'NCR') return /delhi|gurgaon|gurugram|noida|ncr|faridabad/.test(l);
  if (locVal === 'BLR') return /bengaluru|bangalore|karnataka/.test(l);
  if (locVal === 'SOUTH_WEST') return /hyderabad|pune|mumbai|chennai/.test(l);
  if (locVal === 'INDIA') return /india|delhi|gurgaon|gurugram|noida|bengaluru|bangalore|hyderabad|pune|mumbai|chennai/.test(l);
  if (locVal === 'REMOTE') return /remote|worldwide|anywhere|global/.test(l);
  if (locVal === 'INTL') return /us\b|usa|united states|uk\b|london|europe|berlin|canada|singapore|global|worldwide/.test(l);
  return true;
}

function initScrollReveals() {
  const nodes = document.querySelectorAll('#jobsContainer .card, #jobsContainer .t-row');
  if (revealObserver) revealObserver.disconnect();
  if (!('IntersectionObserver' in window) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    nodes.forEach(el => el.classList.add('in-view'));
    return;
  }
  revealObserver = new IntersectionObserver((entries) => {
    let delay = 0;
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el = entry.target;
        el.style.transitionDelay = `${Math.min(delay, 220)}ms`;
        el.classList.add('in-view');
        delay += 45;
        revealObserver.unobserve(el);
      }
    });
  }, { threshold: 0.08, rootMargin: '0px 0px -24px 0px' });

  nodes.forEach((el, idx) => {
    const rect = el.getBoundingClientRect();
    if (rect.top < window.innerHeight * 0.92) {
      el.style.transitionDelay = `${Math.min(idx, 5) * 45}ms`;
      el.classList.add('in-view');
    } else {
      revealObserver.observe(el);
    }
  });
}

function wireSpotlightHover() {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.querySelectorAll('#jobsContainer .card').forEach(card => {
    card.addEventListener('pointermove', e => {
      const r = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      card.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }, { passive: true });
  });
}

function render() {
  updateMeta();
  renderSpotlight();
  const q = document.getElementById('searchBox').value.trim().toLowerCase();
  const locF = document.getElementById('locFilter').value;
  const trkF = document.getElementById('trackFilter').value;

  const list = JOBS.filter(j => {
    const done = isFinished(j);
    if (currentTab === 'TODO_APPLY' && (done || j.verdict !== 'APPLY_NOW')) return false;
    if (currentTab === 'TODO_ALL' && (done || j.verdict === 'SKIP_KNOCKOUT')) return false;
    if (currentTab === 'DONE' && !done) return false;
    if (currentTab === 'SKIP_KNOCKOUT' && j.verdict !== 'SKIP_KNOCKOUT') return false;
    if (!matchesLoc(j, locF)) return false;
    if (trkF !== 'ALL' && j.track !== trkF) return false;
    if (!q) return true;
    return [j.title, j.company, j.location, j.track, ...(j.matched_skills||[])].join(' ').toLowerCase().includes(q);
  });

  document.getElementById('feedCount').textContent = `${list.length} ROLES`;
  const box = document.getElementById('jobsContainer');
  box.className = currentView === 'table'
    ? 'table-view'
    : (currentView === 'compact' ? 'compact-grid' : 'editorial-grid stagger-on');

  if (!list.length) {
    box.innerHTML = `<div class="card in-view"><strong>Queue clear.</strong><p style="color:var(--body);margin:6px 0 0;">No postings match this filter. Check <strong>Applied</strong> or reset filters.</p></div>`;
    return;
  }

  if (currentView === 'table') {
    box.innerHTML = list.map(j => {
      const done = isFinished(j);
      const cls = j.verdict === 'APPLY_NOW' ? 'apply' : (j.verdict === 'STRETCH_FIT' ? 'stretch' : 'skip');
      return `
        <div class="t-row" data-job-id="${esc(j.job_id)}">
          <div>
            <div style="font-weight:600;font-size:14.5px;">${esc(j.title)}</div>
            <div style="font-size:12px;color:var(--muted);">${esc(j.company)} · ${esc(j.location)}</div>
          </div>
          <div><span class="tag mono">${esc(j.recommended_tex)}</span></div>
          <div><span class="badge-score ${cls} mono">${j.fit_score}/100</span></div>
          <div style="display:flex;gap:6px;justify-content:flex-end;flex-wrap:wrap;">
            <button class="btn-ghost" onclick="openModal('${j.job_id}')">Pitch &amp; Cover</button>
            ${done
              ? `<button class="btn-ghost" onclick="restoreJob('${j.job_id}')">Restore</button>`
              : `<button class="btn-ghost" onclick="markClickedAndHide('${j.job_id}', false)">✓ Done</button>`
            }
            <a class="apply-cta" href="${esc(j.apply_url)}" target="_blank" rel="noopener noreferrer" onclick="markClickedAndHide('${j.job_id}', true)">Apply <span class="arr">↗</span></a>
          </div>
        </div>`;
    }).join('');
    initScrollReveals();
    return;
  }

  box.innerHTML = list.map((j, idx) => {
    const entry = getEntry(j);
    const done = isFinished(j);
    const cls = j.verdict === 'APPLY_NOW' ? 'apply' : (j.verdict === 'STRETCH_FIT' ? 'stretch' : 'skip');
    const skills = (j.matched_skills || []).slice(0, 5).map(s => `<span class="tag">${esc(s)}</span>`).join('');
    const ko = (j.knockouts || []).slice(0, 2).map(k => `<span class="tag ko">⚠ ${esc(k)}</span>`).join('');
    const gw = (j.guard_warnings || []).map(w => `<span class="tag ko">🛡 ${esc(w)}</span>`).join('');
    const gf = (j.green_flags || []).slice(0, 2).map(g => `<span class="tag gf">✓ ${esc(g)}</span>`).join('');
    const featCls = (currentView === 'editorial' && idx === 0) ? ' is-featured' : '';
    return `
      <article class="card${featCls}" data-job-id="${esc(j.job_id)}">
        <div>
          <div class="card-head">
            <div class="co-row">
              <div class="co-avatar mono">${esc(initials(j.company))}</div>
              <div>
                <div class="co-name">${esc(j.company)}</div>
                <div class="co-loc">${esc(j.location)}</div>
              </div>
            </div>
            <span class="badge-score ${cls} mono">${j.fit_score}/100</span>
          </div>
          <h2 class="card-title">${esc(j.title)}</h2>
          <div class="cv-line mono">CV: <strong style="color:var(--fg);">${esc(j.recommended_tex)}</strong> · ATS ${j.ats_score}/100</div>
          <div class="tags">${gf}${skills}${ko}${gw}</div>
          ${entry.clickedAt ? `<div class="mono" style="font-size:11px;color:var(--ok);margin-bottom:8px;">✓ CLICKED ${esc(entry.clickedAt)}</div>` : ''}
        </div>
        <div class="card-foot">
          <div style="display:flex;gap:6px;flex-wrap:wrap;">
            <button class="btn-ghost" onclick="openModal('${j.job_id}')">Pitch &amp; Cover</button>
            ${done
              ? `<button class="btn-ghost" onclick="restoreJob('${j.job_id}')">Restore</button>`
              : `<button class="btn-ghost" onclick="markClickedAndHide('${j.job_id}', false)">✓ Done</button>`
            }
          </div>
          <a class="apply-cta" href="${esc(j.apply_url)}" target="_blank" rel="noopener noreferrer" onclick="markClickedAndHide('${j.job_id}', true)">Apply <span class="arr">↗</span></a>
        </div>
      </article>`;
  }).join('');

  initScrollReveals();
  wireSpotlightHover();
}

let scrollTick = false;
function onScrollScrub() {
  if (scrollTick) return;
  scrollTick = true;
  requestAnimationFrame(() => {
    const sy = window.scrollY || 0;
    const max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    const ratio = Math.min(1, Math.max(0, sy / max));
    document.documentElement.style.setProperty('--sy', sy.toFixed(1));
    document.documentElement.style.setProperty('--sp', ratio.toFixed(4));
    const needle = document.getElementById('scrollNeedle');
    if (needle) {
      needle.style.transform = `translateY(${ratio * (window.innerHeight - 60)}px)`;
    }
    scrollTick = false;
  });
}

window.addEventListener('scroll', onScrollScrub, { passive: true });
applyTheme(localStorage.getItem(THEME_KEY) || 'noir');
onScrollScrub();
render();
</script>
</body>
</html>
"""


def render_dashboard(jobs: List[Dict[str, Any]], out_path: pathlib.Path = DASHBOARD_PATH) -> pathlib.Path:
    enriched = []
    for j in jobs:
        ev = j["evaluation"]
        pkt = j.get("packet") or {}
        enriched.append(
            {
                "job_id": j["job_id"],
                "slug": j["slug"],
                "source": j.get("source", ""),
                "title": j["title"],
                "company": j["company"],
                "location": j.get("location", ""),
                "salary": j.get("salary", ""),
                "apply_url": j.get("apply_url", ""),
                "status": j.get("status", "NEW"),
                "fit_score": ev["fit_score"],
                "verdict": ev["verdict"],
                "track": ev["track"],
                "ats_score": ev["ats_score"],
                "jd_match_pct": ev["jd_match_pct"],
                "recommended_tex": ev["recommended_tex"],
                "matched_skills": ev.get("matched_skills", []),
                "missing_skills": ev.get("missing_skills", []),
                "knockouts": ev.get("knockouts", []),
                "green_flags": ev.get("green_flags", []),
                "guard_warnings": j.get("guard_warnings", []),
                "short_pitch": pkt.get("short_pitch") or build_short_pitch(j),
                "cover_letter": pkt.get("cover_text") or build_cover_letter_text(j),
                "packet_dir": pkt.get("packet_dir") or str(COPILOT_DIR / "packets" / j["slug"]),
            }
        )

    jobs_json = json.dumps(enriched).replace("</", "<\\/")
    profile_json = json.dumps(PROFILE).replace("</", "<\\/")
    html_doc = (
        _HTML_TEMPLATE
        .replace("__JOBS_JSON__", jobs_json)
        .replace("__PROFILE_JSON__", profile_json)
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if STYLES_PATH.exists():
        target_css = out_path.parent / "styles.css"
        if target_css.resolve() != STYLES_PATH.resolve():
            shutil.copyfile(STYLES_PATH, target_css)

    out_path.write_text(html_doc, encoding="utf-8")
    if out_path == DASHBOARD_PATH:
        render_public_index()
    return out_path


def render_public_index(index_path: pathlib.Path = INDEX_PATH) -> pathlib.Path:
    """Writes a zero-PII public index.html safe to commit to GitHub & deploy to Vercel."""
    demo_jobs = [
        {
            "job_id": "demo_ai_01",
            "slug": "demo_ai_engineer",
            "source": "demo",
            "title": "AI / LLM Engineer (Demo Role — Click Setup ⚙ to Customize)",
            "company": "Example AI Labs",
            "location": "Bengaluru / Remote India",
            "salary": "",
            "apply_url": "https://example.com/jobs/ai-engineer",
            "status": "NEW",
            "fit_score": 92,
            "verdict": "APPLY_NOW",
            "track": "ai_ml",
            "ats_score": 100,
            "jd_match_pct": 90.0,
            "recommended_tex": "resume.tex",
            "matched_skills": ["Python", "FastAPI", "LangGraph", "RAG", "Docker"],
            "missing_skills": [],
            "knockouts": [],
            "green_flags": ["LLM / Agents", "Remote Eligible"],
            "guard_warnings": [],
            "short_pitch": "Demo 400-character hiring pitch — open Setup (⚙) to add your resume & Groq/OpenRouter/Gemini/OpenAI/Claude/Ollama key.",
            "cover_letter": "Demo cover letter template. Configure your profile in Setup (⚙) or click Tailor JD (✨) to generate your own.",
            "packet_dir": "",
        },
        {
            "job_id": "demo_ml_02",
            "slug": "demo_mlops_engineer",
            "source": "demo",
            "title": "MLOps & Cloud Engineer (Demo Role)",
            "company": "CloudScale Systems",
            "location": "New Delhi / Gurgaon, India",
            "salary": "",
            "apply_url": "https://example.com/jobs/mlops-engineer",
            "status": "NEW",
            "fit_score": 86,
            "verdict": "APPLY_NOW",
            "track": "devops",
            "ats_score": 100,
            "jd_match_pct": 85.0,
            "recommended_tex": "resume_arth_devops.tex",
            "matched_skills": ["Python", "AWS", "Terraform", "Docker", "PostgreSQL"],
            "missing_skills": [],
            "knockouts": [],
            "green_flags": ["NCR Proximity"],
            "guard_warnings": [],
            "short_pitch": "Demo MLOps pitch — run python3 -m job_copilot.cli top10 --refresh locally to populate live jobs into dashboard.html.",
            "cover_letter": "Configure your profile and model provider in Setup (⚙) to personalize every role.",
            "packet_dir": "",
        },
        {
            "job_id": "demo_ds_03",
            "slug": "demo_ds_engineer",
            "source": "demo",
            "title": "Data Scientist — ML & Analytics (Demo Role)",
            "company": "QuantGrid Analytics",
            "location": "Hyderabad / Pune, India",
            "salary": "",
            "apply_url": "https://example.com/jobs/data-scientist",
            "status": "NEW",
            "fit_score": 84,
            "verdict": "APPLY_NOW",
            "track": "data_scientist",
            "ats_score": 100,
            "jd_match_pct": 82.0,
            "recommended_tex": "resume_ds_ml_masters.tex",
            "matched_skills": ["Python", "SQL", "PyTorch", "XGBoost", "K-Means"],
            "missing_skills": [],
            "knockouts": [],
            "green_flags": ["India Hub"],
            "guard_warnings": [],
            "short_pitch": "Demo Data Science pitch — filter by Hyderabad / Pune / Mumbai or customize via ⚙ Setup.",
            "cover_letter": "Demo Data Scientist cover letter template.",
            "packet_dir": "",
        },
        {
            "job_id": "demo_sec_04",
            "slug": "demo_agentic_sec",
            "source": "demo",
            "title": "AI Agent Security Engineer (Demo Role)",
            "company": "Sentinel Mesh",
            "location": "Remote · Global (India / US / EU)",
            "salary": "",
            "apply_url": "https://example.com/jobs/agentic-security",
            "status": "NEW",
            "fit_score": 88,
            "verdict": "APPLY_NOW",
            "track": "agentic_security",
            "ats_score": 100,
            "jd_match_pct": 87.0,
            "recommended_tex": "resume_agentic_security.tex",
            "matched_skills": ["Python", "MCP", "FastAPI", "AST", "Docker"],
            "missing_skills": [],
            "knockouts": [],
            "green_flags": ["Remote Accessible"],
            "guard_warnings": [],
            "short_pitch": "Demo Agentic Security pitch — filter by Remote / International or test live AI rewriting.",
            "cover_letter": "Demo Agentic Security cover letter template.",
            "packet_dir": "",
        },
    ]
    public_doc = (
        _HTML_TEMPLATE
        .replace("__JOBS_JSON__", json.dumps(demo_jobs).replace("</", "<\\/"))
        .replace("__PROFILE_JSON__", json.dumps(DEFAULT_PROFILE).replace("</", "<\\/"))
    )
    index_path.write_text(public_doc, encoding="utf-8")
    return index_path

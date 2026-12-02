import html
import json
import os, re
import requests
import streamlit as st
import rca as _rca
from rca import load_docs, chunk_docs, Index, analyze

MIN_SCORE = getattr(_rca, 'MIN_SCORE', 0.2)
REL_SCORE = getattr(_rca, 'REL_SCORE', 0.7)

st.set_page_config(
    page_title="RCA Knowledge Assistant · NOC AI Console",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

:root {
    --bg-base: #060b16;
    --bg-surface: rgba(13, 20, 36, 0.82);
    --bg-elevated: rgba(22, 33, 56, 0.72);
    --border-subtle: rgba(148, 163, 184, 0.16);
    --border-accent: rgba(56, 189, 248, 0.38);
    --text-primary: #f1f5f9;
    --text-secondary: #94a3b8;
    --accent-cyan: #38bdf8;
    --accent-indigo: #818cf8;
    --accent-emerald: #34d399;
    --accent-amber: #fbbf24;
    --accent-rose: #fb7185;
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.stApp {
    background-color: var(--bg-base);
    background-image:
        radial-gradient(950px 440px at 12% -6%, rgba(56, 189, 248, 0.14), transparent 60%),
        radial-gradient(760px 400px at 88% 2%, rgba(99, 102, 241, 0.12), transparent 55%),
        linear-gradient(rgba(148, 163, 184, 0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(148, 163, 184, 0.03) 1px, transparent 1px);
    background-size: 100% 100%, 100% 100%, 36px 36px, 36px 36px;
    color: var(--text-primary);
}

header[data-testid="stHeader"] {
    background: transparent;
}

#MainMenu, footer {
    visibility: hidden;
}

.block-container {
    padding-top: 1.35rem;
    padding-bottom: 2.2rem;
    max-width: 1180px;
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b1222 0%, #060b16 100%);
    border-right: 1px solid var(--border-subtle);
}

.sb-brand {
    padding: 0.85rem 0.95rem;
    border-radius: 12px;
    background: linear-gradient(135deg, rgba(56, 189, 248, 0.14), rgba(99, 102, 241, 0.10));
    border: 1px solid var(--border-accent);
    margin-bottom: 0.95rem;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.06);
}

.sb-brand-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.64rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: var(--accent-cyan);
    text-transform: uppercase;
    margin-bottom: 0.25rem;
}

.sb-brand-title {
    font-size: 0.98rem;
    font-weight: 700;
    color: var(--text-primary);
    letter-spacing: -0.01em;
}

.sb-brand-sub {
    font-size: 0.74rem;
    color: var(--text-secondary);
    margin-top: 0.15rem;
}

.sb-section-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: var(--text-secondary);
    margin: 0.95rem 0 0.45rem 0;
}

.sb-stat {
    background: rgba(13, 20, 36, 0.9);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 0.58rem 0.75rem;
    margin-bottom: 0.48rem;
}

.sb-stat-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.sb-stat-value {
    font-size: 0.83rem;
    font-weight: 600;
    color: var(--text-primary);
    margin-top: 0.15rem;
    word-break: break-word;
}

.sb-mono {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    color: #bae6fd;
}

.dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 999px;
    margin-right: 6px;
    vertical-align: middle;
}

.dot-green {
    background: var(--accent-emerald);
    box-shadow: 0 0 8px rgba(52, 211, 153, 0.8);
}

.dot-amber {
    background: var(--accent-amber);
    box-shadow: 0 0 8px rgba(251, 191, 36, 0.7);
}

.dot-cyan {
    background: var(--accent-cyan);
    box-shadow: 0 0 8px rgba(56, 189, 248, 0.85);
}

/* Hero Banner */
.hero-shell {
    background: linear-gradient(135deg, rgba(13, 20, 36, 0.95), rgba(15, 23, 42, 0.86));
    border: 1px solid var(--border-subtle);
    border-top: 1px solid var(--border-accent);
    border-radius: 16px;
    padding: 1.2rem 1.4rem 1.05rem 1.4rem;
    margin-bottom: 1rem;
    box-shadow: 0 16px 40px rgba(2, 6, 23, 0.55);
}

.hero-top {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-start;
    justify-content: space-between;
    gap: 1rem;
}

.hero-eyebrow {
    display: inline-flex;
    align-items: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--accent-cyan);
    background: rgba(56, 189, 248, 0.1);
    border: 1px solid rgba(56, 189, 248, 0.28);
    padding: 0.22rem 0.62rem;
    border-radius: 999px;
    margin-bottom: 0.55rem;
}

.hero-title {
    font-size: 1.72rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    background: linear-gradient(90deg, #f8fafc 0%, #bae6fd 60%, #a5b4fc 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.18;
    margin: 0;
}

.hero-sub {
    font-size: 0.88rem;
    color: var(--text-secondary);
    margin-top: 0.35rem;
    line-height: 1.45;
}

.hero-pills {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    align-items: center;
    justify-content: flex-end;
}

.hero-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    padding: 0.34rem 0.68rem;
    border-radius: 999px;
    background: rgba(15, 23, 42, 0.9);
    border: 1px solid var(--border-subtle);
    color: var(--text-primary);
    white-space: nowrap;
}

/* Compact pipeline flow bar inside hero */
.pipe-strip {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.38rem;
    margin-top: 0.95rem;
    padding-top: 0.8rem;
    border-top: 1px solid rgba(148, 163, 184, 0.12);
}

.pipe-node {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.69rem;
    font-weight: 600;
    color: #cbd5e1;
    background: rgba(30, 41, 59, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.18);
    padding: 0.22rem 0.54rem;
    border-radius: 7px;
}

.pipe-node.active {
    color: #7dd3fc;
    background: rgba(56, 189, 248, 0.11);
    border-color: rgba(56, 189, 248, 0.32);
}

.pipe-arrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #475569;
}

/* Tabs polish */
button[data-baseweb="tab"] {
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    font-size: 0.86rem;
    color: var(--text-secondary);
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: var(--accent-cyan) !important;
}

/* Chat messages */
div[data-testid="stChatMessage"] {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 1rem 1.15rem;
    margin-bottom: 0.75rem;
    backdrop-filter: blur(8px);
}

/* Route & Mode pills */
.pill-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.45rem;
    margin-bottom: 0.65rem;
}

.route-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 600;
    padding: 0.22rem 0.62rem;
    border-radius: 999px;
    letter-spacing: 0.01em;
}

.route-incident {
    background: rgba(56, 189, 248, 0.12);
    color: #7dd3fc;
    border: 1px solid rgba(56, 189, 248, 0.32);
}

.route-chat_kb {
    background: rgba(52, 211, 153, 0.12);
    color: #6ee7b7;
    border: 1px solid rgba(52, 211, 153, 0.32);
}

.route-chat {
    background: rgba(129, 140, 248, 0.12);
    color: #c7d2fe;
    border: 1px solid rgba(129, 140, 248, 0.32);
}

.mode-pill {
    display: inline-flex;
    align-items: center;
    font-size: 0.7rem;
    font-weight: 700;
    font-family: 'JetBrains Mono', monospace;
    padding: 0.2rem 0.55rem;
    border-radius: 6px;
    text-transform: uppercase;
}

.mode-llm {
    background: rgba(52, 211, 153, 0.12);
    color: var(--accent-emerald);
    border: 1px solid rgba(52, 211, 153, 0.3);
}

.mode-heuristic {
    background: rgba(251, 191, 36, 0.12);
    color: var(--accent-amber);
    border: 1px solid rgba(251, 191, 36, 0.3);
}

.mode-none {
    background: rgba(148, 163, 184, 0.12);
    color: var(--text-secondary);
    border: 1px solid rgba(148, 163, 184, 0.25);
}

.tech-chip {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.69rem;
    color: var(--text-secondary);
    background: rgba(30, 41, 59, 0.65);
    border: 1px solid var(--border-subtle);
    padding: 0.18rem 0.5rem;
    border-radius: 6px;
}

/* Summary box */
.rca-summary {
    background: rgba(11, 17, 32, 0.8);
    border: 1px solid var(--border-subtle);
    border-left: 3px solid var(--accent-cyan);
    border-radius: 10px;
    padding: 0.82rem 1rem;
    margin: 0.35rem 0 0.85rem 0;
    font-size: 0.92rem;
    line-height: 1.55;
    color: var(--text-primary);
}

.rca-summary-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--accent-cyan);
    margin-bottom: 0.25rem;
}

.section-heading {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.71rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: var(--text-secondary);
    margin: 0.85rem 0 0.45rem 0;
}

/* Hypothesis card */
.hyp-card {
    background: rgba(11, 17, 32, 0.82);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 0.88rem 1rem;
    margin-bottom: 0.6rem;
    transition: border-color 0.15s ease, transform 0.15s ease;
}

.hyp-card:hover {
    border-color: rgba(56, 189, 248, 0.4);
}

.hyp-header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    margin-bottom: 0.45rem;
}

.hyp-title-group {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    flex-wrap: wrap;
}

.hyp-rank {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    font-weight: 700;
    color: var(--accent-cyan);
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(56, 189, 248, 0.32);
    padding: 0.15rem 0.5rem;
    border-radius: 6px;
}

.hyp-cause {
    font-size: 0.97rem;
    font-weight: 600;
    color: var(--text-primary);
}

.conf-badge {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    font-weight: 700;
    padding: 0.17rem 0.55rem;
    border-radius: 999px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.conf-high {
    background: rgba(52, 211, 153, 0.14);
    color: #6ee7b7;
    border: 1px solid rgba(52, 211, 153, 0.34);
}

.conf-medium {
    background: rgba(251, 191, 36, 0.14);
    color: #fde68a;
    border: 1px solid rgba(251, 191, 36, 0.34);
}

.conf-low {
    background: rgba(251, 113, 133, 0.14);
    color: #fda4af;
    border: 1px solid rgba(251, 113, 133, 0.34);
}

.hyp-reasoning {
    font-size: 0.87rem;
    line-height: 1.52;
    color: #cbd5e1;
    margin-bottom: 0.55rem;
}

.ev-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 0.35rem;
    align-items: center;
}

.ev-tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.71rem;
    color: #93c5fd;
    background: rgba(59, 130, 246, 0.12);
    border: 1px solid rgba(59, 130, 246, 0.28);
    padding: 0.12rem 0.46rem;
    border-radius: 5px;
}

/* Info list boxes */
.info-panel {
    background: rgba(11, 17, 32, 0.78);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 0.82rem 1rem;
    margin-top: 0.4rem;
    height: 100%;
}

.info-panel-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: var(--accent-cyan);
    margin-bottom: 0.45rem;
}

.info-panel-title.amber {
    color: var(--accent-amber);
}

.info-panel ul {
    margin: 0;
    padding-left: 1.15rem;
    color: #cbd5e1;
    font-size: 0.86rem;
    line-height: 1.55;
}

.info-panel li {
    margin-bottom: 0.25rem;
}

/* Evidence cards inside expander */
.ev-card {
    background: rgba(6, 11, 22, 0.88);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 0.75rem 0.9rem;
    margin-bottom: 0.55rem;
}

.ev-card-head {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.45rem;
}

.ev-id {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.77rem;
    font-weight: 700;
    color: var(--accent-cyan);
}

.ev-meta {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.71rem;
    color: var(--text-secondary);
}

.ev-score-wrap {
    display: flex;
    align-items: center;
    gap: 0.45rem;
}

.ev-score-bar {
    width: 72px;
    height: 6px;
    background: rgba(148, 163, 184, 0.18);
    border-radius: 999px;
    overflow: hidden;
}

.ev-score-fill {
    height: 100%;
    background: linear-gradient(90deg, #38bdf8, #34d399);
    border-radius: 999px;
}

.ev-score-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    color: var(--text-secondary);
}

.ev-body {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.79rem;
    line-height: 1.52;
    color: #cbd5e1;
    white-space: pre-wrap;
}

/* Architecture & Benchmark KPI cards */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 0.75rem;
    margin-bottom: 1rem;
}

.kpi-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 0.9rem 1rem;
}

.kpi-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.67rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-secondary);
}

.kpi-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.32rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-top: 0.25rem;
}

.kpi-sub {
    font-size: 0.76rem;
    color: var(--accent-cyan);
    margin-top: 0.15rem;
}

.arch-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 0.95rem 1.05rem;
    margin-bottom: 0.75rem;
}

.arch-step-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.69rem;
    font-weight: 700;
    color: var(--accent-cyan);
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

.arch-step-title {
    font-size: 0.98rem;
    font-weight: 700;
    color: var(--text-primary);
    margin: 0.2rem 0 0.3rem 0;
}

.arch-step-desc {
    font-size: 0.84rem;
    line-height: 1.5;
    color: var(--text-secondary);
}

.cat-row {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    margin-bottom: 0.45rem;
}

.cat-name {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.77rem;
    color: var(--text-primary);
    width: 90px;
    text-transform: uppercase;
}

.cat-bar-bg {
    flex: 1;
    height: 8px;
    background: rgba(148, 163, 184, 0.15);
    border-radius: 999px;
    overflow: hidden;
}

.cat-bar-fill {
    height: 100%;
    background: linear-gradient(90deg, #38bdf8, #818cf8);
    border-radius: 999px;
}

.cat-count {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    color: var(--text-secondary);
    width: 68px;
    text-align: right;
}

/* Starter prompt label */
.quick-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: var(--text-secondary);
    margin: 0.45rem 0 0.5rem 0;
}

/* Expander & buttons polish */
div[data-testid="stExpander"] {
    background: rgba(13, 20, 36, 0.65);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    margin-top: 0.6rem;
}

div.stButton > button {
    border-radius: 10px;
    border: 1px solid var(--border-subtle);
    background: rgba(22, 33, 56, 0.75);
    color: var(--text-primary);
    font-weight: 500;
    font-size: 0.83rem;
    transition: all 0.15s ease;
}

div.stButton > button:hover {
    border-color: var(--accent-cyan);
    background: rgba(56, 189, 248, 0.14);
    color: #ffffff;
}
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_resource
def get_index():
    return Index(chunk_docs(load_docs()))


index = get_index()

HAS_LLM = bool((os.getenv("LLM_API_KEY") or "").strip())
LLM_MODEL_NAME = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
VEC_SHAPE = getattr(getattr(index, "vecs", None), "shape", None)
VEC_DIM_STR = f"{VEC_SHAPE[1]}D" if VEC_SHAPE and len(VEC_SHAPE) == 2 else "N/A"
DOC_COUNT = len({c["doc_id"] for c in index.chunks})

# Sidebar Control Panel (read first so `k` and `routing` are live in header + pipeline)
st.sidebar.markdown(
    """
<div class="sb-brand">
<div class="sb-brand-tag">B.TECH AI/ML · NOC WORKBENCH</div>
<div class="sb-brand-title">🛡️ RCA Control Console</div>
<div class="sb-brand-sub">RAG telemetry, vector store &amp; routing</div>
</div>
""",
    unsafe_allow_html=True,
)

st.sidebar.markdown('<div class="sb-section-label">System Telemetry</div>', unsafe_allow_html=True)
st.sidebar.markdown(
    f"""
<div class="sb-stat">
<div class="sb-stat-label">Retrieval Backend</div>
<div class="sb-stat-value">{html.escape(str(index.backend))}</div>
</div>
<div class="sb-stat">
<div class="sb-stat-label">Vector Index Matrix</div>
<div class="sb-stat-value sb-mono">{len(index.chunks)} chunks × {html.escape(VEC_DIM_STR)} ({DOC_COUNT} docs)</div>
</div>
<div class="sb-stat">
<div class="sb-stat-label">Similarity Gates</div>
<div class="sb-stat-value sb-mono">MIN={MIN_SCORE:.2f} · REL={int(REL_SCORE * 100)}%</div>
</div>
<div class="sb-stat">
<div class="sb-stat-label">Reasoning Engine</div>
<div class="sb-stat-value">{"<span class='dot dot-green'></span>" + html.escape(LLM_MODEL_NAME) if HAS_LLM else "<span class='dot dot-amber'></span>Not configured (chat disabled)"}</div>
</div>
""",
    unsafe_allow_html=True,
)

st.sidebar.markdown('<div class="sb-section-label">Query Hyperparameters</div>', unsafe_allow_html=True)
k = st.sidebar.slider("Top-k", 1, 8, 4)
routing = st.sidebar.radio(
    "Routing",
    ["Auto", "Always analyze incident", "Always chat"],
    help="Auto lets the LLM decide whether a message is a technical incident or normal conversation.",
)
st.sidebar.divider()
if st.sidebar.button("🗑️ Clear chat", width="stretch"):
    st.session_state.messages = []
    st.rerun()

# Hero Header + Live Pipeline Architecture Strip
llm_pill = (
    f'<span class="hero-pill"><span class="dot dot-green"></span>LLM: {html.escape(LLM_MODEL_NAME)}</span>'
    if HAS_LLM
    else '<span class="hero-pill"><span class="dot dot-amber"></span>Mode: Heuristic Fallback</span>'
)
st.markdown(
    f"""
<div class="hero-shell">
<div class="hero-top">
<div>
<div class="hero-eyebrow"><span class="dot dot-cyan"></span>Synthetic KB Prototype · Human-in-the-Loop RCA</div>
<h1 class="hero-title">Data Center Incident RCA Assistant</h1>
<div class="hero-sub">Hybrid semantic retrieval, threshold-gated evidence filtering, citation-validated root-cause analysis, and operator chat.</div>
</div>
<div class="hero-pills">
<span class="hero-pill">📚 {DOC_COUNT} Docs / {len(index.chunks)} Chunks</span>
<span class="hero-pill">📐 {html.escape(VEC_DIM_STR)} · Top-{k}</span>
{llm_pill}
</div>
</div>
<div class="pipe-strip">
<span class="pipe-node">1. Ingest (*.md)</span><span class="pipe-arrow">→</span>
<span class="pipe-node">2. Chunk (500 / 100 overlap)</span><span class="pipe-arrow">→</span>
<span class="pipe-node active">3. {html.escape(str(index.backend))}</span><span class="pipe-arrow">→</span>
<span class="pipe-node">4. Filter (≥{MIN_SCORE:.1f} &amp; ≥{int(REL_SCORE * 100)}% top)</span><span class="pipe-arrow">→</span>
<span class="pipe-node active">5. {"LLM JSON" if HAS_LLM else "Heuristic Ranker"}</span><span class="pipe-arrow">→</span>
<span class="pipe-node">6. Citation Validator</span>
</div>
</div>
""",
    unsafe_allow_html=True,
)

CHAT_SYSTEM = (
    "You are a friendly, concise assistant inside a data-center incident root-cause analysis tool. "
    "You answer any question: casual talk, general knowledge, and technical questions about IT infrastructure, "
    "networking, storage, power, cooling and root cause analysis. "
    "Sometimes a KNOWLEDGE BASE section is provided with chunk ids in square brackets. If it is relevant, use it and cite the "
    "ids like [INC-009#0]. If it is not relevant, ignore it and answer from general knowledge, saying that this part is "
    "general knowledge and not from the knowledge base. Never invent incident details, logs, or knowledge-base documents. "
    "If the user describes a real fault and wants diagnosis, encourage them to give symptoms or logs. Be honest when unsure."
)

ROUTER_SYSTEM = """Classify the user's latest message. Reply with exactly one word.
INCIDENT = describes a technical problem to diagnose: outage, error, alert, failure, slowness, crash, log output, hardware/network/storage/power/cooling/service issue.
CHAT = anything else: greetings, small talk, general or non-technical questions, definitions, advice, thanks.
Examples:
"hey how are you" -> CHAT
"who won the cricket match" -> CHAT
"what does RAID mean" -> CHAT
"write a poem about rain" -> CHAT
"database writes fail, disk is 100% full" -> INCIDENT
"users can't reach the site, BGP session is down" -> INCIDENT
"server fans are loud and rack temp alarm is on" -> INCIDENT
"OOM killer killed my service" -> INCIDENT"""


def _redact(t):
    return re.sub(r"(gsk_|sk-|Bearer\s+)\S+", "[hidden]", t)


def llm_chat(messages, max_tokens=600, temperature=0.3):
    base = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    model = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
    r = requests.post(
        f"{base}/chat/completions",
        timeout=60,
        headers={"Authorization": f"Bearer {(os.getenv('LLM_API_KEY') or '').strip()}"},
        json={"model": model, "temperature": temperature, "max_tokens": max_tokens, "messages": messages},
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()


def route(text):
    if routing == "Always analyze incident":
        return "incident"
    if routing == "Always chat":
        return "chat"
    try:
        ans = llm_chat(
            [{"role": "system", "content": ROUTER_SYSTEM}, {"role": "user", "content": text}],
            max_tokens=5,
            temperature=0,
        )
        return "incident" if "INCIDENT" in ans.upper() else "chat"
    except Exception:
        return "incident"  # router failed: default to the RCA pipeline


ROUTE_LABEL = {
    "chat_kb": "Routed to: chat + knowledge-base context (cited)",
    "incident": "Routed to: incident analysis (knowledge-base RAG)",
    "chat": "Routed to: general chat (LLM, not grounded in KB)",
}

ROUTE_BADGE_CLASS = {
    "chat_kb": "route-chat_kb",
    "incident": "route-incident",
    "chat": "route-chat",
}


def _render_route_pill(route_key):
    if not route_key:
        return
    cls = ROUTE_BADGE_CLASS.get(route_key, "route-chat")
    label = ROUTE_LABEL.get(route_key, route_key)
    st.markdown(
        f'<div class="pill-row"><span class="route-pill {cls}">{html.escape(label)}</span></div>',
        unsafe_allow_html=True,
    )


def _render_evidence_cards(hits):
    if not hits:
        st.caption("No evidence chunks matched the similarity threshold.")
        return
    for h in hits:
        score = float(h.get("score", 0.0))
        pct = max(0, min(100, int(round(score * 100))))
        cat = h.get("category")
        meta = f" · {html.escape(str(cat))}" if cat else ""
        st.markdown(
            f"""
<div class="ev-card">
<div class="ev-card-head">
<div><span class="ev-id">{html.escape(str(h['chunk_id']))}</span><span class="ev-meta">{meta}</span></div>
<div class="ev-score-wrap">
<div class="ev-score-bar"><div class="ev-score-fill" style="width:{pct}%;"></div></div>
<span class="ev-score-num">{score:.3f}</span>
</div>
</div>
<div class="ev-body">{html.escape(str(h['text']))}</div>
</div>
""",
            unsafe_allow_html=True,
        )


def render_result(out, hits):
    mode = out.get("mode", "none")
    mode_cls = {"llm": "mode-llm", "heuristic": "mode-heuristic"}.get(mode, "mode-none")
    hyps = out.get("hypotheses", [])
    err_html = (
        f'<span class="ev-meta">LLM fallback: {html.escape(str(out["llm_error"]))}</span>'
        if out.get("llm_error")
        else ""
    )
    st.markdown(
        f'<div class="pill-row">'
        f'<span class="mode-pill {mode_cls}">Mode: {html.escape(str(mode))}</span>'
        f'<span class="tech-chip">Hypotheses: {len(hyps)}</span>'
        f'<span class="tech-chip">Evidence Hits: {len(hits)}</span>'
        f'{err_html}'
        f'</div>',
        unsafe_allow_html=True,
    )

    if out.get("summary"):
        st.markdown(
            f'<div class="rca-summary"><div class="rca-summary-label">Diagnostic Summary</div>{html.escape(str(out["summary"]))}</div>',
            unsafe_allow_html=True,
        )

    if out.get("insufficient_evidence"):
        st.warning("Evidence may be insufficient; the knowledge base may not contain a relevant match.", icon="⚠️")

    if hyps:
        st.markdown('<div class="section-heading">Ranked Root Cause Hypotheses</div>', unsafe_allow_html=True)
        for h in hyps:
            conf = str(h.get("confidence", "low")).lower()
            conf_cls = f"conf-{conf}" if conf in ("high", "medium", "low") else "conf-low"
            ev_ids = h.get("evidence_ids", []) or []
            ev_html = (
                "".join(f'<span class="ev-tag">[{html.escape(str(e))}]</span>' for e in ev_ids)
                if ev_ids
                else '<span class="ev-meta">No valid citations</span>'
            )
            st.markdown(
                f"""
<div class="hyp-card">
<div class="hyp-header">
<div class="hyp-title-group">
<span class="hyp-rank">RANK #{html.escape(str(h.get('rank')))}</span>
<span class="hyp-cause">{html.escape(str(h.get('root_cause', '')))}</span>
</div>
<span class="conf-badge {conf_cls}">{html.escape(conf)} confidence</span>
</div>
<div class="hyp-reasoning">{html.escape(str(h.get('reasoning', '')))}</div>
<div class="ev-tags"><span class="ev-meta">Citations:</span>{ev_html}</div>
</div>
""",
                unsafe_allow_html=True,
            )

    steps = out.get("diagnostic_steps") or []
    missing = out.get("missing_info") or []
    if steps and missing:
        c1, c2 = st.columns(2)
        with c1:
            items = "".join(f"<li>{html.escape(str(s))}</li>" for s in steps)
            st.markdown(
                f'<div class="info-panel"><div class="info-panel-title">Suggested Diagnostic Runbook</div><ul>{items}</ul></div>',
                unsafe_allow_html=True,
            )
        with c2:
            items = "".join(f"<li>{html.escape(str(m))}</li>" for m in missing)
            st.markdown(
                f'<div class="info-panel"><div class="info-panel-title amber">Missing Telemetry / Info</div><ul>{items}</ul></div>',
                unsafe_allow_html=True,
            )
    elif steps:
        items = "".join(f"<li>{html.escape(str(s))}</li>" for s in steps)
        st.markdown(
            f'<div class="info-panel"><div class="info-panel-title">Suggested Diagnostic Runbook</div><ul>{items}</ul></div>',
            unsafe_allow_html=True,
        )
    elif missing:
        items = "".join(f"<li>{html.escape(str(m))}</li>" for m in missing)
        st.markdown(
            f'<div class="info-panel"><div class="info-panel-title amber">Missing Telemetry / Info</div><ul>{items}</ul></div>',
            unsafe_allow_html=True,
        )

    for p in out.get("validation_problems", []):
        st.error(p, icon="🚨")

    with st.expander(f"📄 Retrieved Vector Chunks ({len(hits)})"):
        _render_evidence_cards(hits)


def history_for_llm(kb_hits=None):
    system = CHAT_SYSTEM
    if kb_hits:
        system += "\n\nKNOWLEDGE BASE:\n" + "\n".join(f"[{h['chunk_id']}] {h['text']}" for h in kb_hits)
    msgs = [{"role": "system", "content": system}]
    for m in st.session_state.messages[-12:]:
        msgs.append({"role": m["role"], "content": m["text"]})
    return msgs


def run_incident(prompt):
    _render_route_pill("incident")
    with st.spinner("Searching knowledge base and analysing..."):
        out, hits = analyze(prompt, index, k)
    render_result(out, hits)
    top = out["hypotheses"][0]["root_cause"] if out.get("hypotheses") else "no match"
    st.session_state.messages.append(
        {
            "role": "assistant",
            "route": "incident",
            "text": f"(Analysed an incident. Top hypothesis: {top})",
            "result": out,
            "hits": hits,
        }
    )


if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "text": (
                "Hi! Chat with me normally, or describe a technical incident / paste logs and I'll analyse it automatically."
                if HAS_LLM
                else "Hi! Describe a technical incident or paste logs and I'll analyse it. (Set LLM_API_KEY to enable normal chat.)"
            ),
        }
    ]

tab_console, tab_arch, tab_eval = st.tabs(
    ["💬 Incident RCA Console", "🧬 RAG Architecture & KB Explorer", "📊 Evaluation Benchmarks"]
)

with tab_console:
    for m in st.session_state.messages:
        avatar = "🛡️" if m["role"] == "assistant" else "👤"
        with st.chat_message(m["role"], avatar=avatar):
            if m.get("route"):
                _render_route_pill(m["route"])
            if m.get("result"):
                render_result(m["result"], m["hits"])
            else:
                st.write(m["text"])
            if m.get("kb_hits"):
                with st.expander(f"📚 Knowledge-base context used ({len(m['kb_hits'])})"):
                    _render_evidence_cards(m["kb_hits"])

    quick_prompt = None
    if len(st.session_state.messages) <= 1:
        st.markdown('<div class="quick-label">Quick Demo Scenarios</div>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        samples = [
            (
                "🔌 Switch uplink flapping",
                "Users report intermittent packet loss. Switch logs show interface Gi0/1 link up/down every few seconds and CRC errors rising.",
            ),
            (
                "💾 Database disk 100% full",
                "Database writes are failing across primary node and disk monitoring shows /var/lib/mysql is 100% full.",
            ),
            (
                "🌡️ Rack thermal alarm",
                "Server fans are running at maximum RPM and rack intake temperature alarm is active.",
            ),
        ]
        for col, (label, sample_text) in zip((c1, c2, c3), samples):
            if col.button(label, width="stretch"):
                quick_prompt = sample_text

with tab_arch:
    st.markdown('<div class="section-heading">Pipeline Stages (rca.py)</div>', unsafe_allow_html=True)
    a1, a2, a3 = st.columns(3)
    stages = [
        (
            a1,
            "Stage 01 · Ingestion & Chunking",
            "Sliding-Window Markdown Split",
            f"Loads {DOC_COUNT} synthetic incident playbooks from data/kb/*.md, extracts metadata (category, root cause, diagnostic steps), and chunks text with size=500 and overlap=100 into {len(index.chunks)} chunks.",
        ),
        (
            a2,
            "Stage 02 · Dense / Sparse Indexing",
            str(index.backend),
            f"Encodes chunks into {VEC_DIM_STR} L2-normalized vectors and indexes them via FAISS inner-product search (with TF-IDF + cosine similarity fallback).",
        ),
        (
            a3,
            "Stage 03 · Grounded Reasoning & Validation",
            "Threshold Filter + Citation Guard",
            f"Filters top-{k} matches using floor MIN_SCORE={MIN_SCORE} and relative gate REL_SCORE={REL_SCORE}, then verifies every cited chunk_id exists in retrieved evidence.",
        ),
    ]
    for col, tag, title, desc in stages:
        with col:
            st.markdown(
                f"""
<div class="arch-card">
<div class="arch-step-num">{html.escape(tag)}</div>
<div class="arch-step-title">{html.escape(title)}</div>
<div class="arch-step-desc">{html.escape(desc)}</div>
</div>
""",
                unsafe_allow_html=True,
            )

    cat_counts = {}
    for c in index.chunks:
        cat = str(c.get("category", "unknown"))
        cat_counts[cat] = cat_counts.get(cat, 0) + 1
    max_cat = max(cat_counts.values()) if cat_counts else 1

    st.markdown('<div class="section-heading">Knowledge Base Coverage by Domain</div>', unsafe_allow_html=True)
    bars_html = ""
    for cat, cnt in sorted(cat_counts.items(), key=lambda x: (-x[1], x[0])):
        w = int(round((cnt / max_cat) * 100))
        bars_html += (
            f'<div class="cat-row">'
            f'<span class="cat-name">{html.escape(cat)}</span>'
            f'<div class="cat-bar-bg"><div class="cat-bar-fill" style="width:{w}%;"></div></div>'
            f'<span class="cat-count">{cnt} chunks</span>'
            f'</div>'
        )
    st.markdown(f'<div class="arch-card">{bars_html}</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-heading">Indexed Knowledge Base Chunks</div>', unsafe_allow_html=True)
    cat_filter = st.selectbox("Filter by category", ["All"] + sorted(cat_counts.keys()))
    shown = [c for c in index.chunks if cat_filter == "All" or c.get("category") == cat_filter]
    for c in shown:
        st.markdown(
            f"""
<div class="ev-card">
<div class="ev-card-head">
<div><span class="ev-id">{html.escape(str(c['chunk_id']))}</span><span class="ev-meta"> · {html.escape(str(c.get('category', 'unknown')))} · {html.escape(str(c.get('title', '')))}</span></div>
</div>
<div class="ev-body">{html.escape(str(c['text']))}</div>
</div>
""",
            unsafe_allow_html=True,
        )

with tab_eval:
    results_path = os.path.join("results", "results.json")
    if os.path.exists(results_path):
        try:
            eval_data = json.load(open(results_path, encoding="utf-8"))
        except Exception as e:
            eval_data = None
            st.error(f"Could not read {results_path}: {e}")
    else:
        eval_data = None

    if eval_data:
        s = eval_data.get("summary", {})
        st.markdown(
            f"""
<div class="kpi-grid">
<div class="kpi-card">
<div class="kpi-label">Semantic Top-1</div>
<div class="kpi-value">{html.escape(str(s.get('semantic_top1_category', 'N/A')))}</div>
<div class="kpi-sub">Category match on {html.escape(str(s.get('n_cases', '?')))} held-out incidents</div>
</div>
<div class="kpi-card">
<div class="kpi-label">Semantic Recall@{html.escape(str(s.get('k', 4)))}</div>
<div class="kpi-value">{html.escape(str(s.get(f"semantic_recall@{s.get('k', 4)}", 'N/A')))}</div>
<div class="kpi-sub">vs Keyword Top-1: {html.escape(str(s.get('keyword_top1_category', 'N/A')))}</div>
</div>
<div class="kpi-card">
<div class="kpi-label">LLM Top-1 Keyword</div>
<div class="kpi-value">{html.escape(str(s.get('llm_top1_keyword_match', 'N/A')))}</div>
<div class="kpi-sub">Grounded root-cause synthesis</div>
</div>
<div class="kpi-card">
<div class="kpi-label">Avg Retrieval Latency</div>
<div class="kpi-value">{html.escape(str(s.get('avg_retrieval_latency_ms', 'N/A')))} ms</div>
<div class="kpi-sub">{html.escape(str(s.get('backend', '')))}</div>
</div>
</div>
""",
            unsafe_allow_html=True,
        )

        rows = eval_data.get("rows", [])
        if rows:
            st.markdown('<div class="section-heading">Held-Out Test Suite Matrix</div>', unsafe_allow_html=True)
            table_rows = []
            for idx_r, r in enumerate(rows, 1):
                table_rows.append(
                    {
                        "#": idx_r,
                        "Category": r.get("expected", ""),
                        "Incident Query": r.get("query", ""),
                        "Sem Top-1": "PASS" if r.get("sem_top1") else "MISS",
                        "Sem Recall@k": "PASS" if r.get("sem_recall@k") else "MISS",
                        "KW Top-1": "PASS" if r.get("kw_top1") else "MISS",
                        "LLM Top-1": (
                            "PASS" if r["llm_top1_keyword"] else "MISS"
                        ) if "llm_top1_keyword" in r else "-",
                    }
                )
            st.dataframe(table_rows, width="stretch", hide_index=True)
    else:
        st.info("No evaluation artifact found at `results/results.json`. Run `python evaluate.py` to generate benchmark metrics.")

typed_prompt = st.chat_input("Message the assistant, ask an infra question, or paste incident logs...")
prompt = typed_prompt or quick_prompt
if prompt:
    with tab_console:
        st.session_state.messages.append({"role": "user", "text": prompt})
        with st.chat_message("user", avatar="👤"):
            st.write(prompt)
        with st.chat_message("assistant", avatar="🛡️"):
            if not HAS_LLM:
                run_incident(prompt)
            elif route(prompt) == "incident":
                run_incident(prompt)
            else:
                hits = index.search(prompt, k)
                if hits:
                    top = hits[0]["score"]
                    hits = [h for h in hits if h["score"] >= max(MIN_SCORE, REL_SCORE * top)]
                key = "chat_kb" if hits else "chat"
                _render_route_pill(key)
                try:
                    with st.spinner("Thinking..."):
                        reply = llm_chat(history_for_llm(hits))
                except Exception as e:
                    reply = f"Sorry, the LLM call failed: {_redact(str(e))[:200]}"
                st.write(reply)
                if hits:
                    with st.expander(f"📚 Knowledge-base context used ({len(hits)})"):
                        _render_evidence_cards(hits)
                st.session_state.messages.append({"role": "assistant", "route": key, "text": reply, "kb_hits": hits})
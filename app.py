"""
🐍 PythonHunter — Auto Job Finder & Outreach Tool
Production-ready Streamlit app for Python Developer jobs in Bangalore.
"""

import streamlit as st
import pandas as pd
import time
import json
import os
import sys
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
import threading

@contextmanager
def _no_spinner():
    """No-op context manager used as a placeholder when spinner isn't needed."""
    yield

# ─── Page config must be first ───────────────────────────────────────────────
st.set_page_config(
    page_title="PythonHunter · Bangalore Jobs",
    page_icon="🐍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Add project root to path ────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent))

# ─── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Inter:wght@300;400;500;600;700&display=swap');

/* Global */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Dark terminal aesthetic */
.stApp {
    background: #0a0e1a;
    color: #e2e8f0;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0d1117 !important;
    border-right: 1px solid #1e2a3a;
}

[data-testid="stSidebar"] .stMarkdown {
    color: #94a3b8;
}

/* Header */
.main-header {
    font-family: 'Space Mono', monospace;
    font-size: 2.4rem;
    font-weight: 700;
    background: linear-gradient(135deg, #38bdf8, #818cf8, #c084fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.5px;
    line-height: 1.1;
}

.sub-header {
    font-family: 'Space Mono', monospace;
    font-size: 0.85rem;
    color: #38bdf8;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 0.3rem;
}

/* Cards */
.job-card {
    background: #0f1623;
    border: 1px solid #1e2a3a;
    border-left: 3px solid #38bdf8;
    border-radius: 8px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 0.8rem;
    transition: all 0.2s ease;
    position: relative;
}

.job-card:hover {
    border-left-color: #818cf8;
    background: #121a2e;
    transform: translateX(3px);
}

.job-card-title {
    font-size: 1.05rem;
    font-weight: 600;
    color: #e2e8f0;
    margin-bottom: 0.3rem;
}

.job-card-company {
    font-size: 0.9rem;
    color: #38bdf8;
    font-weight: 500;
}

.job-card-meta {
    font-size: 0.78rem;
    color: #64748b;
    margin-top: 0.3rem;
    font-family: 'Space Mono', monospace;
}

/* Platform badges */
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 600;
    font-family: 'Space Mono', monospace;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

.badge-indeed     { background: #1c2e1c; color: #4ade80; border: 1px solid #166534; }
.badge-naukri     { background: #2e1c1c; color: #f87171; border: 1px solid #991b1b; }
.badge-linkedin   { background: #1c1c2e; color: #60a5fa; border: 1px solid #1d4ed8; }
.badge-glassdoor  { background: #2e2a1c; color: #fbbf24; border: 1px solid #92400e; }
.badge-wellfound  { background: #2a1c2e; color: #c084fc; border: 1px solid #7e22ce; }

/* Stats boxes */
.stat-box {
    background: #0f1623;
    border: 1px solid #1e2a3a;
    border-radius: 10px;
    padding: 1.2rem;
    text-align: center;
}

.stat-number {
    font-family: 'Space Mono', monospace;
    font-size: 2.2rem;
    font-weight: 700;
    color: #38bdf8;
    line-height: 1;
}

.stat-label {
    font-size: 0.75rem;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-top: 0.4rem;
}

/* Email box */
.email-box {
    background: #080d16;
    border: 1px solid #1e3a5a;
    border-radius: 8px;
    padding: 1.4rem;
    font-family: 'Space Mono', monospace;
    font-size: 0.82rem;
    color: #94a3b8;
    white-space: pre-wrap;
    word-wrap: break-word;
    line-height: 1.7;
    max-height: 400px;
    overflow-y: auto;
}

/* Score meter */
.score-bar-container {
    background: #1e2a3a;
    border-radius: 20px;
    height: 8px;
    width: 100%;
    margin: 6px 0;
}

.score-bar-fill {
    height: 8px;
    border-radius: 20px;
    background: linear-gradient(90deg, #38bdf8, #818cf8);
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #0ea5e9, #6366f1) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    letter-spacing: 0.3px !important;
    transition: all 0.2s ease !important;
    font-family: 'Inter', sans-serif !important;
}

.stButton > button:hover {
    opacity: 0.9 !important;
    transform: translateY(-1px) !important;
}

/* Input fields */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div {
    background: #0f1623 !important;
    border: 1px solid #1e2a3a !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: #0d1117;
    border-bottom: 1px solid #1e2a3a;
    gap: 0;
}

.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: #64748b;
    font-family: 'Space Mono', monospace;
    font-size: 0.82rem;
    letter-spacing: 0.5px;
    padding: 12px 20px;
}

.stTabs [aria-selected="true"] {
    color: #38bdf8 !important;
    border-bottom: 2px solid #38bdf8 !important;
    background: transparent !important;
}

/* Terminal cursor blink */
@keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0; }
}

.cursor {
    display: inline-block;
    width: 8px;
    height: 16px;
    background: #38bdf8;
    animation: blink 1s infinite;
    margin-left: 3px;
    vertical-align: middle;
}

/* Skill pill */
.skill-pill {
    display: inline-block;
    background: #0f1e33;
    color: #60a5fa;
    border: 1px solid #1e3a5a;
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 0.72rem;
    font-family: 'Space Mono', monospace;
    margin: 2px 2px;
}

.skill-pill.missing {
    background: #1e0f0f;
    color: #f87171;
    border-color: #5a1e1e;
}

/* Section title */
.section-title {
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    color: #38bdf8;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin: 1.2rem 0 0.6rem 0;
    padding-bottom: 0.4rem;
    border-bottom: 1px solid #1e2a3a;
}

/* Alert/info boxes */
.info-box {
    background: #0f1e33;
    border: 1px solid #1e3a5a;
    border-left: 3px solid #38bdf8;
    border-radius: 6px;
    padding: 0.8rem 1rem;
    font-size: 0.85rem;
    color: #94a3b8;
    margin: 0.5rem 0;
}

/* Divider */
.divider {
    border: none;
    border-top: 1px solid #1e2a3a;
    margin: 1.5rem 0;
}

/* Scrollbar */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #0a0e1a; }
::-webkit-scrollbar-thumb { background: #1e2a3a; border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: #2a3a4a; }

/* Copy button */
.copy-hint {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    color: #38bdf8;
    cursor: pointer;
}

/* Expander */
.streamlit-expanderHeader {
    background: #0f1623 !important;
    border: 1px solid #1e2a3a !important;
    color: #94a3b8 !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.82rem !important;
}

/* dataframe */
.dataframe { font-size: 0.8rem !important; }
</style>
""", unsafe_allow_html=True)


# ─── Session State ────────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "jobs": [],
        "selected_job": None,
        "resume_text": "",
        "jd_text": "",
        "jd_analysis": None,
        "generated_email": None,
        "resume_score": None,
        "scraping": False,
        "anthropic_key": "",
        "hunter_key": "",
        "search_done": False,
        "email_tone": "Professional",
        "recruiter_name": "",
        "saved_emails": [],
        # JD filter conditions: list of condition dicts
        "jd_filter_conditions": [],
        # Cache: job_key → (passed, results) so AI checks aren't repeated
        "filter_cache": {},
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()


# ─── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 1rem 0 0.5rem 0;">
        <div style="font-family:'Space Mono',monospace; font-size:1.5rem; font-weight:700;
            background:linear-gradient(135deg,#38bdf8,#818cf8,#c084fc);
            -webkit-background-clip:text; -webkit-text-fill-color:transparent;
            background-clip:text;">
            🐍 PythonHunter
        </div>
        <div style="font-size:0.68rem; color:#38bdf8; letter-spacing:2px;
            text-transform:uppercase; margin-top:0.3rem;">
            Bangalore · Auto Outreach
        </div>
    </div>
    <hr style="border-color:#1e2a3a; margin:0.8rem 0;">
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">🔑 API Configuration</div>', unsafe_allow_html=True)

    anthropic_key = st.text_input(
        "Anthropic API Key",
        type="password",
        value=st.session_state.anthropic_key,
        placeholder="sk-ant-...",
        help="Required for AI email generation and JD analysis"
    )
    if anthropic_key:
        st.session_state.anthropic_key = anthropic_key

    hunter_key = st.text_input(
        "Hunter.io API Key (optional)",
        type="password",
        value=st.session_state.hunter_key,
        placeholder="Free at hunter.io",
        help="Improves recruiter email discovery. Get free at hunter.io"
    )
    if hunter_key:
        st.session_state.hunter_key = hunter_key

    st.markdown('<div class="section-title">🔍 Search Settings</div>', unsafe_allow_html=True)

    job_keyword = st.text_input(
        "Job Title",
        value="Python Developer",
        placeholder="Python Developer"
    )

    location = st.selectbox(
        "Location",
        ["Bangalore", "Bengaluru", "Bangalore, Karnataka", "Remote (Bangalore-based)"],
        index=0
    )

    platforms = st.multiselect(
        "Platforms to Search",
        ["Indeed", "Naukri", "LinkedIn", "Glassdoor", "Wellfound"],
        default=["LinkedIn"]
    )

    max_jobs = st.slider("Max jobs per platform", 5, 30, 10)

    # ── JD Filter Conditions ────────────────────────────────────────────────
    st.markdown('<div class="section-title">🔎 JD Filter Rules</div>', unsafe_allow_html=True)
    st.markdown("""<div style="font-size:0.72rem; color:#475569; margin-bottom:0.6rem; line-height:1.5;">
        Rules auto-hide jobs that don't pass. Applied live on the Jobs tab.
    </div>""", unsafe_allow_html=True)

    from utils.jd_filter import PRESET_CONDITIONS

    # Preset toggles
    with st.expander("⚡ Quick Presets", expanded=False):
        for key, preset in PRESET_CONDITIONS.items():
            already = any(c.get("preset_key") == key for c in st.session_state.jd_filter_conditions)
            checked = st.checkbox(
                preset["label"], value=already,
                help=preset["description"], key=f"preset_{key}"
            )
            if checked and not already:
                st.session_state.jd_filter_conditions.append({
                    "type": "preset", "preset_key": key,
                    "label": preset["label"], "mode": preset["mode"],
                    "field": preset["field"], "keywords": preset["keywords"],
                })
                st.session_state.filter_cache = {}
            elif not checked and already:
                st.session_state.jd_filter_conditions = [
                    c for c in st.session_state.jd_filter_conditions if c.get("preset_key") != key
                ]
                st.session_state.filter_cache = {}

    # Custom rule builder
    with st.expander("➕ Add Custom Rule", expanded=False):
        cust_label = st.text_input("Rule label", placeholder="e.g. No night shifts", key="cust_label")
        cust_field = st.selectbox("Check in", ["JD text", "Job title", "Company name"], key="cust_field")
        cust_mode  = st.selectbox("Condition", ["Must NOT contain", "Must contain"], key="cust_mode")
        cust_kw    = st.text_input("Keyword / phrase", placeholder="e.g. bond, night shift", key="cust_kw")
        use_ai     = st.checkbox("Use AI to evaluate (Claude)", key="cust_ai",
                                  help="Write a yes/no question — Claude reads the full JD.")
        ai_q = ""
        if use_ai:
            ai_q = st.text_area("AI question (yes/no)",
                placeholder="Does this JD require more than 7 years of experience?",
                key="cust_ai_q", height=68)
        if st.button("＋ Add Rule", key="add_rule_btn", use_container_width=True):
            if use_ai and ai_q:
                st.session_state.jd_filter_conditions.append({
                    "type": "ai", "label": cust_label or f"AI: {ai_q[:38]}…",
                    "instruction": ai_q, "mode": "must_contain", "field": "jd",
                })
                st.session_state.filter_cache = {}
                st.success("AI rule added!")
            elif cust_kw:
                field_map = {"JD text": "jd", "Job title": "title", "Company name": "company"}
                mode_map  = {"Must NOT contain": "must_not_contain", "Must contain": "must_contain"}
                st.session_state.jd_filter_conditions.append({
                    "type": "keyword",
                    "label": cust_label or f"{cust_mode}: '{cust_kw}'",
                    "field": field_map[cust_field], "mode": mode_map[cust_mode],
                    "keyword": cust_kw,
                })
                st.session_state.filter_cache = {}
                st.success("Rule added!")
            else:
                st.warning("Enter a keyword or AI question.")

    # Active rules display
    active_rules = st.session_state.jd_filter_conditions
    if active_rules:
        st.markdown(f"""<div style="font-size:0.72rem;color:#38bdf8;
            font-family:'Space Mono',monospace;margin:0.4rem 0 0.2rem 0;">
            {len(active_rules)} active rule{"s" if len(active_rules)!=1 else ""}
        </div>""", unsafe_allow_html=True)
        to_delete = None
        for i, cond in enumerate(active_rules):
            icon = "🤖" if cond.get("type")=="ai" else ("✅" if cond.get("mode")=="must_contain" else "🚫")
            c_l, c_r = st.columns([5, 1])
            with c_l:
                st.markdown(f"""<div style="font-size:0.71rem;color:#64748b;
                    padding:2px 0;font-family:'Space Mono',monospace;
                    overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">
                    {icon} {cond['label']}</div>""", unsafe_allow_html=True)
            with c_r:
                if st.button("✕", key=f"del_rule_{i}", help="Remove rule"):
                    to_delete = i
        if to_delete is not None:
            st.session_state.jd_filter_conditions.pop(to_delete)
            st.session_state.filter_cache = {}
            st.rerun()
        if st.button("🗑️ Clear All Rules", key="clear_all_rules", use_container_width=True):
            st.session_state.jd_filter_conditions = []
            st.session_state.filter_cache = {}
            st.rerun()
    else:
        st.markdown("""<div style="font-size:0.72rem;color:#334155;
            font-family:'Space Mono',monospace;padding:4px 0;">
            No rules — all jobs shown</div>""", unsafe_allow_html=True)

    st.markdown('<div class="section-title">✍️ Email Settings</div>', unsafe_allow_html=True)

    email_tone = st.selectbox(
        "Email Tone",
        ["Professional", "Enthusiastic", "Concise", "Story-led"],
        index=0
    )
    st.session_state.email_tone = email_tone

    recruiter_name = st.text_input(
        "Recruiter Name (if known)",
        placeholder="Leave blank for 'Hiring Manager'",
        value=st.session_state.recruiter_name
    )
    st.session_state.recruiter_name = recruiter_name

    st.markdown('<hr style="border-color:#1e2a3a;">', unsafe_allow_html=True)

    # Search button
    search_btn = st.button("🚀 Hunt Jobs Now", use_container_width=True, type="primary")

    st.markdown("""
    <div style="font-size:0.68rem; color:#334155; text-align:center; margin-top:1rem; line-height:1.6;">
        Fetches jobs posted in last 24h.<br>
        AI-powered email outreach via Claude.<br>
        <span style="color:#1e3a5a;">——————————————</span><br>
        Built with ❤️ for Python devs
    </div>
    """, unsafe_allow_html=True)


# ─── Main Content ─────────────────────────────────────────────────────────────
# Header
col_h1, col_h2 = st.columns([3, 1])
with col_h1:
    st.markdown("""
    <div class="main-header">Python Job Hunter</div>
    <div class="sub-header">↳ Auto-scout · Email finder · AI outreach</div>
    """, unsafe_allow_html=True)
with col_h2:
    now = datetime.now().strftime("%d %b %Y, %H:%M")
    st.markdown(f"""
    <div style="text-align:right; padding-top:0.8rem;">
        <div style="font-family:'Space Mono',monospace; font-size:0.7rem; color:#38bdf8;">LIVE SCAN</div>
        <div style="font-family:'Space Mono',monospace; font-size:0.68rem; color:#334155;">{now}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<hr style="border-color:#1e2a3a; margin:0.5rem 0 1rem 0;">', unsafe_allow_html=True)

# ─── Job Scraping Logic ───────────────────────────────────────────────────────
if search_btn:
    if not platforms:
        st.error("Please select at least one platform.")
    else:
        st.session_state.jobs = []
        st.session_state.search_done = False

        progress_container = st.container()
        with progress_container:
            prog_bar = st.progress(0)
            status_text = st.empty()

        try:
            from utils.scrapers import (
                scrape_indeed, scrape_naukri, scrape_linkedin,
                scrape_glassdoor, scrape_wellfound, find_recruiter_email
            )

            scrapers = {
                "Indeed": scrape_indeed,
                "Naukri": scrape_naukri,
                "LinkedIn": scrape_linkedin,
                "Glassdoor": scrape_glassdoor,
                "Wellfound": scrape_wellfound,
            }

            all_jobs = []
            total = len(platforms)
            for i, platform in enumerate(platforms):
                status_text.markdown(f"""
                <div class="info-box">
                    <span style="color:#38bdf8; font-family:'Space Mono',monospace;">⟳</span>
                    Scanning <strong style="color:#e2e8f0;">{platform}</strong>
                    for <em>{job_keyword}</em> in {location}...
                </div>
                """, unsafe_allow_html=True)

                scraper_fn = scrapers.get(platform)
                if scraper_fn:
                    try:
                        jobs = scraper_fn(keyword=job_keyword, location=location.split(",")[0], max_jobs=max_jobs)
                        all_jobs.extend(jobs)
                    except Exception as e:
                        st.warning(f"⚠️ {platform} scrape failed: {e}")

                prog_bar.progress((i + 1) / total)
                time.sleep(0.4)  # Polite delay

            # Find recruiter emails
            if all_jobs:
                status_text.markdown("""
                <div class="info-box">
                    <span style="color:#38bdf8;">🔍</span> Discovering recruiter emails...
                </div>
                """, unsafe_allow_html=True)

                seen = set()
                unique_jobs = []
                for job in all_jobs:
                    key = (job["company"].lower(), job["title"].lower())
                    if key not in seen:
                        seen.add(key)
                        job["recruiter_email"] = find_recruiter_email(
                            job["company"],
                            st.session_state.hunter_key or None
                        )
                        unique_jobs.append(job)

                st.session_state.jobs = unique_jobs
                st.session_state.search_done = True

            prog_bar.progress(1.0)
            status_text.markdown(f"""
            <div class="info-box" style="border-left-color:#4ade80; background:#0f2e1a;">
                ✅ <strong style="color:#4ade80;">Found {len(st.session_state.jobs)} unique jobs</strong>
                across {len(platforms)} platforms in {location}
            </div>
            """, unsafe_allow_html=True)
            time.sleep(1)
            status_text.empty()
            prog_bar.empty()

        except Exception as e:
            st.error(f"Search error: {e}")


# ─── Main Tabs ────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "  🎯  Jobs Found  ",
    "  📄  Resume & JD  ",
    "  📧  Email Outreach  ",
    "  📊  Analytics  ",
])


# ══════════════════════════════════════════════════════════════
# TAB 1: JOBS FOUND
# ══════════════════════════════════════════════════════════════
with tab1:
    jobs = st.session_state.jobs

    if not jobs:
        st.markdown("""
        <div style="text-align:center; padding:4rem 2rem; color:#334155;">
            <div style="font-size:3rem;">🐍</div>
            <div style="font-family:'Space Mono',monospace; font-size:1.1rem; color:#1e3a5a; margin-top:1rem;">
                No jobs fetched yet
            </div>
            <div style="font-size:0.85rem; margin-top:0.5rem; color:#1e2a3a;">
                Configure your search in the sidebar and click <strong style="color:#38bdf8;">Hunt Jobs Now</strong>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        from utils.jd_filter import apply_filters

        active_conditions = st.session_state.jd_filter_conditions
        has_ai_rules = any(c.get("type") == "ai" for c in active_conditions)

        # ── Run JD filters (with cache) ──────────────────────────────────────
        filter_results_map = {}   # job_idx → (passed, rule_results)
        if active_conditions:
            ai_key = st.session_state.anthropic_key if has_ai_rules else None
            if has_ai_rules and not ai_key:
                st.warning("⚠️ AI filter rules require an Anthropic API key in the sidebar.")

            run_spinner = has_ai_rules and ai_key  # only show spinner for AI checks
            with (st.spinner("🤖 Running AI filter checks on JDs…") if run_spinner else _no_spinner()):
                for idx, job in enumerate(jobs):
                    cache_key = f"{job['company']}::{job['title']}::{','.join(c['label'] for c in active_conditions)}"
                    if cache_key in st.session_state.filter_cache:
                        filter_results_map[idx] = st.session_state.filter_cache[cache_key]
                    else:
                        passed, results = apply_filters(job, active_conditions, ai_key)
                        filter_results_map[idx] = (passed, results)
                        st.session_state.filter_cache[cache_key] = (passed, results)

        # ── Stats row ────────────────────────────────────────────────────────
        platforms_in_results = list(set(j["platform"] for j in jobs))
        total_filtered_out = sum(1 for idx in range(len(jobs)) if idx in filter_results_map and not filter_results_map[idx][0])
        passing_count = len(jobs) - total_filtered_out if active_conditions else len(jobs)

        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            st.markdown(f"""<div class="stat-box">
                <div class="stat-number">{len(jobs)}</div>
                <div class="stat-label">Total Found</div>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""<div class="stat-box">
                <div class="stat-number" style="color:#4ade80;">{passing_count}</div>
                <div class="stat-label">Passed Filters</div>
            </div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""<div class="stat-box">
                <div class="stat-number" style="color:#f87171;">{total_filtered_out}</div>
                <div class="stat-label">Filtered Out</div>
            </div>""", unsafe_allow_html=True)
        with c4:
            emails = sum(1 for j in jobs if j.get("recruiter_email"))
            st.markdown(f"""<div class="stat-box">
                <div class="stat-number">{emails}</div>
                <div class="stat-label">Emails Found</div>
            </div>""", unsafe_allow_html=True)
        with c5:
            rule_count = len(active_conditions)
            st.markdown(f"""<div class="stat-box">
                <div class="stat-number" style="color:#818cf8;">{rule_count}</div>
                <div class="stat-label">Active Rules</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Active rule summary banner ────────────────────────────────────────
        if active_conditions:
            pill_style = ("display:inline-block;background:#0f1e33;color:#818cf8;"
                          "border:1px solid #2d2a5e;border-radius:4px;padding:2px 9px;"
                          "font-size:0.7rem;font-family:monospace;margin:2px 2px;")
            pills_list = []
            for c in active_conditions:
                if c.get("type") == "ai":
                    icon = "\U0001f916"
                elif c.get("mode") == "must_contain":
                    icon = "\u2705"
                else:
                    icon = "\U0001f6ab"
                pills_list.append(
                    "<span style='" + pill_style + "'>" + icon + " " + c["label"] + "</span>"
                )
            rule_pills = "".join(pills_list)
            banner = (
                "<div style='background:#0c1525;border:1px solid #2d2a5e;"
                "border-left:3px solid #818cf8;border-radius:6px;"
                "padding:0.6rem 1rem;margin-bottom:1rem;'>"
                "<span style='font-size:0.7rem;color:#818cf8;font-family:monospace;"
                "letter-spacing:1px;'>ACTIVE FILTERS &nbsp;</span>"
                + rule_pills + "</div>"
            )
            st.markdown(banner, unsafe_allow_html=True)

        # ── Search/sort controls ─────────────────────────────────────────────
        f1, f2, f3, f4 = st.columns([2, 2, 2, 2])
        with f1:
            filter_platform = st.selectbox("Platform", ["All"] + platforms_in_results)
        with f2:
            sort_by = st.selectbox("Sort By", ["Platform", "Company", "Title"])
        with f3:
            search_company = st.text_input("Search company…", placeholder="e.g. Flipkart")
        with f4:
            show_hidden = st.toggle("Show filtered-out jobs", value=False,
                                    help="Show jobs that failed your rules, with reasons why")

        # ── Build display list ───────────────────────────────────────────────
        display_jobs = []
        for idx, job in enumerate(jobs):
            passed = True
            rule_results = []
            if active_conditions and idx in filter_results_map:
                passed, rule_results = filter_results_map[idx]

            if filter_platform != "All" and job["platform"] != filter_platform:
                continue
            if search_company and search_company.lower() not in job["company"].lower():
                continue

            # Decide whether to include based on toggle
            if passed or show_hidden:
                display_jobs.append((idx, job, passed, rule_results))

        if sort_by == "Company":
            display_jobs.sort(key=lambda x: x[1]["company"])
        elif sort_by == "Title":
            display_jobs.sort(key=lambda x: x[1]["title"])
        # Sort: passing jobs first when show_hidden is on
        if show_hidden:
            display_jobs.sort(key=lambda x: (0 if x[2] else 1))

        visible_passing = sum(1 for _, _, passed, _ in display_jobs if passed)
        visible_hidden  = sum(1 for _, _, passed, _ in display_jobs if not passed)

        hidden_part = (
            " + <span style='color:#ef4444'>" + str(visible_hidden) + " hidden</span>"
            if show_hidden and visible_hidden else ""
        )
        st.markdown(
            "<div style=\"font-family:monospace;font-size:0.72rem;color:#38bdf8;margin:0.5rem 0 1rem 0\">"
            "\u2192 Showing <span style='color:#4ade80'>" + str(visible_passing) + " passing</span>"
            + hidden_part + " of " + str(len(jobs)) + " total</div>",
            unsafe_allow_html=True
        )

        # ── Job card renderer (pure Streamlit — no HTML injection) ─────────────
        def render_job_card(idx, job, passed, rule_results):
            platform_name = job["platform"]
            badge_colors  = {
                "Indeed": "#4ade80", "Naukri": "#f87171",
                "LinkedIn": "#60a5fa", "Glassdoor": "#fbbf24", "Wellfound": "#c084fc",
            }
            badge_color  = badge_colors.get(platform_name, "#94a3b8")
            border_color = "#38bdf8" if passed else "#ef4444"
            bg_color     = "#0f1623" if passed else "#130a0a"
            opacity      = "1" if passed else "0.6"

            desc_preview = (job.get("description", "") or "")[:120]
            if desc_preview:
                desc_preview += "…"

            # Build rule pills HTML string safely (no f-string, no backslashes needed)
            pills_parts = []
            for r in rule_results:
                if r["passed"]:
                    style = ("display:inline-block;background:#0f2e1a;color:#4ade80;"
                             "border:1px solid #166534;border-radius:3px;padding:1px 7px;"
                             "font-size:0.66rem;font-family:monospace;margin:1px 2px;")
                    pills_parts.append("<span style='" + style + "'>\u2713 " + r["label"] + "</span>")
                else:
                    short = r["reason"][:38]
                    style = ("display:inline-block;background:#2e0f0f;color:#f87171;"
                             "border:1px solid #991b1b;border-radius:3px;padding:1px 7px;"
                             "font-size:0.66rem;font-family:monospace;margin:1px 2px;")
                    pills_parts.append("<span style='" + style + "'>\u2717 " + r["label"] + ": " + short + "</span>")

            pills_html   = ("<div style='margin-top:6px'>" + "".join(pills_parts) + "</div>") if pills_parts else ""
            filtered_tag = ("<span style='font-size:0.68rem;color:#ef4444;font-family:monospace;"
                            "background:#2e0f0f;padding:2px 8px;border-radius:3px;"
                            "border:1px solid #991b1b;margin-right:6px'>FILTERED</span>") if not passed else ""
            email_part   = "&nbsp;&middot;&nbsp; \U0001f4e7 " + job["recruiter_email"] if job.get("recruiter_email") else ""
            desc_part    = "<div style='font-size:0.8rem;color:#475569;margin-top:4px'>" + desc_preview + "</div>" if desc_preview else ""

            # Assemble card as one clean Python string — no triple-quote f-string
            card = (
                "<div style='background:" + bg_color + ";border:1px solid #1e2a3a;"
                "border-left:3px solid " + border_color + ";border-radius:8px;"
                "padding:1.1rem 1.3rem;opacity:" + opacity + ";transition:all 0.2s'>"

                "<div style='display:flex;justify-content:space-between;align-items:flex-start'>"
                "<div>"
                "<div style='font-size:1rem;font-weight:600;color:#e2e8f0'>" + job["title"] + "</div>"
                "<div style='font-size:0.88rem;color:#38bdf8;font-weight:500;margin-top:2px'>" + job["company"] + "</div>"
                "</div>"
                "<div style='display:flex;align-items:center'>"
                + filtered_tag +
                "<span style='display:inline-block;padding:2px 10px;border-radius:20px;"
                "font-size:0.68rem;font-weight:600;font-family:monospace;text-transform:uppercase;"
                "color:" + badge_color + ";border:1px solid " + badge_color + "33;"
                "background:" + badge_color + "18'>" + platform_name + "</span>"
                "</div>"
                "</div>"

                "<div style='font-size:0.76rem;color:#64748b;margin-top:5px;font-family:monospace'>"
                "\U0001f4cd " + job["location"] + " &nbsp;&middot;&nbsp; \U0001f550 " + job["posted"]
                + email_part +
                "</div>"
                + desc_part + pills_html +
                "</div>"
            )
            st.markdown(card, unsafe_allow_html=True)

        # ── Render cards ─────────────────────────────────────────────────────
        for (idx, job, passed, rule_results) in display_jobs:
            col_card, col_action = st.columns([5, 1])
            with col_card:
                render_job_card(idx, job, passed, rule_results)
            with col_action:
                st.markdown("<br>", unsafe_allow_html=True)
                if passed:
                    if st.button("✉️ Outreach", key=f"select_{idx}", use_container_width=True):
                        st.session_state.selected_job = job
                        st.info(f"✅ Selected **{job['title']}** at **{job['company']}** → Email Outreach tab")
                else:
                    st.markdown(
                        "<div style='font-size:0.68rem;color:#5a1e1e;text-align:center;"
                        "padding:4px 0;font-family:monospace'>✗ filtered</div>",
                        unsafe_allow_html=True
                    )
                st.link_button("🔗 View", job.get("link", "#"), use_container_width=True)

        if not display_jobs:
            st.markdown("""
            <div style="text-align:center;padding:2.5rem 1rem;background:#0f1623;
                border:1px solid #1e2a3a;border-radius:8px;">
                <div style="font-size:2rem;">🚫</div>
                <div style="font-family:'Space Mono',monospace;font-size:0.9rem;
                    color:#f87171;margin-top:0.6rem;">All jobs filtered out</div>
                <div style="font-size:0.8rem;color:#475569;margin-top:0.4rem;">
                    Relax your filter rules in the sidebar or toggle "Show filtered-out jobs" above
                </div>
            </div>""", unsafe_allow_html=True)

        # ── Export ───────────────────────────────────────────────────────────
        st.markdown('<hr style="border-color:#1e2a3a;margin:1.5rem 0 1rem 0;">', unsafe_allow_html=True)
        passing_jobs = [job for (_, job, passed, _) in display_jobs if passed] or \
                       [job for (_, job, _, _) in display_jobs]
        df_export = pd.DataFrame(passing_jobs if passing_jobs else jobs)
        csv = df_export.to_csv(index=False)
        ec1, ec2 = st.columns(2)
        with ec1:
            st.download_button(
                "⬇️ Export Passing Jobs (CSV)",
                data=csv,
                file_name=f"python_jobs_bangalore_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with ec2:
            all_csv = pd.DataFrame(jobs).to_csv(index=False)
            st.download_button(
                "⬇️ Export All Jobs (CSV)",
                data=all_csv,
                file_name=f"python_jobs_all_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv",
                use_container_width=True,
            )


# ══════════════════════════════════════════════════════════════
# TAB 2: RESUME & JD
# ══════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-title">📄 Your Resume</div>', unsafe_allow_html=True)

    r1, r2 = st.columns(2)
    with r1:
        resume_text = st.text_area(
            "Paste your resume (plain text)",
            value=st.session_state.resume_text,
            height=300,
            placeholder="""JOHN DOE | Python Developer
john.doe@email.com | github.com/johndoe | +91-9876543210

SUMMARY
Python developer with 4 years building scalable backend systems...

SKILLS
Python 3.11, FastAPI, Django, PostgreSQL, Redis, AWS, Docker, Kubernetes

EXPERIENCE
Senior Python Developer @ TechCorp (2022–Present)
- Built microservices handling 10M+ requests/day
- Reduced API latency by 40% through caching strategies
...

EDUCATION
B.Tech Computer Science | IIT Bangalore | 2020""",
        )
        if resume_text:
            st.session_state.resume_text = resume_text

    with r2:
        jd_text = st.text_area(
            "Paste Job Description",
            value=st.session_state.jd_text,
            height=300,
            placeholder="""We are looking for a Senior Python Developer to join our growing team...

Requirements:
- 4+ years Python experience
- Django or FastAPI expertise
- PostgreSQL, Redis
- AWS or GCP
- Experience with microservices
- Strong problem-solving skills

Nice to have:
- Kubernetes
- Kafka/RabbitMQ
- Machine Learning exposure

About us: We are a fintech startup building next-gen payment infrastructure...""",
        )
        if jd_text:
            st.session_state.jd_text = jd_text

    col_a1, col_a2, col_a3 = st.columns(3)
    with col_a1:
        analyze_btn = st.button("🔬 Analyze JD", use_container_width=True)
    with col_a2:
        score_btn = st.button("🎯 Score Resume vs JD", use_container_width=True)
    with col_a3:
        clear_btn = st.button("🗑️ Clear All", use_container_width=True)

    if clear_btn:
        st.session_state.resume_text = ""
        st.session_state.jd_text = ""
        st.session_state.jd_analysis = None
        st.session_state.resume_score = None
        st.rerun()

    if analyze_btn:
        if not st.session_state.jd_text:
            st.error("Please paste a job description first.")
        elif not st.session_state.anthropic_key:
            st.error("Please enter your Anthropic API key in the sidebar.")
        else:
            with st.spinner("🤖 Analyzing JD with Claude..."):
                try:
                    from utils.ai_helper import analyze_job_description
                    analysis = analyze_job_description(st.session_state.jd_text, st.session_state.anthropic_key)
                    st.session_state.jd_analysis = analysis
                    st.success("✅ JD analyzed!")
                except Exception as e:
                    st.error(f"Analysis failed: {e}")

    if score_btn:
        if not st.session_state.resume_text:
            st.error("Please paste your resume first.")
        elif not st.session_state.jd_text:
            st.error("Please paste a job description first.")
        elif not st.session_state.anthropic_key:
            st.error("Please enter your Anthropic API key in the sidebar.")
        else:
            with st.spinner("🎯 Scoring your resume..."):
                try:
                    from utils.ai_helper import analyze_job_description, score_resume_against_jd
                    if not st.session_state.jd_analysis:
                        st.session_state.jd_analysis = analyze_job_description(
                            st.session_state.jd_text, st.session_state.anthropic_key
                        )
                    score = score_resume_against_jd(
                        st.session_state.resume_text,
                        st.session_state.jd_analysis,
                        st.session_state.anthropic_key
                    )
                    st.session_state.resume_score = score
                    st.success("✅ Resume scored!")
                except Exception as e:
                    st.error(f"Scoring failed: {e}")

    # Display JD Analysis
    if st.session_state.jd_analysis:
        analysis = st.session_state.jd_analysis
        st.markdown('<div class="section-title">🔬 JD Analysis</div>', unsafe_allow_html=True)

        a1, a2, a3 = st.columns(3)
        with a1:
            st.markdown(f"""<div class="stat-box">
                <div style="font-size:1.3rem; font-weight:700; color:#818cf8; font-family:'Space Mono',monospace;">
                    {analysis.get('seniority_level', 'Mid')}
                </div>
                <div class="stat-label">Seniority</div>
            </div>""", unsafe_allow_html=True)
        with a2:
            st.markdown(f"""<div class="stat-box">
                <div style="font-size:1rem; font-weight:700; color:#38bdf8; font-family:'Space Mono',monospace;">
                    {analysis.get('years_experience', 'N/A')}
                </div>
                <div class="stat-label">Experience</div>
            </div>""", unsafe_allow_html=True)
        with a3:
            st.markdown(f"""<div class="stat-box">
                <div style="font-size:1.3rem; font-weight:700; color:#4ade80; font-family:'Space Mono',monospace;">
                    {len(analysis.get('tech_stack', []))}
                </div>
                <div class="stat-label">Technologies</div>
            </div>""", unsafe_allow_html=True)

        b1, b2 = st.columns(2)
        with b1:
            skills_html = " ".join([f'<span class="skill-pill">{s}</span>' for s in analysis.get('required_skills', [])])
            st.markdown(f"""
            <div style="background:#0f1623; border:1px solid #1e2a3a; border-radius:8px; padding:1rem; margin-top:0.5rem;">
                <div style="font-size:0.7rem; color:#38bdf8; font-family:'Space Mono',monospace; letter-spacing:1px; margin-bottom:0.5rem;">
                    REQUIRED SKILLS
                </div>
                {skills_html}
            </div>""", unsafe_allow_html=True)

        with b2:
            nth_html = " ".join([f'<span class="skill-pill" style="background:#1a1e2e; color:#94a3b8;">{s}</span>' for s in analysis.get('nice_to_have', [])])
            tech_html = " ".join([f'<span class="skill-pill" style="background:#0f2e1a; color:#4ade80; border-color:#166534;">{s}</span>' for s in analysis.get('tech_stack', [])])
            st.markdown(f"""
            <div style="background:#0f1623; border:1px solid #1e2a3a; border-radius:8px; padding:1rem; margin-top:0.5rem;">
                <div style="font-size:0.7rem; color:#818cf8; font-family:'Space Mono',monospace; letter-spacing:1px; margin-bottom:0.5rem;">
                    TECH STACK
                </div>
                {tech_html}
                <div style="font-size:0.7rem; color:#64748b; font-family:'Space Mono',monospace; letter-spacing:1px; margin: 0.5rem 0;">
                    NICE TO HAVE
                </div>
                {nth_html}
            </div>""", unsafe_allow_html=True)

        if analysis.get("key_responsibilities"):
            with st.expander("📋 Key Responsibilities"):
                for r in analysis["key_responsibilities"]:
                    st.markdown(f"- {r}")

        if analysis.get("company_culture_hints"):
            with st.expander("🏢 Culture Signals"):
                for c in analysis["company_culture_hints"]:
                    st.markdown(f"- {c}")

    # Display Resume Score
    if st.session_state.resume_score:
        score = st.session_state.resume_score
        match = score.get("match_score", 0)
        color = "#4ade80" if match >= 70 else "#fbbf24" if match >= 50 else "#f87171"

        st.markdown('<div class="section-title">🎯 Resume Match Score</div>', unsafe_allow_html=True)

        sc1, sc2 = st.columns([1, 3])
        with sc1:
            st.markdown(f"""<div class="stat-box" style="border-color:{color}20; padding:1.5rem;">
                <div style="font-size:2.8rem; font-weight:700; color:{color}; font-family:'Space Mono',monospace; line-height:1;">
                    {match}%
                </div>
                <div class="stat-label">Match Score</div>
                <div style="margin-top:0.8rem;">
                    <div class="score-bar-container">
                        <div class="score-bar-fill" style="width:{match}%; background:linear-gradient(90deg,{color},{color}88);"></div>
                    </div>
                </div>
            </div>""", unsafe_allow_html=True)

        with sc2:
            st.markdown(f"""
            <div style="background:#0f1623; border:1px solid #1e2a3a; border-radius:8px; padding:1rem; height:100%;">
                <div style="font-size:0.7rem; color:#4ade80; font-family:'Space Mono',monospace; letter-spacing:1px; margin-bottom:0.4rem;">
                    MATCHING SKILLS
                </div>
                {"".join([f'<span class="skill-pill" style="background:#0f2e1a; color:#4ade80; border-color:#166534;">{s}</span>' for s in score.get("matching_skills", [])])}
                <div style="font-size:0.7rem; color:#f87171; font-family:'Space Mono',monospace; letter-spacing:1px; margin: 0.6rem 0 0.4rem 0;">
                    MISSING SKILLS
                </div>
                {"".join([f'<span class="skill-pill missing">{s}</span>' for s in score.get("missing_skills", [])])}
                <div style="font-size:0.82rem; color:#64748b; margin-top:0.8rem; font-style:italic;">
                    {score.get("summary", "")}
                </div>
            </div>""", unsafe_allow_html=True)

        if score.get("improvement_tips"):
            st.markdown('<div style="margin-top:0.8rem;"></div>', unsafe_allow_html=True)
            with st.expander("💡 Improvement Tips"):
                for tip in score["improvement_tips"]:
                    st.markdown(f"**→** {tip}")


# ══════════════════════════════════════════════════════════════
# TAB 3: EMAIL OUTREACH
# ══════════════════════════════════════════════════════════════
with tab3:
    if not st.session_state.selected_job:
        st.markdown("""
        <div style="text-align:center; padding:3rem 2rem; color:#334155;">
            <div style="font-size:3rem;">📧</div>
            <div style="font-family:'Space Mono',monospace; font-size:1rem; color:#1e3a5a; margin-top:1rem;">
                No job selected for outreach
            </div>
            <div style="font-size:0.85rem; margin-top:0.5rem; color:#1e2a3a;">
                Go to <strong style="color:#38bdf8;">Jobs Found</strong> tab → click ✉️ Outreach on any job
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        job = st.session_state.selected_job

        # Selected job info
        platform = job["platform"]
        badge_class = f"badge-{platform.lower()}"
        st.markdown(f"""
        <div class="job-card" style="border-left-color:#818cf8; margin-bottom:1.5rem;">
            <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                <div>
                    <div class="job-card-title">✉️ Crafting outreach for: {job['title']}</div>
                    <div class="job-card-company">{job['company']}</div>
                </div>
                <span class="badge {badge_class}">{platform}</span>
            </div>
            <div class="job-card-meta">
                📍 {job['location']} &nbsp;·&nbsp; 🕐 {job['posted']}
                &nbsp;·&nbsp; 📧 <span style="color:#38bdf8;">{job.get('recruiter_email', 'Not found')}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        e1, e2 = st.columns([1, 1])
        with e1:
            custom_recruiter = st.text_input(
                "Override Recruiter Name",
                value=st.session_state.recruiter_name or "",
                placeholder="e.g. Priya Sharma",
                key="custom_recruiter_override"
            )
            custom_email = st.text_input(
                "Override Recruiter Email",
                value=job.get("recruiter_email", ""),
                placeholder="recruiter@company.com"
            )
        with e2:
            override_tone = st.selectbox(
                "Email Tone",
                ["Professional", "Enthusiastic", "Concise", "Story-led"],
                index=["Professional", "Enthusiastic", "Concise", "Story-led"].index(st.session_state.email_tone),
                key="email_tone_override"
            )
            use_resume = st.checkbox("Include resume highlights in email", value=True)

        gen_btn = st.button("🤖 Generate AI Email", use_container_width=True, type="primary")

        if gen_btn:
            if not st.session_state.anthropic_key:
                st.error("Please enter your Anthropic API key in the sidebar.")
            elif not st.session_state.resume_text:
                st.warning("⚠️ No resume text found. Add your resume in **Resume & JD** tab for better emails.")
                use_default_resume = True
            else:
                use_default_resume = False

            if st.session_state.anthropic_key:
                with st.spinner("🤖 Claude is crafting your email..."):
                    try:
                        from utils.ai_helper import analyze_job_description, generate_cold_email

                        resume = st.session_state.resume_text if (use_resume and st.session_state.resume_text) else \
                            "Python developer with 4+ years experience in backend development, microservices, REST APIs, and cloud infrastructure."

                        jd = st.session_state.jd_text or job.get("description") or \
                            f"Python Developer role at {job['company']} in {job['location']}. Looking for experienced Python engineer."

                        if not st.session_state.jd_analysis:
                            st.session_state.jd_analysis = analyze_job_description(jd, st.session_state.anthropic_key)

                        email_data = generate_cold_email(
                            job=job,
                            resume_text=resume,
                            jd_analysis=st.session_state.jd_analysis,
                            recruiter_name=custom_recruiter or "",
                            api_key=st.session_state.anthropic_key,
                            tone=override_tone
                        )

                        # Update email with custom recruiter email
                        email_data["to"] = custom_email or job.get("recruiter_email", "")
                        st.session_state.generated_email = email_data
                        st.success("✅ Email generated!")

                    except Exception as e:
                        st.error(f"Email generation failed: {e}")

        # Show generated email
        if st.session_state.generated_email:
            email = st.session_state.generated_email

            st.markdown('<div class="section-title">📧 Generated Email</div>', unsafe_allow_html=True)

            # Email header info
            meta1, meta2 = st.columns(2)
            with meta1:
                st.markdown(f"""
                <div class="info-box">
                    <strong style="color:#38bdf8;">To:</strong> {email.get('to', 'recruiter@company.com')}<br>
                    <strong style="color:#38bdf8;">Subject:</strong> {email.get('subject', 'Application')}
                </div>""", unsafe_allow_html=True)
            with meta2:
                st.markdown(f"""
                <div class="info-box">
                    <strong style="color:#818cf8;">Tone:</strong> {override_tone}<br>
                    <strong style="color:#818cf8;">Generated:</strong> {datetime.now().strftime('%H:%M, %d %b %Y')}
                </div>""", unsafe_allow_html=True)

            # Full email display
            full_email = email.get("full_email", "")
            st.markdown(f'<div class="email-box">{full_email}</div>', unsafe_allow_html=True)

            # Action buttons
            b1, b2, b3, b4 = st.columns(4)
            with b1:
                st.download_button(
                    "⬇️ Download Email",
                    data=f"To: {email.get('to', '')}\nSubject: {email.get('subject', '')}\n\n{full_email}",
                    file_name=f"outreach_{job['company'].replace(' ', '_')}.txt",
                    mime="text/plain",
                    use_container_width=True
                )
            with b2:
                # Save to session
                if st.button("💾 Save Email", use_container_width=True):
                    st.session_state.saved_emails.append({
                        "job": f"{job['title']} @ {job['company']}",
                        "email": full_email,
                        "subject": email.get("subject", ""),
                        "to": email.get("to", ""),
                        "saved_at": datetime.now().strftime("%H:%M %d/%m/%Y")
                    })
                    st.success("Saved!")
            with b3:
                if st.button("🔄 Regenerate", use_container_width=True):
                    st.session_state.generated_email = None
                    st.rerun()
            with b4:
                # Follow-up
                if st.button("📨 Follow-up Draft", use_container_width=True):
                    if st.session_state.anthropic_key:
                        with st.spinner("Writing follow-up..."):
                            from utils.ai_helper import generate_follow_up_email
                            followup = generate_follow_up_email(
                                full_email, 3, job, st.session_state.anthropic_key
                            )
                            st.text_area("Follow-up Email:", value=followup, height=150)

        # Saved emails section
        if st.session_state.saved_emails:
            st.markdown('<div class="section-title">💾 Saved Emails</div>', unsafe_allow_html=True)
            for saved in reversed(st.session_state.saved_emails[-5:]):
                with st.expander(f"📧 {saved['job']} · {saved['saved_at']}"):
                    st.markdown(f"**To:** {saved['to']}  \n**Subject:** {saved['subject']}")
                    st.markdown(f'<div class="email-box">{saved["email"]}</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# TAB 4: ANALYTICS
# ══════════════════════════════════════════════════════════════
with tab4:
    jobs = st.session_state.jobs

    if not jobs:
        st.markdown("""
        <div style="text-align:center; padding:4rem 2rem; color:#334155;">
            <div style="font-size:3rem;">📊</div>
            <div style="font-family:'Space Mono',monospace; font-size:1rem; color:#1e3a5a; margin-top:1rem;">
                Run a job search first to see analytics
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        df = pd.DataFrame(jobs)

        st.markdown('<div class="section-title">📊 Job Market Analytics</div>', unsafe_allow_html=True)

        # Platform distribution
        ac1, ac2 = st.columns(2)
        with ac1:
            platform_counts = df["platform"].value_counts().reset_index()
            platform_counts.columns = ["Platform", "Count"]
            st.markdown("**Jobs by Platform**")
            for _, row in platform_counts.iterrows():
                pct = int(row["Count"] / len(df) * 100)
                color_map = {"Indeed": "#4ade80", "Naukri": "#f87171", "LinkedIn": "#60a5fa",
                             "Glassdoor": "#fbbf24", "Wellfound": "#c084fc"}
                color = color_map.get(row["Platform"], "#94a3b8")
                st.markdown(f"""
                <div style="margin: 6px 0;">
                    <div style="display:flex; justify-content:space-between; margin-bottom:3px;">
                        <span style="font-family:'Space Mono',monospace; font-size:0.8rem; color:{color};">{row['Platform']}</span>
                        <span style="font-family:'Space Mono',monospace; font-size:0.8rem; color:#64748b;">{row['Count']} ({pct}%)</span>
                    </div>
                    <div class="score-bar-container">
                        <div style="height:8px; border-radius:20px; width:{pct}%; background:{color};"></div>
                    </div>
                </div>""", unsafe_allow_html=True)

        with ac2:
            company_counts = df["company"].value_counts().head(8).reset_index()
            company_counts.columns = ["Company", "Count"]
            st.markdown("**Top Hiring Companies**")
            st.dataframe(
                company_counts,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Count": st.column_config.ProgressColumn(
                        "Openings", min_value=0, max_value=int(company_counts["Count"].max())
                    )
                }
            )

        # Full data table
        st.markdown('<div class="section-title">📋 All Jobs Data</div>', unsafe_allow_html=True)
        display_cols = ["platform", "title", "company", "location", "posted", "recruiter_email"]
        available_cols = [c for c in display_cols if c in df.columns]
        st.dataframe(
            df[available_cols],
            use_container_width=True,
            hide_index=True,
            column_config={
                "platform": "Platform",
                "title": "Job Title",
                "company": "Company",
                "location": "Location",
                "posted": "Posted",
                "recruiter_email": "Recruiter Email",
            }
        )

        st.markdown('<div class="section-title">💡 Market Insights</div>', unsafe_allow_html=True)
        total = len(df)
        with_email = df["recruiter_email"].notna().sum() if "recruiter_email" in df.columns else 0

        i1, i2, i3 = st.columns(3)
        with i1:
            st.markdown(f"""<div class="info-box">
                <strong style="color:#38bdf8;">📊 Data Coverage</strong><br>
                {total} jobs across {df['platform'].nunique()} platforms<br>
                <span style="color:#64748b; font-size:0.78rem;">All posted within last 24 hours</span>
            </div>""", unsafe_allow_html=True)
        with i2:
            st.markdown(f"""<div class="info-box">
                <strong style="color:#818cf8;">📧 Email Hit Rate</strong><br>
                {with_email}/{total} recruiter emails found<br>
                <span style="color:#64748b; font-size:0.78rem;">Add Hunter.io API for better results</span>
            </div>""", unsafe_allow_html=True)
        with i3:
            top_company = df["company"].value_counts().index[0] if len(df) > 0 else "N/A"
            st.markdown(f"""<div class="info-box">
                <strong style="color:#4ade80;">🏢 Most Active Recruiter</strong><br>
                {top_company}<br>
                <span style="color:#64748b; font-size:0.78rem;">Based on job postings count</span>
            </div>""", unsafe_allow_html=True)
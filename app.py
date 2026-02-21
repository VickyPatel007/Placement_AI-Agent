import streamlit as st
import datetime
import os

from utils import extract_text_from_pdf, send_email
from agents import (
    parse_resume_to_json,
    discover_opportunities,
    generate_cover_letter,
    generate_interview_questions
)

# ─────────── PAGE CONFIG ───────────
st.set_page_config(
    page_title="TOPS AI Job Ecosystem",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────── INJECT CSS + BOOTSTRAP ICONS ───────────
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "style.css")
    # Inject Bootstrap Icons CDN
    st.markdown(
        '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">',
        unsafe_allow_html=True
    )
    try:
        with open(css_path, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass

load_css()

# ─────────── SESSION STATE INIT ───────────
defaults = {
    "logs": [],
    "jobs_identified": 0,
    "successful_dispatches": 0,
    "api_fallbacks": 0,
    "interview_prep": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─────────── HELPERS ───────────
def log(msg: str, level: str = "info"):
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    st.session_state.logs.append({"time": ts, "msg": msg, "level": level})

def render_terminal(placeholder):
    html = '<div class="terminal-logger">'
    for entry in st.session_state.logs:
        cls = f"terminal-{entry['level']}"
        html += (
            f'<div class="terminal-line">'
            f'<span class="terminal-timestamp">[{entry["time"]}]</span> '
            f'<span class="{cls}">{entry["msg"]}</span>'
            f'</div>'
        )
    html += (
        '</div>'
        '<script>'
        'setTimeout(function(){'
        'var el=document.querySelector(".terminal-logger");'
        'if(el){el.scrollTop=el.scrollHeight;}'
        '},100);'
        '</script>'
    )
    placeholder.markdown(html, unsafe_allow_html=True)

def icon(name, size="1.1rem", color="inherit"):
    """Returns an inline Bootstrap Icon as HTML."""
    return f'<i class="bi bi-{name}" style="font-size:{size};color:{color};vertical-align:-0.15em;margin-right:6px;"></i>'

# ─────────── HEADER ───────────
st.markdown(
    f'<div class="tops-header">'
    f'{icon("briefcase-fill","2rem","#0288d1")}'
    f'<span class="gradient-text">TOPS Technologies</span>'
    f'</div>'
    f'<p class="header-sub">Agentic AI Job Application Ecosystem</p>',
    unsafe_allow_html=True
)

# ─────────── LIVE ANALYTICS ───────────
c1, c2, c3 = st.columns(3)
c1.metric(
    label="Jobs Identified",
    value=st.session_state.jobs_identified
)
c2.metric(
    label="Successful Dispatches",
    value=st.session_state.successful_dispatches
)
c3.metric(
    label="API Fallbacks / Skips",
    value=st.session_state.api_fallbacks
)

st.divider()

# ─────────── SIDEBAR ───────────
with st.sidebar:
    st.markdown(
        f'<p class="sidebar-title">{icon("gear-fill","1rem","#0288d1")} Configuration</p>',
        unsafe_allow_html=True
    )

    _secrets_path_1 = os.path.expanduser("~/.streamlit/secrets.toml")
    _secrets_path_2 = os.path.join(os.path.dirname(__file__), ".streamlit", "secrets.toml")
    _has_secrets_file = os.path.exists(_secrets_path_1) or os.path.exists(_secrets_path_2)

    if _has_secrets_file:
        gemini_key = st.secrets.get("GEMINI_API_KEY", "")
    else:
        gemini_key = ""

    gemini_key = st.text_input(
        "Gemini API Key",
        value=gemini_key,
        type="password",
        placeholder="Paste your Gemini API key here"
    )

    st.markdown("---")
    st.markdown(
        f'<p class="sidebar-section">{icon("envelope-fill","0.95rem","#0288d1")} Email Credentials</p>',
        unsafe_allow_html=True
    )
    sender_email = st.text_input(
        "Sender Gmail",
        value="viveksherathiya12@gmail.com",
        placeholder="yourname@gmail.com"
    )
    sender_pass = st.text_input(
        "App Password",
        value="zbzm npph rego ilji",
        type="password",
        placeholder="16-char Google App Password"
    )

    st.markdown("---")
    st.markdown(
        f'<p class="sidebar-section">{icon("sliders","0.95rem","#0288d1")} Overrides (Optional)</p>',
        unsafe_allow_html=True
    )
    manual_role = st.text_input("Role Override", placeholder="e.g. Data Scientist")
    location    = st.text_input("Preferred Location", placeholder="e.g. Remote, Mumbai")

    st.markdown("---")
    st.caption("TOPS Technologies  •  AI-Powered Placement  •  2024")

# ─────────── MAIN CONTENT ───────────
st.markdown(
    f'<p class="section-label">{icon("file-earmark-person","1rem","#0288d1")} Upload Resume</p>',
    unsafe_allow_html=True
)
uploaded_file = st.file_uploader("Upload PDF Resume", type=["pdf"], label_visibility="collapsed")

st.markdown(
    f'<p class="section-label">{icon("terminal","1rem","#0288d1")} Live Execution Terminal</p>',
    unsafe_allow_html=True
)
terminal_placeholder = st.empty()
render_terminal(terminal_placeholder)

run_btn = st.button("  Run Agent Workflow", use_container_width=True, type="primary")

if run_btn:
    errors = []
    if not gemini_key:
        errors.append("Gemini API Key is required.")
    if not sender_email:
        errors.append("Sender email is required.")
    if not sender_pass:
        errors.append("App Password is required.")
    if not uploaded_file:
        errors.append("Please upload a PDF resume.")

    if errors:
        for e in errors:
            st.error(e)
        st.stop()

    # Reset state
    st.session_state.logs              = []
    st.session_state.jobs_identified   = 0
    st.session_state.successful_dispatches = 0
    st.session_state.api_fallbacks     = 0
    st.session_state.interview_prep    = None

    # ── STEP 1: Parse Resume ──
    log("[INIT]   Agent workflow started.", "info")
    render_terminal(terminal_placeholder)

    log("[PARSE]  Extracting text from PDF resume...", "info")
    render_terminal(terminal_placeholder)
    resume_text = extract_text_from_pdf(uploaded_file)

    if not resume_text:
        log("[WARN]   Could not extract text from PDF. Using defaults.", "warning")
    else:
        log(f"[OK]     Extracted {len(resume_text)} characters from resume.", "success")
    render_terminal(terminal_placeholder)

    log("[LLM]    Running Resume Parser via Gemini...", "info")
    render_terminal(terminal_placeholder)
    parsed = parse_resume_to_json(resume_text, gemini_key)

    if "error" in parsed:
        st.session_state.api_fallbacks += 1
        log(f"[WARN]   Fallback triggered: {parsed.get('error','')}", "warning")
    else:
        log("[OK]     Resume parsed successfully.", "success")
    render_terminal(terminal_placeholder)

    target_role = manual_role.strip() if manual_role.strip() else parsed.get("role", "Software Engineer")
    skills      = parsed.get("skills", ["Python", "Communication", "Problem Solving"])
    exp_level   = parsed.get("experience_level", "Mid-Level")

    log(f"[INFO]   Role: {target_role}  |  Level: {exp_level}  |  Skills: {len(skills)} extracted", "success")
    render_terminal(terminal_placeholder)

    # ── STEP 2: Discover Opportunities ──
    loc = location.strip() if location.strip() else "Remote"
    log(f"[SEARCH] Discovering opportunities for '{target_role}' in '{loc}'...", "info")
    render_terminal(terminal_placeholder)

    jobs = discover_opportunities(target_role, loc, gemini_key)
    st.session_state.jobs_identified = len(jobs)
    log(f"[OK]     {len(jobs)} opportunities identified.", "success")
    render_terminal(terminal_placeholder)

    # ── STEP 3: Dispatch Loop ──
    for i, job in enumerate(jobs, 1):
        company = job.get("company_name", f"Company {i}")
        title   = job.get("job_title", target_role)

        log(f"[WRITE]  [{i}/{len(jobs)}] Drafting cover letter for {company}...", "info")
        render_terminal(terminal_placeholder)

        try:
            letter = generate_cover_letter(title, company, skills, gemini_key)
            log(f"[OK]     Cover letter ready for {company}.", "success")
        except Exception as ex:
            st.session_state.api_fallbacks += 1
            log(f"[ERROR]  Cover letter generation failed for {company}: {ex}", "error")
            render_terminal(terminal_placeholder)
            continue

        render_terminal(terminal_placeholder)

        log(f"[SEND]   Dispatching application to {sender_email} (sim: {company})...", "info")
        render_terminal(terminal_placeholder)

        ok, msg = send_email(
            sender_email=sender_email,
            sender_password=sender_pass,
            recipient_email=sender_email,
            subject=f"Application for {title} at {company}",
            body=letter,
            attachment_file=uploaded_file,
            attachment_name="resume.pdf"
        )

        if ok:
            st.session_state.successful_dispatches += 1
            log(f"[OK]     Dispatch success -> {company}", "success")
        else:
            log(f"[ERROR]  Dispatch failed  -> {msg}", "error")
        render_terminal(terminal_placeholder)

    # ── STEP 4: Interview Prep ──
    log("[GEN]    Generating 10 tailored interview prep questions...", "info")
    render_terminal(terminal_placeholder)

    try:
        iq = generate_interview_questions(target_role, skills, gemini_key)
        st.session_state.interview_prep = iq
        log("[OK]     Interview prep questions ready.", "success")
    except Exception as ex:
        st.session_state.api_fallbacks += 1
        log(f"[ERROR]  Interview prep generation failed: {ex}", "error")

    render_terminal(terminal_placeholder)
    log("[DONE]   Workflow completed successfully.", "success")
    render_terminal(terminal_placeholder)

    st.rerun()

# ─────────── INTERVIEW PREP SECTION ───────────
if st.session_state.interview_prep:
    st.divider()
    st.markdown(
        f'<p class="section-label">{icon("patch-question-fill","1rem","#1a237e")} Tailored Interview Preparation</p>',
        unsafe_allow_html=True
    )
    st.markdown(st.session_state.interview_prep)

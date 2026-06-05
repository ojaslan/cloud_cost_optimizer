import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
 
import streamlit as st
from dotenv import load_dotenv
 
from agents.cost_agent import build_agent, run_agent
from guardrails.guardrails import InputGuardrail, OutputGuardrail
from utils.helpers import (
    get_cost_breakdown_chart,
    get_savings_opportunity_chart,
    get_ec2_cpu_chart,
    get_s3_access_chart,
    format_currency,
    parse_agent_steps,
)
from config.settings import MOCK_AWS_RESOURCES
 
load_dotenv()
 
# ────────────────────────────────────────────
# Page Config
# ────────────────────────────────────────────
st.set_page_config(
    page_title="CloudOptAI – Cost Optimization Agent",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded",
)
 
# ────────────────────────────────────────────
# Custom CSS
# ────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Inter:wght@300;400;500;600;700&display=swap');
 
:root {
  --bg-dark:     #0d0d1a;
  --bg-card:     #141428;
  --bg-sidebar:  #0a0a16;
  --accent:      #00e5ff;
  --accent2:     #ff6b35;
  --accent3:     #7c3aed;
  --text-main:   #e8e8f0;
  --text-muted:  #8888aa;
  --success:     #4ade80;
  --warning:     #fbbf24;
  --danger:      #f87171;
  --border:      #1e1e3a;
}
 
html, body, .stApp { background-color: var(--bg-dark) !important; color: var(--text-main) !important; }
 
/* Sidebar */
[data-testid="stSidebar"] { background: var(--bg-sidebar) !important; border-right: 1px solid var(--border); }
[data-testid="stSidebar"] * { color: var(--text-main) !important; }
 
/* Main header */
.hero-header {
    background: linear-gradient(135deg, #0d0d1a 0%, #141430 50%, #1a0d2e 100%);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero-header::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 3px;
    background: linear-gradient(90deg, var(--accent), var(--accent3), var(--accent2));
}
.hero-title {
    font-family: 'Space Mono', monospace;
    font-size: 2.2rem;
    font-weight: 700;
    background: linear-gradient(90deg, var(--accent), #7c3aed);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0; padding: 0;
}
.hero-subtitle { color: var(--text-muted); font-size: 1rem; margin-top: 0.4rem; font-family: 'Inter', sans-serif; }
 
/* Metric cards */
.metric-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    text-align: center;
    position: relative;
    overflow: hidden;
    transition: transform 0.2s;
}
.metric-card:hover { transform: translateY(-2px); }
.metric-card::after {
    content: '';
    position: absolute; bottom: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, var(--accent), var(--accent3));
}
.metric-value { font-family: 'Space Mono', monospace; font-size: 1.8rem; font-weight: 700; color: var(--accent); }
.metric-label { color: var(--text-muted); font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.08em; margin-top: 0.3rem; }
.metric-savings { color: var(--success) !important; }
.metric-warning { color: var(--warning) !important; }
 
/* Chat messages */
.chat-container { display: flex; flex-direction: column; gap: 1rem; }
.chat-user {
    background: linear-gradient(135deg, #1a1a40, #1e1e4a);
    border: 1px solid #2a2a5a;
    border-radius: 12px 12px 4px 12px;
    padding: 1rem 1.25rem;
    align-self: flex-end;
    max-width: 85%;
    color: var(--text-main);
    font-family: 'Inter', sans-serif;
}
.chat-bot {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px 12px 12px 4px;
    padding: 1rem 1.25rem;
    max-width: 92%;
    color: var(--text-main);
    font-family: 'Inter', sans-serif;
    line-height: 1.7;
}
.chat-bot-label {
    font-size: 0.72rem;
    color: var(--accent);
    font-family: 'Space Mono', monospace;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 0.4rem;
}
.chat-error {
    background: #1a0808;
    border: 1px solid #5a1a1a;
    border-radius: 8px;
    padding: 0.75rem 1rem;
    color: var(--danger);
}
.chat-warning {
    background: #1a1400;
    border: 1px solid #5a4a00;
    border-radius: 8px;
    padding: 0.75rem 1rem;
    color: var(--warning);
}
 
/* Steps expander */
.step-item {
    background: #0f0f22;
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent3);
    border-radius: 6px;
    padding: 0.75rem 1rem;
    margin-bottom: 0.5rem;
    font-size: 0.85rem;
}
.step-tool { color: var(--accent); font-family: 'Space Mono', monospace; font-weight: 700; }
 
/* Guardrail badge */
.badge-pass { background:#0a2a1a; border:1px solid #1a5a3a; color:var(--success); border-radius:20px; padding:2px 10px; font-size:0.75rem; font-family:'Space Mono',monospace; }
.badge-fail { background:#2a0a0a; border:1px solid #5a1a1a; color:var(--danger);  border-radius:20px; padding:2px 10px; font-size:0.75rem; font-family:'Space Mono',monospace; }
 
/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, var(--accent3), #5b21b6) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.5rem !important;
    transition: opacity 0.2s !important;
}
.stButton > button:hover { opacity: 0.85 !important; }
 
/* Input */
.stTextInput > div > div > input, .stTextArea textarea {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    color: var(--text-main) !important;
    border-radius: 8px !important;
    font-family: 'Inter', sans-serif !important;
}
.stTextInput > div > div > input:focus, .stTextArea textarea:focus {
    border-color: var(--accent3) !important;
    box-shadow: 0 0 0 2px rgba(124,58,237,0.25) !important;
}
 
/* Section titles */
.section-title {
    font-family: 'Space Mono', monospace;
    font-size: 1rem;
    color: var(--accent);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    border-bottom: 1px solid var(--border);
    padding-bottom: 0.5rem;
    margin-bottom: 1rem;
}
 
/* Tabs */
button[data-baseweb="tab"] { color: var(--text-muted) !important; font-family: 'Inter', sans-serif !important; }
button[data-baseweb="tab"][aria-selected="true"] { color: var(--accent) !important; }
 
div[data-testid="stMarkdownContainer"] p { color: var(--text-main); }
</style>
""", unsafe_allow_html=True)
 
 
# ────────────────────────────────────────────
# Session State
# ────────────────────────────────────────────
if "chat_history"    not in st.session_state: st.session_state.chat_history    = []
if "agent_executor"  not in st.session_state: st.session_state.agent_executor  = None
if "agent_ready"     not in st.session_state: st.session_state.agent_ready     = False
if "guardrail_log"   not in st.session_state: st.session_state.guardrail_log   = []
 
input_guard  = InputGuardrail()
output_guard = OutputGuardrail()
 
 
# ────────────────────────────────────────────
# Sidebar
# ────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ☁️ CloudOptAI")
    st.markdown("<p style='color:#8888aa;font-size:0.8rem'>Cloud Cost Optimization Agent</p>", unsafe_allow_html=True)
    st.divider()
 
    st.markdown("### 🔑 Configuration")
    api_key = st.text_input("Groq API Key", type="password", placeholder="gsk_...", help="Get your free key at console.groq.com")
 
    if st.button("🚀 Initialize Agent", use_container_width=True):
        if not api_key.strip():
            st.error("Please enter a valid Groq API key.")
        else:
            with st.spinner("Connecting to Groq & loading tools…"):
                try:
                    st.session_state.agent_executor = build_agent(api_key.strip())
                    st.session_state.agent_ready    = True
                    st.success("✅ Agent ready!")
                except Exception as e:
                    st.error(f"Failed to initialise agent: {e}")
 
    st.divider()
    st.markdown("### 🛡️ Guardrail Status")
    guard_col1, guard_col2 = st.columns(2)
    with guard_col1:
        st.markdown("**Input**")
        st.markdown('<span class="badge-pass">ACTIVE</span>', unsafe_allow_html=True)
    with guard_col2:
        st.markdown("**Output**")
        st.markdown('<span class="badge-pass">ACTIVE</span>', unsafe_allow_html=True)
 
    st.divider()
    st.markdown("### 🤖 Suggested Queries")
    suggestions = [
        "Run a full cost report",
        "Analyse my EC2 instances",
        "Optimise S3 storage costs",
        "Review RDS databases",
        "Recommend Reserved Instances",
        "Where can I save the most?",
    ]
    for sug in suggestions:
        if st.button(f"💬 {sug}", use_container_width=True, key=f"sug_{sug}"):
            st.session_state["pending_query"] = sug
 
    st.divider()
    st.markdown("### ⚙️ Model Info")
    st.code("llama3-70b-8192\nProvider: Groq\nFramework: LangChain", language="text")
 
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history  = []
        st.session_state.guardrail_log = []
        st.rerun()
 
 
# ────────────────────────────────────────────
# Main Layout
# ────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
  <div class="hero-title">☁️ CloudOptAI</div>
  <div class="hero-subtitle">Agentic AI for Cloud Cost Optimization · Powered by Groq + LangChain · Protected by Guardrails</div>
</div>
""", unsafe_allow_html=True)
 
# Top KPI metrics
ec2_cost  = sum(i["monthly_cost"] for i in MOCK_AWS_RESOURCES["ec2_instances"])
s3_cost   = sum(b["monthly_cost"] for b in MOCK_AWS_RESOURCES["s3_buckets"])
rds_cost  = sum(d["monthly_cost"] for d in MOCK_AWS_RESOURCES["rds_instances"])
total     = MOCK_AWS_RESOURCES["total_monthly_bill"]
potential = round(total * 0.38, 2)
 
m1, m2, m3, m4, m5 = st.columns(5)
 
def metric_html(value, label, cls=""):
    return f"""<div class="metric-card">
        <div class="metric-value {cls}">{value}</div>
        <div class="metric-label">{label}</div>
    </div>"""
 
with m1: st.markdown(metric_html(format_currency(total), "Total Monthly Bill"), unsafe_allow_html=True)
with m2: st.markdown(metric_html(format_currency(ec2_cost), "EC2 Spend"), unsafe_allow_html=True)
with m3: st.markdown(metric_html(format_currency(s3_cost), "S3 Spend"), unsafe_allow_html=True)
with m4: st.markdown(metric_html(format_currency(rds_cost), "RDS Spend"), unsafe_allow_html=True)
with m5: st.markdown(metric_html(format_currency(potential), "Savings Potential", "metric-savings"), unsafe_allow_html=True)
 
st.markdown("<br>", unsafe_allow_html=True)
 
# Tabs
tab_chat, tab_dashboard, tab_guardrails = st.tabs(["💬 Agent Chat", "📊 Dashboard", "🛡️ Guardrail Log"])
 
 
# ──────────────────────────────────────────
# TAB 1 – Agent Chat
# ──────────────────────────────────────────
with tab_chat:
    if not st.session_state.agent_ready:
        st.info("👈 Enter your **Groq API Key** in the sidebar and click **Initialize Agent** to begin.")
 
    # Render chat history
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-user">👤 {msg["content"]}</div>', unsafe_allow_html=True)
        elif msg["role"] == "assistant":
            st.markdown(f'<div class="chat-bot"><div class="chat-bot-label">🤖 CloudOptAI</div>{msg["content"]}</div>', unsafe_allow_html=True)
            if msg.get("steps"):
                with st.expander(f"🔍 Agent Reasoning ({len(msg['steps'])} steps)"):
                    for i, step in enumerate(msg["steps"], 1):
                        st.markdown(f"""<div class="step-item">
                            <span class="step-tool">Step {i} → {step['tool']}</span><br>
                            <b>Input:</b> {step['input']}<br>
                            <details><summary>Output</summary><pre style="font-size:0.78rem;color:#aaa;white-space:pre-wrap">{step['output']}</pre></details>
                        </div>""", unsafe_allow_html=True)
        elif msg["role"] == "error":
            st.markdown(f'<div class="chat-error">⚠️ {msg["content"]}</div>', unsafe_allow_html=True)
        elif msg["role"] == "guardrail":
            st.markdown(f'<div class="chat-warning">🛡️ {msg["content"]}</div>', unsafe_allow_html=True)
 
    # Input area
    st.markdown("<br>", unsafe_allow_html=True)
    pending = st.session_state.pop("pending_query", "")
 
    with st.form(key="chat_form", clear_on_submit=True):
        cols = st.columns([5, 1])
        with cols[0]:
            user_input = st.text_input(
                "Ask about your cloud costs…",
                value=pending,
                placeholder="e.g. Run a full cost report, or Which EC2 instances should I downsize?",
                label_visibility="collapsed",
            )
        with cols[1]:
            submitted = st.form_submit_button("Send ➤", use_container_width=True)
 
    if submitted and user_input:
        # ── INPUT GUARDRAIL ──────────────────────
        is_valid, guard_msg = input_guard.validate(user_input)
        sanitized = input_guard.sanitize(user_input)
 
        log_entry = {
            "direction": "INPUT",
            "query":     sanitized[:120],
            "passed":    is_valid,
            "reason":    guard_msg,
        }
        st.session_state.guardrail_log.append(log_entry)
 
        if not is_valid:
            st.session_state.chat_history.append({"role": "user",      "content": sanitized})
            st.session_state.chat_history.append({"role": "guardrail", "content": guard_msg})
            st.rerun()
 
        if not st.session_state.agent_ready:
            st.session_state.chat_history.append({"role": "user",  "content": sanitized})
            st.session_state.chat_history.append({"role": "error", "content": "Agent not initialised. Please add your Groq API key in the sidebar."})
            st.rerun()
 
        st.session_state.chat_history.append({"role": "user", "content": sanitized})
 
        with st.spinner("🤔 Agent is thinking…"):
            result = run_agent(st.session_state.agent_executor, sanitized)
 
        if result["success"]:
            raw_output = result["output"]
 
            # ── OUTPUT GUARDRAIL ─────────────────
            out_valid, out_msg = output_guard.validate(raw_output)
            out_log = {
                "direction": "OUTPUT",
                "query":     sanitized[:120],
                "passed":    out_valid,
                "reason":    out_msg,
            }
            st.session_state.guardrail_log.append(out_log)
 
            if not out_valid:
                st.session_state.chat_history.append({"role": "guardrail", "content": out_msg})
            else:
                clean_output = output_guard.format_response(raw_output)
                steps        = parse_agent_steps(result["intermediate_steps"])
                st.session_state.chat_history.append({
                    "role":    "assistant",
                    "content": clean_output,
                    "steps":   steps,
                })
        else:
            st.session_state.chat_history.append({"role": "error", "content": result["output"]})
 
        st.rerun()
 
 
# ──────────────────────────────────────────
# TAB 2 – Dashboard
# ──────────────────────────────────────────
with tab_dashboard:
    st.markdown('<div class="section-title">☁️ AWS Cost Intelligence Dashboard</div>', unsafe_allow_html=True)
 
    col_l, col_r = st.columns(2)
    with col_l:
        st.plotly_chart(get_cost_breakdown_chart(), use_container_width=True, key="cost_pie")
    with col_r:
        st.plotly_chart(get_savings_opportunity_chart(), use_container_width=True, key="savings_bar")
 
    col_l2, col_r2 = st.columns(2)
    with col_l2:
        st.plotly_chart(get_ec2_cpu_chart(), use_container_width=True, key="ec2_cpu")
    with col_r2:
        st.plotly_chart(get_s3_access_chart(), use_container_width=True, key="s3_scatter")
 
    # Resource tables
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">🖥️ EC2 Instance Inventory</div>', unsafe_allow_html=True)
 
    import pandas as pd
    ec2_df = pd.DataFrame(MOCK_AWS_RESOURCES["ec2_instances"])
    ec2_df.columns = ["Instance ID", "Type", "State", "Avg CPU %", "Monthly Cost ($)", "Region"]
    st.dataframe(ec2_df, use_container_width=True, hide_index=True)
 
    st.markdown('<div class="section-title">🗄️ S3 Bucket Inventory</div>', unsafe_allow_html=True)
    s3_df = pd.DataFrame(MOCK_AWS_RESOURCES["s3_buckets"])
    s3_df.columns = ["Bucket Name", "Size (GB)", "Monthly Cost ($)", "Last Accessed (days ago)"]
    st.dataframe(s3_df, use_container_width=True, hide_index=True)
 
    st.markdown('<div class="section-title">🗃️ RDS Database Inventory</div>', unsafe_allow_html=True)
    rds_df = pd.DataFrame(MOCK_AWS_RESOURCES["rds_instances"])
    rds_df.columns = ["DB ID", "Instance Type", "Avg CPU %", "Storage (GB)", "Monthly Cost ($)", "Multi-AZ"]
    st.dataframe(rds_df, use_container_width=True, hide_index=True)
 
 
# ──────────────────────────────────────────
# TAB 3 – Guardrail Log
# ──────────────────────────────────────────
with tab_guardrails:
    st.markdown('<div class="section-title">🛡️ Real-time Guardrail Audit Log</div>', unsafe_allow_html=True)
 
    st.markdown("""
    **What guardrails are active?**
    - 🔵 **Input Guardrails:** Empty input check · Max length (2 000 chars) · Prompt injection / jailbreak detection · Topic relevance filter
    - 🟢 **Output Guardrails:** AWS credential leak detection · Sensitive pattern scanner · Response formatter
    """)
 
    if not st.session_state.guardrail_log:
        st.info("No guardrail events yet. Start chatting to see the log.")
    else:
        total_checks = len(st.session_state.guardrail_log)
        passed       = sum(1 for e in st.session_state.guardrail_log if e["passed"])
        blocked      = total_checks - passed
 
        gc1, gc2, gc3 = st.columns(3)
        with gc1: st.metric("Total Checks", total_checks)
        with gc2: st.metric("✅ Passed",     passed)
        with gc3: st.metric("🚫 Blocked",    blocked)
 
        st.markdown("<br>", unsafe_allow_html=True)
        for i, entry in enumerate(reversed(st.session_state.guardrail_log), 1):
            icon   = "✅" if entry["passed"] else "🚫"
            badge  = '<span class="badge-pass">PASSED</span>' if entry["passed"] else '<span class="badge-fail">BLOCKED</span>'
            dir_color = "#00e5ff" if entry["direction"] == "INPUT" else "#ff6b35"
            st.markdown(f"""<div class="step-item">
                {icon} {badge}&nbsp;&nbsp;
                <span style="color:{dir_color};font-family:'Space Mono',monospace;font-size:0.8rem">[{entry['direction']}]</span>&nbsp;
                <b>Query:</b> {entry['query']}&nbsp;&nbsp;
                <span style="color:#8888aa;font-size:0.8rem">→ {entry['reason']}</span>
            </div>""", unsafe_allow_html=True)
 
# Footer
st.markdown("""
<div style="text-align:center;color:#444466;font-size:0.75rem;margin-top:3rem;padding:1rem;border-top:1px solid #1e1e3a;">
    CloudOptAI · Built with Streamlit · LangChain · Groq (LLaMA 3 70B) · Guardrails
</div>
""", unsafe_allow_html=True)
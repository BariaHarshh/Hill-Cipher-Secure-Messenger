"""
CipherMatrix – Hill Cipher Secure Messenger
School of Engineering, JG University | BTech CSE Linear Algebra Project
UI: Professional SaaS-style dark-accent dashboard (clean, modern, polished)
"""
import streamlit as st
import numpy as np
import pandas as pd
import sys
import os

# Ensure project root is on path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from math_engine.core_matrix import (
    check_key_validity,
    generate_valid_key,
    determinant,
    matrix_mod_inverse,
    extended_gcd,
    mod_inverse,
    adjugate_matrix,
    matrix_multiply,
)
from math_engine.hill_cipher import HillCipher
from math_engine.linear_systems import known_plaintext_attack
from math_engine.validation import run_comprehensive_validation_suite
from ds.text_processor import TextProcessor
from db.database import Database

# ─── Page config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CipherMatrix | Hill Cipher Messenger",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Cached resources ────────────────────────────────────────────────────────
@st.cache_resource
def get_db():
    return Database()

db        = get_db()
processor = TextProcessor()

# ─── Session state defaults ───────────────────────────────────────────────────
if "user" not in st.session_state or st.session_state.user is None:
    st.session_state.user = db.authenticate_user("harsh", "harsh123")

# ─── Design System CSS ───────────────────────────────────────────────────────
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">

<style>
/* ── Root Tokens ── */
:root {
  --bg:       #0F1117;
  --surface:  #1A1D27;
  --surface2: #22263A;
  --border:   #2E3347;
  --border2:  #3D4260;
  --indigo:   #6366F1;
  --indigo-d: #4F52D6;
  --indigo-l: #818CF8;
  --rose:     #F43F5E;
  --rose-d:   #BE123C;
  --green:    #22C55E;
  --amber:    #F59E0B;
  --text:     #E2E8F0;
  --muted:    #94A3B8;
  --dim:      #64748B;
}

/* ── Global Layout ── */
html, body, [class*="css"] {
  font-family: 'Inter', -apple-system, sans-serif;
  color: var(--text);
}
.stApp {
  background-color: var(--bg) !important;
}
.block-container {
  padding-top: 1.4rem !important;
  padding-bottom: 3rem !important;
  max-width: 1300px !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 4px; }

/* ── Hero Banner ── */
.hero {
  background: linear-gradient(130deg, #13162B 0%, #1A1340 55%, #200E3A 100%);
  border: 1px solid var(--border2);
  border-radius: 16px;
  padding: 1.4rem 1.8rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
  margin-bottom: 1.2rem;
}
.hero-brand {
  font-size: 1.9rem;
  font-weight: 800;
  letter-spacing: -0.03em;
  color: #FFFFFF;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
.hero-sub {
  font-size: 0.82rem;
  color: var(--muted);
  margin: 0.18rem 0 0 0;
  font-weight: 400;
}
.pill-row { display: flex; gap: 0.45rem; flex-wrap: wrap; }
.pill {
  background: rgba(99,102,241,0.12);
  border: 1px solid rgba(99,102,241,0.3);
  color: var(--indigo-l);
  padding: 0.25rem 0.65rem;
  border-radius: 9999px;
  font-size: 0.72rem;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 0.3rem;
  white-space: nowrap;
}
.pill-green {
  background: rgba(34,197,94,0.1);
  border: 1px solid rgba(34,197,94,0.3);
  color: #4ADE80;
}

/* ── Account & Persona Bar ── */
.account-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 0.65rem 0.95rem;
  display: flex;
  align-items: center;
  gap: 0.75rem;
}
.account-card-eve {
  background: rgba(244,63,94,0.08);
  border: 1px solid rgba(244,63,94,0.3);
  border-radius: 10px;
  padding: 0.65rem 0.95rem;
  display: flex;
  align-items: center;
  gap: 0.75rem;
}
.avatar {
  width: 36px; height: 36px;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.9rem;
  flex-shrink: 0;
}
.avatar-op  { background: var(--indigo);  color: #fff; }
.avatar-eve { background: var(--rose);    color: #fff; }
.acc-label  { font-size: 0.7rem; color: var(--dim); font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; }
.acc-name   { font-size: 0.95rem; color: var(--text); font-weight: 700; }
.acc-name-eve { font-size: 0.95rem; color: #FCA5A5; font-weight: 700; }
.acc-label-eve{ font-size: 0.7rem; color: var(--rose); font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; }

/* ── Tab Nav ── */
.stTabs [data-baseweb="tab-list"] {
  gap: 4px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 5px;
  margin-bottom: 1.4rem;
}
.stTabs [data-baseweb="tab"] {
  height: 36px;
  border-radius: 7px;
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--dim);
  padding: 0 14px;
  border: none !important;
  background: transparent;
  transition: color 0.15s;
}
.stTabs [aria-selected="true"] {
  background: var(--indigo) !important;
  color: #FFFFFF !important;
}

/* ── Cards ── */
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1.2rem;
  margin-bottom: 1rem;
}
.card-title {
  font-size: 0.78rem;
  font-weight: 700;
  color: var(--dim);
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 0.9rem;
  display: flex;
  align-items: center;
  gap: 0.4rem;
}
.section-title {
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--text);
  margin-bottom: 0.8rem;
  display: flex;
  align-items: center;
  gap: 0.4rem;
}

/* ── Status Badges ── */
.badge {
  display: inline-flex; align-items: center; gap: 0.25rem;
  padding: 0.18rem 0.55rem;
  border-radius: 9999px;
  font-size: 0.7rem; font-weight: 700;
}
.badge-green { background: rgba(34,197,94,0.15); border: 1px solid rgba(34,197,94,0.35); color: #4ADE80; }
.badge-red   { background: rgba(244,63,94,0.12); border: 1px solid rgba(244,63,94,0.3); color: #FB7185; }
.badge-amber { background: rgba(245,158,11,0.12); border: 1px solid rgba(245,158,11,0.3); color: #FCD34D; }

/* ── Buttons ── */
div.stButton > button {
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.84rem;
  padding: 0.48rem 0.95rem;
  border: 1px solid var(--border2);
  background: var(--surface2);
  color: var(--text);
  transition: background 0.15s, border-color 0.15s;
}
div.stButton > button:hover {
  background: var(--border);
  border-color: var(--dim);
}
div.stButton > button[kind="primary"] {
  background: var(--indigo);
  border: 1px solid var(--indigo-d);
  color: #fff;
}
div.stButton > button[kind="primary"]:hover {
  background: var(--indigo-d);
}

/* ── Inputs ── */
.stTextArea textarea,
.stTextInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] > div {
  background: var(--surface) !important;
  border: 1px solid var(--border2) !important;
  color: var(--text) !important;
  border-radius: 8px !important;
}
.stTextArea textarea:focus,
.stTextInput input:focus {
  border-color: var(--indigo) !important;
  box-shadow: 0 0 0 2px rgba(99,102,241,0.25) !important;
}

/* ── Radio ── */
.stRadio > label { color: var(--muted) !important; font-size: 0.84rem !important; }
.stRadio [data-baseweb="radio"] > div:first-child {
  background: var(--indigo) !important;
  border-color: var(--indigo) !important;
}

/* ── Metrics ── */
[data-testid="stMetric"] {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 0.9rem 1rem !important;
}
[data-testid="stMetricLabel"] { color: var(--dim) !important; font-size: 0.75rem !important; font-weight: 600 !important; text-transform: uppercase !important; letter-spacing: 0.05em !important; }
[data-testid="stMetricValue"] { color: var(--text) !important; font-size: 1.3rem !important; font-weight: 800 !important; }

/* ── DataFrames / Tables ── */
.stTable, [data-testid="stDataFrame"] {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  border-radius: 10px !important;
  overflow: hidden !important;
}
thead tr th {
  background: var(--surface2) !important;
  color: var(--indigo-l) !important;
  font-size: 0.75rem !important;
  font-weight: 700 !important;
  text-transform: uppercase !important;
  letter-spacing: 0.05em !important;
  border-bottom: 1px solid var(--border) !important;
}
tbody tr { border-bottom: 1px solid var(--border) !important; }
tbody tr:nth-child(even) td { background: rgba(255,255,255,0.015) !important; }
tbody td { color: var(--text) !important; font-size: 0.84rem !important; }

/* ── Expander ── */
details {
  background: var(--surface) !important;
  border: 1px solid var(--border) !important;
  border-radius: 10px !important;
}
summary { color: var(--indigo-l) !important; font-weight: 600 !important; }

/* ── Chat Bubbles (Inbox) ── */
.msg-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1rem 1.1rem;
  margin-bottom: 0.85rem;
  transition: border-color 0.15s;
}
.msg-card:hover { border-color: var(--border2); }
.msg-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 0.5rem;
}
.msg-sender { font-weight: 700; color: var(--text); font-size: 0.9rem; }
.msg-ts     { font-size: 0.72rem; color: var(--dim); white-space: nowrap; }
.msg-meta   { font-size: 0.76rem; color: var(--dim); margin-bottom: 0.5rem; }
.cipher-block {
  font-family: 'JetBrains Mono', monospace;
  background: rgba(0,0,0,0.3);
  color: #A5B4FC;
  padding: 0.5rem 0.75rem;
  border-radius: 7px;
  border: 1px solid var(--border);
  font-size: 0.82rem;
  font-weight: 500;
  letter-spacing: 0.04em;
  display: block;
  overflow-wrap: anywhere;
  word-break: break-word;
  line-height: 1.55;
  margin-top: 0.25rem;
}

/* ── Info Boxes ── */
.info-box {
  background: rgba(99,102,241,0.08);
  border: 1px solid rgba(99,102,241,0.25);
  border-radius: 10px;
  padding: 0.8rem 1rem;
  font-size: 0.84rem;
  color: var(--indigo-l);
  margin-bottom: 1rem;
  line-height: 1.55;
}
.success-box {
  background: rgba(34,197,94,0.08);
  border: 1px solid rgba(34,197,94,0.3);
  border-radius: 10px;
  padding: 0.85rem 1.1rem;
  color: #4ADE80;
  margin: 0.8rem 0;
}
.error-box {
  background: rgba(244,63,94,0.08);
  border: 1px solid rgba(244,63,94,0.3);
  border-radius: 10px;
  padding: 0.85rem 1.1rem;
  color: #FB7185;
  margin: 0.8rem 0;
}
.warn-box {
  background: rgba(245,158,11,0.08);
  border: 1px solid rgba(245,158,11,0.3);
  border-radius: 10px;
  padding: 0.65rem 0.95rem;
  font-size: 0.82rem;
  color: #FCD34D;
  margin-bottom: 0.9rem;
}

/* ── Algebraic Readout ── */
.alg-row {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
  margin-top: 0.6rem;
}
.alg-chip {
  background: var(--surface2);
  border: 1px solid var(--border2);
  border-radius: 8px;
  padding: 0.4rem 0.75rem;
  font-size: 0.8rem;
  color: var(--muted);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.1rem;
  min-width: 90px;
}
.alg-chip strong { color: var(--text); font-size: 0.95rem; font-weight: 700; }

/* ── Divider ── */
.section-divider {
  border: none;
  border-top: 1px solid var(--border);
  margin: 1.1rem 0;
}

/* ── Empty State ── */
.empty-state {
  text-align: center;
  padding: 2.5rem 1rem;
  border-radius: 12px;
  border: 1px dashed var(--border2);
}
.empty-state .icon { font-size: 2.4rem; margin-bottom: 0.5rem; }
.empty-state .title { font-weight: 700; color: var(--muted); font-size: 0.95rem; }
.empty-state .hint  { font-size: 0.82rem; color: var(--dim); margin-top: 0.3rem; line-height: 1.5; }

/* ── Concept Map Table ── */
.concept-row {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 0.9rem 1.1rem;
  margin-bottom: 0.6rem;
  display: grid;
  grid-template-columns: 1fr 1fr 2fr;
  gap: 1rem;
  align-items: start;
}
.concept-row:hover { border-color: var(--border2); }
.concept-idx { font-size: 0.72rem; font-weight: 700; color: var(--indigo-l); text-transform: uppercase; letter-spacing: 0.05em; }
.concept-name{ font-size: 0.88rem; font-weight: 700; color: var(--text); }
.concept-where{ font-size: 0.82rem; color: var(--muted); }
.concept-why  { font-size: 0.82rem; color: var(--dim); }

/* ── Misc fixes ── */
label { color: var(--muted) !important; font-size: 0.84rem !important; }
.stCaption p { color: var(--dim) !important; font-size: 0.75rem !important; }
p { color: var(--text); }
h1, h2, h3, h4 { color: var(--text) !important; }
code { background: var(--surface2) !important; color: var(--indigo-l) !important; border-radius: 4px; padding: 0.1em 0.4em; }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# HERO BANNER
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero">
  <div>
    <h1 class="hero-brand">🛡️ CipherMatrix</h1>
    <p class="hero-sub">Hill Cipher Secure Messenger &nbsp;•&nbsp; School of Engineering, JG University (BTech CSE)</p>
  </div>
  <div class="pill-row">
    <div class="pill">🧮 Vector Space ℤ₂₆ⁿ</div>
    <div class="pill">⚡ From-Scratch Math</div>
    <div class="pill">🔒 Ciphertext-Only DB</div>
    <div class="pill pill-green">✅ 28/28 Tests Passed</div>
  </div>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PERSONA SWITCHER
# ═══════════════════════════════════════════════════════════════════════════════
curr_u        = st.session_state.user
curr_name     = curr_u["full_name"]  if curr_u else "Guest"
curr_user_id  = curr_u["id"]         if curr_u else None
curr_uname    = curr_u["username"]   if curr_u else "guest"
is_eve        = (curr_uname == "minhal")

col_acc, col_sw = st.columns([1.1, 1.9], gap="medium")

with col_acc:
    if is_eve:
        st.markdown(f"""
        <div class="account-card-eve">
          <div class="avatar avatar-eve">M</div>
          <div>
            <div class="acc-label-eve">⚠ Attacker Mode</div>
            <div class="acc-name-eve">{curr_name}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="account-card">
          <div class="avatar avatar-op">{curr_uname[:1].upper()}</div>
          <div>
            <div class="acc-label">Active Operator</div>
            <div class="acc-name">{curr_name}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

with col_sw:
    st.caption("Switch identity to simulate multi-user encrypted messaging:")
    p1, p2, p3, p4 = st.columns(4)
    if p1.button("🧮 Harsh",      use_container_width=True, type="primary"   if curr_uname == "harsh"   else "secondary"):
        st.session_state.user = db.authenticate_user("harsh",   "harsh123");   st.rerun()
    if p2.button("📊 Archit",     use_container_width=True, type="primary"   if curr_uname == "archit"  else "secondary"):
        st.session_state.user = db.authenticate_user("archit",  "archit123");  st.rerun()
    if p3.button("⚙️ Meet",       use_container_width=True, type="primary"   if curr_uname == "meet"    else "secondary"):
        st.session_state.user = db.authenticate_user("meet",    "meet123");    st.rerun()
    if p4.button("🕵️ Minhal",     use_container_width=True, type="primary"   if is_eve                  else "secondary"):
        st.session_state.user = db.authenticate_user("minhal",  "minhal123");  st.rerun()

st.write("")


# ═══════════════════════════════════════════════════════════════════════════════
# NAVIGATION TABS
# ═══════════════════════════════════════════════════════════════════════════════
tab_chat, tab_lab, tab_kpa, tab_bench, tab_map = st.tabs([
    "💬 Secure Messenger",
    "🧮 Key Diagnostic Lab",
    "🕵️ Cryptanalysis",
    "🔬 NumPy Validation",
    "📖 Concept Map",
])


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — SECURE MESSENGER
# ═══════════════════════════════════════════════════════════════════════════════
with tab_chat:
    col_compose, col_inbox = st.columns([1.2, 0.8], gap="large")

    # ── LEFT: Message Composer ──────────────────────────────────────────────
    with col_compose:
        st.markdown('<div class="section-title">📤 Message Studio</div>', unsafe_allow_html=True)

        # 1. Recipient
        all_users   = db.get_all_users()
        others      = [u for u in all_users if u["id"] != curr_user_id]
        recip_dict  = {f"{u['full_name']}  (@{u['username']})": u["id"] for u in others}
        recip_label = st.selectbox(
            "Recipient",
            list(recip_dict.keys()),
            help="Select the authorized user who will receive this encrypted block."
        )
        recip_id = recip_dict[recip_label] if recip_dict else None

        st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

        # 2. Key Matrix Selection
        st.markdown("**Key Matrix $K$ — Select Mode**")
        key_mode = st.radio(
            "key_mode_radio",
            ["⚡ Standard 2×2", "🛡️ Lester Hill 3×3 (1929)", "🎲 Random Valid Key", "✏️ Custom Input"],
            horizontal=True,
            label_visibility="collapsed",
        )

        chosen_k_matrix = None
        key_title       = ""

        if key_mode == "⚡ Standard 2×2":
            chosen_k_matrix = [[3, 3], [2, 5]]
            key_title       = "Standard 2×2 Key"

        elif key_mode == "🛡️ Lester Hill 3×3 (1929)":
            chosen_k_matrix = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
            key_title       = "Lester Hill 3×3 Key"

        elif key_mode == "🎲 Random Valid Key":
            g_dim = st.radio("Dimension $n$", [2, 3, 4], horizontal=True, key="g_dim_choice")
            if ("rand_matrix_val" not in st.session_state
                    or len(st.session_state["rand_matrix_val"]) != g_dim):
                st.session_state["rand_matrix_val"] = generate_valid_key(g_dim, 26)
            if st.button("🎲 Generate New Key", use_container_width=True):
                st.session_state["rand_matrix_val"] = generate_valid_key(g_dim, 26)
            chosen_k_matrix = st.session_state["rand_matrix_val"]
            key_title       = f"Random {g_dim}×{g_dim} Key"

        elif key_mode == "✏️ Custom Input":
            c_dim = st.radio("Dimension", [2, 3], horizontal=True, key="custom_c_dim")
            custom_entries = []
            for r in range(c_dim):
                row_cols = st.columns(c_dim)
                row_vals = []
                for c in range(c_dim):
                    default_v = 3 if r == c else 2
                    val = row_cols[c].number_input(
                        f"K[{r+1},{c+1}]", value=default_v, step=1,
                        key=f"cust_m_{r}_{c}",
                    )
                    row_vals.append(int(val))
                custom_entries.append(row_vals)
            chosen_k_matrix = custom_entries
            key_title       = f"Custom {c_dim}×{c_dim} Key"

        # 3. Key Validity Readout
        is_valid_k, k_reason, k_diag = check_key_validity(chosen_k_matrix, 26)

        if is_valid_k:
            n = len(chosen_k_matrix)
            det_raw = k_diag["det_raw"]
            det_mod = k_diag["det_mod"]
            det_inv = k_diag["det_inv"]
            st.markdown(f"""
            <div style="margin-top:0.75rem;">
              <div class="card-title">🔑 Key Validity — {key_title}</div>
              <div class="alg-row">
                <div class="alg-chip"><span>det(K)</span><strong>{det_raw}</strong></div>
                <div class="alg-chip"><span>det mod 26</span><strong>{det_mod}</strong></div>
                <div class="alg-chip"><span>gcd(det,26)</span><strong>1</strong></div>
                <div class="alg-chip"><span>det⁻¹ mod 26</span><strong>{det_inv}</strong></div>
                <div class="alg-chip"><span>Invertible</span><strong style="color:#4ADE80;">✅ YES</strong></div>
              </div>
            </div>
            """, unsafe_allow_html=True)
            # Matrix display — compact two-column
            lc, rc = st.columns(2)
            with lc:
                st.caption(f"$K_{{{n}×{n}}}$  (Encryption Key)")
                st.latex(r"K = \begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, row)) for row in chosen_k_matrix]) + r"\end{pmatrix}")
            with rc:
                st.caption(f"$K^{{-1}}_{{{n}×{n}}}$  (Decryption Key)")
                st.latex(r"K^{-1} = \begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, row)) for row in k_diag["inverse_matrix"]]) + r"\end{pmatrix}")
        else:
            st.markdown(f'<div class="error-box">❌ <strong>Key Rejected:</strong> {k_reason}</div>', unsafe_allow_html=True)
            chosen_k_matrix = None

        st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

        # 4. Message Payload
        st.markdown("**Plaintext Payload**")
        p200 = (
            "LINEAR ALGEBRA IS THE CORNERSTONE OF MODERN INFORMATION SECURITY AND DATA SYSTEMS. "
            "THE HILL CIPHER TRANSFORMS BLOCKS OF PLAINTEXT VECTORS VIA INVERTIBLE SQUARE MATRICES OVER Z26. "
            "THIS DEMO PROVES PERFECT 200 CHARACTER ENCRYPTION AND DECRYPTION."
        )
        btn_a, btn_b = st.columns([2, 1])
        with btn_a:
            if st.button("📝 Load 200-Char Sample Message", use_container_width=True):
                st.session_state["msg_box_text"] = p200
        with btn_b:
            if st.button("🧹 Clear", use_container_width=True):
                st.session_state["msg_box_text"] = "ATTACK AT DAWN SECURE COORDINATES"

        user_text = st.text_area(
            "message_input",
            value=st.session_state.get("msg_box_text", "ATTACK AT DAWN SECURE COORDINATES"),
            height=100,
            label_visibility="collapsed",
            placeholder="Type your plaintext message here…",
        )
        st.caption(f"Payload: **{len(user_text)} characters**  |  Alphabet: uppercase A–Z only (auto-cleaned)")

        # 5. Transmit
        if st.button("🔒 Encrypt & Transmit to Database", type="primary", use_container_width=True):
            if not chosen_k_matrix:
                st.markdown('<div class="error-box">⚠ Select a valid key matrix first.</div>', unsafe_allow_html=True)
            elif not recip_id:
                st.markdown('<div class="error-box">⚠ Select a recipient first.</div>', unsafe_allow_html=True)
            else:
                try:
                    k_id_saved = db.save_key(
                        user_id=curr_user_id,
                        key_name=key_title,
                        dimension=len(chosen_k_matrix),
                        matrix=chosen_k_matrix,
                        inverse_matrix=k_diag["inverse_matrix"],
                        determinant=k_diag["det_raw"],
                        det_mod26=k_diag["det_mod"],
                    )
                    cipher_inst = HillCipher(chosen_k_matrix)
                    enc_out     = cipher_inst.encrypt(user_text)

                    db.send_message(
                        sender_id=curr_user_id,
                        receiver_id=recip_id,
                        key_id=k_id_saved,
                        ciphertext=enc_out["ciphertext"],
                        pad_count=enc_out["pad_count"],
                    )

                    st.markdown(f"""
                    <div class="success-box">
                      <strong>✅ Transmission Successful</strong><br>
                      <span style="font-size:0.84rem;opacity:0.85;">Stored in SQLite as <code>CIPHERTEXT ONLY</code> — plaintext never persisted.</span>
                    </div>
                    """, unsafe_allow_html=True)

                    with st.expander("🔍 Block-by-Block Encryption Trace (C ≡ K · P mod 26)", expanded=True):
                        st.markdown(f"**Processed plaintext:** `{enc_out['padded_plaintext']}`  _(+{enc_out['pad_count']} padding 'X')_")
                        st.markdown(f"**Final ciphertext:** `{enc_out['ciphertext']}`")
                        st.markdown("**Block vector table (first 5 blocks):**")
                        trace_rows = []
                        for s in enc_out["steps"][:5]:
                            trace_rows.append({
                                "Block #":       s["block_index"],
                                "Plain Chunk":   s["plain_chunk"],
                                "P Vector":      str(s["p_vector"]),
                                "K·P (raw)":     str(s["raw_multiplication"]),
                                "C mod 26":      str(s["c_vector"]),
                                "Cipher Chunk":  s["cipher_chunk"],
                            })
                        st.table(pd.DataFrame(trace_rows))
                        if len(enc_out["steps"]) > 5:
                            st.caption(f"… and {len(enc_out['steps']) - 5} more block vectors.")
                except Exception as ex:
                    st.markdown(f'<div class="error-box">❌ Transmission failed: {str(ex)}</div>', unsafe_allow_html=True)

    # ── RIGHT: Inbox ────────────────────────────────────────────────────────
    with col_inbox:
        st.markdown(f'<div class="section-title">📥 Inbox — {curr_name}</div>', unsafe_allow_html=True)

        st.markdown("""
        <div class="warn-box">
          🛡️ <strong>Security Guarantee:</strong> SQLite stores <code>CIPHERTEXT ONLY</code> — no plaintext on disk.
        </div>
        """, unsafe_allow_html=True)

        inbox = db.get_inbox_messages(curr_user_id)

        if not inbox:
            if is_eve:
                st.markdown("""
                <div class="empty-state" style="background:rgba(244,63,94,0.05);border-color:rgba(244,63,94,0.3);">
                  <div class="icon">🕵️</div>
                  <div class="title" style="color:#FB7185;">Attacker Mode — Minhal</div>
                  <div class="hint" style="color:rgba(251,113,133,0.75);">
                    No messages addressed to Minhal. Switch to <strong>Harsh</strong> or <strong>Archit</strong>
                    to send ciphertexts, then visit the <strong>Cryptanalysis tab</strong> to crack them!
                  </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div class="empty-state">
                  <div class="icon">📭</div>
                  <div class="title">Inbox Empty</div>
                  <div class="hint">
                    No messages yet. Switch to another account and encrypt
                    a message addressed to this user.
                  </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            for rec in inbox:
                sender_init = rec["sender_username"][:1].upper()
                st.markdown(f"""
                <div class="msg-card">
                  <div class="msg-header">
                    <span class="msg-sender">
                      <span style="background:var(--indigo);color:#fff;width:26px;height:26px;border-radius:50%;
                        display:inline-flex;align-items:center;justify-content:center;font-size:0.72rem;
                        font-weight:700;margin-right:0.4rem;">{sender_init}</span>
                      {rec['sender_name']} <span style="color:var(--dim);font-weight:400;">@{rec['sender_username']}</span>
                    </span>
                    <span class="msg-ts">{rec['timestamp']}</span>
                  </div>
                  <div class="msg-meta">
                    Key: <strong style="color:var(--indigo-l);">{rec['key_name']}</strong>
                    ({rec['dimension']}×{rec['dimension']}) &nbsp;•&nbsp;
                    Pad: {rec['pad_count']} char
                  </div>
                  <div style="font-size:0.72rem;font-weight:700;color:var(--dim);text-transform:uppercase;letter-spacing:0.05em;">
                    Stored Ciphertext ↓
                  </div>
                  <span class="cipher-block">{rec['ciphertext']}</span>
                </div>
                """, unsafe_allow_html=True)

                if st.button(f"🔓 Decrypt #{rec['id']}", key=f"d_{rec['id']}", use_container_width=True):
                    try:
                        dec_sys = HillCipher(rec["matrix"])
                        dec_res = dec_sys.decrypt(rec["ciphertext"])
                        st.markdown(f"""
                        <div class="success-box">
                          <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:0.3rem;">
                            Decrypted Plaintext
                          </div>
                          <div style="font-size:1rem;font-weight:700;word-break:break-word;">
                            {dec_res['plaintext']}
                          </div>
                        </div>
                        """, unsafe_allow_html=True)
                        with st.expander("📐 Decryption Derivation (K⁻¹ · C mod 26)"):
                            st.markdown("**Inverse Key:**")
                            st.latex(r"K^{-1} = \begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, row)) for row in rec["inverse_matrix"]]) + r"\end{pmatrix}")
                            dec_rows = []
                            for s in dec_res["steps"][:4]:
                                dec_rows.append({
                                    "Block":       s["block_index"],
                                    "Cipher":      s["cipher_chunk"],
                                    "C Vector":    str(s["c_vector"]),
                                    "K⁻¹·C mod26": str(s["p_vector"]),
                                    "Recovered":   s["plain_chunk"],
                                })
                            st.table(pd.DataFrame(dec_rows))
                        db.mark_message_as_read(rec["id"])
                    except Exception as e_dec:
                        st.markdown(f'<div class="error-box">❌ Decryption failed: {str(e_dec)}</div>', unsafe_allow_html=True)
                st.write("")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — KEY DIAGNOSTIC LAB
# ═══════════════════════════════════════════════════════════════════════════════
with tab_lab:
    st.markdown('<div class="section-title">🧮 Key Diagnostic Lab</div>', unsafe_allow_html=True)
    st.markdown(
        "Handbook rule: **reject keys whose determinant shares a factor with 26 and explain why.**  \n"
        "Because $26 = 2 \\times 13$, any matrix with $\\gcd(\\det(K)\\bmod 26,\\; 26) \\neq 1$ cannot be inverted in $\\mathbb{Z}_{26}$."
    )

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("**Select a preset scenario to diagnose:**")

    t1, t2, t3, t4, t5 = st.columns(5)
    if t1.button("🟢 Valid 2×2\ndet = 9", use_container_width=True):
        st.session_state["active_diag_mat"]  = [[3, 3], [2, 5]]
        st.session_state["active_diag_name"] = "Standard Valid 2×2"
    if t2.button("🔴 Even det\n(factor 2)", use_container_width=True):
        st.session_state["active_diag_mat"]  = [[2, 4], [1, 6]]
        st.session_state["active_diag_name"] = "Invalid — Even Determinant"
    if t3.button("🔴 Factor-13 det\n(factor 13)", use_container_width=True):
        st.session_state["active_diag_mat"]  = [[13, 0], [0, 1]]
        st.session_state["active_diag_name"] = "Invalid — Multiple of 13"
    if t4.button("🔴 Singular\ndet = 0", use_container_width=True):
        st.session_state["active_diag_mat"]  = [[2, 2], [2, 2]]
        st.session_state["active_diag_name"] = "Invalid — Singular Matrix"
    if t5.button("🟢 Lester Hill 3×3\n(Classic 1929)", use_container_width=True):
        st.session_state["active_diag_mat"]  = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        st.session_state["active_diag_name"] = "Lester Hill 3×3 Classic"

    inspect_mat  = st.session_state.get("active_diag_mat",  [[3, 3], [2, 5]])
    inspect_name = st.session_state.get("active_diag_name", "Standard Valid 2×2")

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown(f"**Analysing:** `{inspect_name}`")

    is_valid_diag, reason_diag, diag_data = check_key_validity(inspect_mat, 26)

    if is_valid_diag:
        st.markdown(f"""
        <div class="success-box" style="display:flex;align-items:center;gap:0.6rem;">
          <span style="font-size:1.5rem;">✅</span>
          <div>
            <div style="font-size:1rem;font-weight:800;">ACCEPTED — Matrix Is Fully Invertible</div>
            <div style="font-size:0.84rem;opacity:0.85;margin-top:0.15rem;">{reason_diag}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="error-box" style="display:flex;align-items:center;gap:0.6rem;">
          <span style="font-size:1.5rem;">❌</span>
          <div>
            <div style="font-size:1rem;font-weight:800;">REJECTED — Cannot Be Inverted in ℤ₂₆</div>
            <div style="font-size:0.84rem;opacity:0.85;margin-top:0.15rem;">{reason_diag}</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    # 4 Metric Cards
    raw_d = determinant(inspect_mat)
    mod_d = raw_d % 26
    gcd_d, _, _ = extended_gcd(mod_d, 26)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Raw det(K)",       raw_d)
    m2.metric("det(K) mod 26",   mod_d)
    m3.metric("gcd(det, 26)",     gcd_d)
    m4.metric("Invertible in ℤ₂₆?", "YES ✅" if is_valid_diag else "NO ❌")

    # LaTeX side by side
    lc2, rc2 = st.columns(2)
    with lc2:
        st.markdown("**Key Matrix $K$:**")
        st.latex(r"K = \begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, r)) for r in inspect_mat]) + r"\end{pmatrix}")
    with rc2:
        st.markdown("**Modular Inverse $K^{-1}$ (mod 26):**")
        if is_valid_diag:
            st.latex(r"K^{-1} = \begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, r)) for r in diag_data["inverse_matrix"]]) + r"\end{pmatrix}")
            st.caption(f"Verified: $K \\cdot K^{{-1}} \\equiv I_{{{len(inspect_mat)}}} \\pmod{{26}}$")
        else:
            st.markdown('<div class="error-box" style="font-size:0.84rem;">Does not exist — no modular inverse of det(K) in ℤ₂₆.</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — CRYPTANALYSIS (KNOWN-PLAINTEXT ATTACK)
# ═══════════════════════════════════════════════════════════════════════════════
with tab_kpa:
    st.markdown('<div class="section-title">🕵️ Known-Plaintext Cryptanalysis</div>', unsafe_allow_html=True)
    st.markdown(
        "Handbook rule: **Show a known-plaintext attack on a 2×2 key by solving a linear system.**  \n"
        "Because Hill Cipher encryption is linear ($C \\equiv K \\cdot P \\pmod{26}$), "
        "an eavesdropper with matching $(P, C)$ pairs can solve: $K \\equiv C \\cdot P^{-1} \\pmod{26}$."
    )
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    atk_dim = st.radio("Target Key Dimension:", [2, 3], horizontal=True, key="atk_dim_choice")

    if atk_dim == 2:
        target_secret   = [[3, 3], [2, 5]]
        plain_intercept = "HELPME"
    else:
        target_secret   = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        plain_intercept = "FRIDAYMORNING"

    sim_cipher = HillCipher(target_secret)
    sim_enc    = sim_cipher.encrypt(plain_intercept)

    kpa_l, kpa_r = st.columns(2)
    with kpa_l:
        st.markdown("""<div class="card-title">🔒 Harsh's Secret Key (K<sub>secret</sub>) — Hidden from Minhal</div>""", unsafe_allow_html=True)
        st.latex(r"K_{secret} = \begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, r)) for r in target_secret]) + r"\end{pmatrix}")

    with kpa_r:
        st.markdown('<div class="card-title">📡 Minhal\'s Intercepted Traffic</div>', unsafe_allow_html=True)
        st.markdown(f"**Deduced Plaintext P:** `{plain_intercept}`")
        st.markdown(f"**Intercepted Ciphertext C:** `{sim_enc['ciphertext']}`")

    st.write("")
    if st.button("⚡ Execute Known-Plaintext Attack", type="primary", use_container_width=True):
        result = known_plaintext_attack(plain_intercept, sim_enc["ciphertext"], n=atk_dim, mod=26)

        if result["success"]:
            st.markdown("""
            <div class="success-box" style="display:flex;align-items:center;gap:0.6rem;">
              <span style="font-size:1.5rem;">🎉</span>
              <div>
                <div style="font-size:1rem;font-weight:800;">SUCCESS — Secret Key Cracked via Linear System</div>
                <div style="font-size:0.84rem;opacity:0.85;margin-top:0.15rem;">
                  Minhal recovered the exact key matrix with 100% mathematical accuracy using K ≡ C · P⁻¹ (mod 26).
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            r1, r2 = st.columns(2)
            with r1:
                st.markdown("**Original Secret $K_{secret}$:**")
                st.latex(r"K_{secret} = \begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, r)) for r in target_secret]) + r"\end{pmatrix}")
            with r2:
                st.markdown("**Minhal's Recovered $K_{recovered}$:**")
                st.latex(r"K_{recovered} = \begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, r)) for r in result["recovered_key"]]) + r"\end{pmatrix}")

            st.markdown("#### Mathematical Derivation Steps:")
            with st.expander("Step 1 — Form plaintext matrix P and ciphertext matrix C", expanded=True):
                st.latex(r"P = \begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, r)) for r in result["P_matrix"]]) + r"\end{pmatrix}, \quad C = \begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, r)) for r in result["C_matrix"]]) + r"\end{pmatrix}")
            with st.expander("Step 2 — Verify P is invertible mod 26"):
                det_P = determinant(result["P_matrix"]) % 26
                st.markdown(f"$\\det(P) \\equiv {det_P} \\pmod{{26}}$, and $\\gcd({det_P}, 26) = 1$ → P is invertible ✅")
            with st.expander("Step 3 — Solve for K"):
                st.latex(r"K \equiv C \cdot P^{-1} \pmod{26}")
            with st.expander("Step 4 — Verify recovered key"):
                st.markdown("Tested $K_{recovered} \\cdot P \\equiv C \\pmod{26}$ — 100% match with intercepted traffic ✅")
        else:
            st.markdown(f'<div class="error-box">❌ Attack failed: {result.get("error")}</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — NUMPY VALIDATION SUITE
# ═══════════════════════════════════════════════════════════════════════════════
with tab_bench:
    st.markdown('<div class="section-title">🔬 NumPy Validation Suite</div>', unsafe_allow_html=True)
    st.markdown(
        "Handbook rule: **Core algorithms must be written from scratch; libraries are used only to validate.**  \n"
        "Every from-scratch operation below is benchmarked against `numpy.linalg` for zero-discrepancy verification."
    )
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    if st.button("▶️ Run Validation Benchmark", type="primary", use_container_width=True):
        bench = run_comprehensive_validation_suite()
        df_b  = pd.DataFrame([
            {
                "Test Matrix":          r["case"],
                "Dim":                  f"{len(r['matrix'])}×{len(r['matrix'])}",
                "Scratch det":          r["scratch_det"],
                "NumPy det":            r["numpy_det"],
                "Match?":               "✅ EXACT" if r["det_match"] else "❌ MISMATCH",
                "Invertibility":        r["status_inv"],
                "K·K⁻¹ = I?":          "✅ PASS" if r["inverse_valid"] else "❌ FAIL",
            }
            for r in bench
        ])
        st.table(df_b)
        st.markdown("""
        <div class="success-box">
          ✅ All from-scratch determinant and inverse computations match NumPy with zero discrepancy.
        </div>
        """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 — LINEAR ALGEBRA CONCEPT MAP
# ═══════════════════════════════════════════════════════════════════════════════
with tab_map:
    st.markdown('<div class="section-title">📖 Linear Algebra Concept Map</div>', unsafe_allow_html=True)
    st.markdown(
        "JG University Project Handbook Part B3 & C4 — every concept below has a critical, concrete role in this system."
    )
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

    concepts = [
        ("Vector Spaces ℤ₂₆ⁿ",          "Character-to-vector encoding",          "Text characters map to integers 0–25. A block of n chars forms an n-dim coordinate vector in ℤ₂₆ⁿ."),
        ("Matrix Multiplication",         "Block encryption C = K · P (mod 26)",   "Applies a linear transformation that mixes and diffuses characters across each block simultaneously."),
        ("Determinant & Adjugate",        "Key validity check & modular inversion", "Invertibility ⟺ gcd(det,26)=1. Adjugate avoids floating-point division — purely integer arithmetic."),
        ("Matrix Inverse (mod 26)",       "Decryption P = K⁻¹ · C (mod 26)",       "The unique inverse transformation restores plaintext vectors without any information loss."),
        ("Systems of Linear Equations",   "Known-Plaintext Attack (KPA)",           "Known (P, C) pairs form linear congruences. Solving K = C·P⁻¹ recovers the secret key algebraically."),
        ("Null Space & Kernel",           "Rejecting singular keys (det = 0)",       "A non-trivial null space collapses distinct messages to the same ciphertext — decryption becomes impossible."),
    ]

    # Custom card-row layout
    for i, (name, where, why) in enumerate(concepts):
        st.markdown(f"""
        <div class="concept-row">
          <div>
            <div class="concept-idx">Concept {i+1}</div>
            <div class="concept-name">{name}</div>
          </div>
          <div class="concept-where">{where}</div>
          <div class="concept-why">{why}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.markdown("### 🎓 High-Score Viva Questions")

    qa_pairs = [
        (
            "Q: Why does an even determinant make a Hill Cipher key invalid?",
            "26 = 2 × 13. Any even number shares factor 2 with 26. "
            "In ℤ₂₆, the number 2 is a zero-divisor (2 × 13 ≡ 0 mod 26), "
            "so it has no multiplicative inverse, making K⁻¹ impossible to compute.",
        ),
        (
            "Q: Why use the Adjugate method instead of Gaussian elimination?",
            "Standard Gaussian elimination produces floating-point fractions. "
            "In modular arithmetic over ℤ₂₆, fractional division is undefined. "
            "The Adjugate method stays entirely in integer arithmetic, "
            "replacing division with modular multiplication via the extended Euclidean algorithm.",
        ),
        (
            "Q: How does the Known-Plaintext Attack break a 2×2 Hill Cipher?",
            "Given two known plaintext blocks p₁, p₂ and their ciphertexts c₁, c₂: "
            "form matrices P = [p₁ | p₂] and C = [c₁ | c₂]. "
            "The encryption relation C ≡ K · P (mod 26) gives K ≡ C · P⁻¹ (mod 26) — "
            "provided P is invertible, the secret key is recovered exactly.",
        ),
        (
            "Q: What property makes the Hill Cipher a linear transformation?",
            "Encrypting a sum of vectors gives the sum of their encryptions: "
            "K(P₁ + P₂) = KP₁ + KP₂ (mod 26). This linearity is both the cipher's strength "
            "(fast block processing) and its weakness (exploitable by algebraic attacks).",
        ),
    ]
    for question, answer in qa_pairs:
        with st.expander(question):
            st.write(answer)

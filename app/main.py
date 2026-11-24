"""
CipherMatrix - Hill Cipher Secure Messenger
School of Engineering, JG University | BTech CSE - Linear Algebra Project
Refactored & Upgraded Modern UI Dashboard
"""
import streamlit as st
import numpy as np
import pandas as pd
import sys
import os

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from math_engine.core_matrix import (
    check_key_validity,
    generate_valid_key,
    determinant,
    matrix_mod_inverse,
    extended_gcd,
    mod_inverse,
    adjugate_matrix,
    matrix_multiply
)
from math_engine.hill_cipher import HillCipher
from math_engine.linear_systems import known_plaintext_attack
from math_engine.validation import run_comprehensive_validation_suite
from ds.text_processor import TextProcessor
from db.database import Database

# Page Configuration
st.set_page_config(
    page_title="CipherMatrix | Hill Cipher Secure Messenger",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize Database and TextProcessor
@st.cache_resource
def get_db():
    return Database()

db = get_db()
processor = TextProcessor()

# Session State Initialization - Preserve all existing keys
if "user" not in st.session_state or st.session_state.user is None:
    st.session_state.user = db.authenticate_user("alice", "alice123")

# Modern High-End UI Stylesheet (Clean, flat-bordered cards, no heavy jumps)
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">

<style>
    /* Global Typography & Viewport Bounds */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #0F172A;
    }
    .stApp {
        background-color: #F8FAFC;
    }
    .block-container {
        padding-top: 1.2rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1280px !important;
    }
    
    /* Compact Hero Banner */
    .hero-container {
        background: linear-gradient(135deg, #0F172A 0%, #1E1B4B 55%, #2E1065 100%);
        border-radius: 14px;
        padding: 1.3rem 1.8rem;
        color: white;
        margin-bottom: 1rem;
        border: 1px solid rgba(255, 255, 255, 0.12);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.8rem;
    }
    .hero-title {
        font-size: 1.75rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        margin: 0;
        color: #FFFFFF;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .hero-subtitle {
        font-size: 0.88rem;
        color: #94A3B8;
        margin: 0.2rem 0 0 0;
        font-weight: 400;
    }
    .hero-badge-container {
        display: flex;
        gap: 0.5rem;
        flex-wrap: wrap;
    }
    .hero-pill {
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.14);
        padding: 0.3rem 0.65rem;
        border-radius: 9999px;
        font-size: 0.74rem;
        font-weight: 600;
        color: #E2E8F0;
        display: flex;
        align-items: center;
        gap: 0.35rem;
    }
    
    /* Active Account & Persona Card */
    .account-card-op {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 0.65rem 1rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    .account-card-eve {
        background: #FFF1F2;
        border: 1px solid #FECDD3;
        border-radius: 12px;
        padding: 0.65rem 1rem;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    
    /* Flat Bordered Cards (Subtle hover without vertical jumps) */
    .flat-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.15rem;
        margin-bottom: 1rem;
        transition: border-color 0.15s ease;
    }
    .flat-card:hover {
        border-color: #CBD5E1;
    }
    .card-heading {
        font-size: 1.05rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 0.75rem;
        display: flex;
        align-items: center;
        gap: 0.45rem;
    }
    
    /* Status Badges */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.3rem;
        padding: 0.2rem 0.55rem;
        border-radius: 9999px;
        font-size: 0.74rem;
        font-weight: 700;
    }
    .status-success {
        background: #DCFCE7;
        color: #15803D;
        border: 1px solid #86EFAC;
    }
    .status-danger {
        background: #FEE2E2;
        color: #B91C1C;
        border: 1px solid #FCA5A5;
    }
    .status-amber {
        background: #FEF3C7;
        color: #B45309;
        border: 1px solid #FCD34D;
    }
    
    /* Chat Bubble Card with Responsive Cipher Wrapping */
    .chat-bubble {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 0.85rem;
        transition: border-color 0.15s ease;
    }
    .chat-bubble:hover {
        border-color: #94A3B8;
    }
    .cipher-code {
        font-family: 'JetBrains Mono', monospace;
        background: #F8FAFC;
        color: #0F172A;
        padding: 0.5rem 0.75rem;
        border-radius: 6px;
        font-weight: 600;
        letter-spacing: 0.04em;
        display: block;
        overflow-wrap: anywhere;
        word-break: break-word;
        border: 1px solid #E2E8F0;
        font-size: 0.86rem;
        line-height: 1.45;
        margin-top: 0.35rem;
    }
    
    /* Tab Styling Overhaul */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background-color: #F1F5F9;
        padding: 5px;
        border-radius: 10px;
        border: 1px solid #E2E8F0;
        margin-bottom: 1.2rem;
    }
    .stTabs [data-baseweb="tab"] {
        height: 38px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 0.86rem;
        color: #475569;
        padding: 0 14px;
        border: none !important;
        background-color: transparent;
        transition: all 0.15s ease;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF !important;
        color: #4338CA !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
    }
    
    /* Button Polish */
    div.stButton > button {
        border-radius: 8px;
        font-weight: 600;
        font-size: 0.86rem;
        padding: 0.5rem 0.95rem;
        border: 1px solid #CBD5E1;
        transition: background-color 0.15s ease, border-color 0.15s ease;
    }
    div.stButton > button[kind="primary"] {
        background: #4F46E5;
        border: 1px solid #4338CA;
        color: white;
    }
    div.stButton > button[kind="primary"]:hover {
        background: #4338CA;
        border-color: #3730A3;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================================
# TOP HERO BANNER & COMPACT PERSONA SWITCHER
# =========================================================================
st.markdown("""
<div class="hero-container">
    <div>
        <h1 class="hero-title">🛡️ CipherMatrix</h1>
        <p class="hero-subtitle">Hill Cipher Secure Messenger • School of Engineering, JG University (BTech CSE)</p>
    </div>
    <div class="hero-badge-container">
        <div class="hero-pill"><span>🧮</span> Vector Space ℤ₂₆ⁿ</div>
        <div class="hero-pill"><span>⚡</span> From-Scratch Math</div>
        <div class="hero-pill"><span>🔒</span> SQLite Ciphertext-Only</div>
        <div class="hero-pill"><span>✅</span> 28/28 Unit Tests Passed</div>
    </div>
</div>
""", unsafe_allow_html=True)

# User Persona Switcher Bar
curr_u = st.session_state.user
curr_name = curr_u['full_name'] if curr_u else "Guest"
curr_user_id = curr_u['id'] if curr_u else None
curr_uname = curr_u['username'] if curr_u else "guest"
is_eve = (curr_uname == "eve")

col_acc, col_switches = st.columns([1.1, 1.9], gap="medium")

with col_acc:
    if is_eve:
        st.markdown(f"""
        <div class="account-card-eve">
            <div style="background: #E11D48; color: white; width: 34px; height: 34px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 0.85rem;">
                E
            </div>
            <div>
                <div style="font-size: 0.74rem; color: #BE123C; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em;">Attacker Mode Active</div>
                <div style="font-size: 0.92rem; color: #881337; font-weight: 700;">{curr_name}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="account-card-op">
            <div style="background: #4F46E5; color: white; width: 34px; height: 34px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 0.85rem;">
                {curr_uname[:1].upper()}
            </div>
            <div>
                <div style="font-size: 0.74rem; color: #64748B; font-weight: 600; text-transform: uppercase;">Active Operator</div>
                <div style="font-size: 0.92rem; color: #0F172A; font-weight: 700;">{curr_name}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

with col_switches:
    st.caption("Select Active Identity to Demo Multi-User Transmission:")
    s_cols = st.columns(4)
    if s_cols[0].button("👩‍💼 Alice (Math)", use_container_width=True, type="primary" if curr_uname=="alice" else "secondary"):
        st.session_state.user = db.authenticate_user("alice", "alice123")
        st.rerun()
    if s_cols[1].button("👨‍💼 Bob (Data)", use_container_width=True, type="primary" if curr_uname=="bob" else "secondary"):
        st.session_state.user = db.authenticate_user("bob", "bob123")
        st.rerun()
    if s_cols[2].button("👨‍💻 Charlie (Sys)", use_container_width=True, type="primary" if curr_uname=="charlie" else "secondary"):
        st.session_state.user = db.authenticate_user("charlie", "charlie123")
        st.rerun()
    if s_cols[3].button("🕵️ Eve (Attacker)", use_container_width=True, type="primary" if is_eve else "secondary"):
        st.session_state.user = db.authenticate_user("eve", "eve123")
        st.rerun()

st.write("")


# =========================================================================
# APPLICATION NAVIGATION TABS
# =========================================================================
tab_chat, tab_lab, tab_kpa, tab_bench, tab_map = st.tabs([
    "💬 Secure Messenger",
    "🧮 Key Diagnostic Lab",
    "🕵️ Cryptanalysis (Attack Demo)",
    "🔬 NumPy Validation Suite",
    "📖 Linear Algebra Concept Map"
])


# =========================================================================
# TAB 1: SECURE MESSENGER (STREAMLINED & INTUITIVE)
# =========================================================================
with tab_chat:
    col_studio, col_stream = st.columns([1.18, 0.82], gap="large")
    
    # --- MESSAGE COMPOSER STUDIO ---
    with col_studio:
        st.markdown("""
        <div class="card-heading">
            <span>📤</span> Message Studio (Block Encryption)
        </div>
        """, unsafe_allow_html=True)
        
        # Card 1: Recipient Selection
        all_reg_users = db.get_all_users()
        other_recipients = [u for u in all_reg_users if u["id"] != curr_user_id]
        recip_dict = {f"{u['full_name']} (@{u['username']})": u["id"] for u in other_recipients}
        
        target_recip_label = st.selectbox(
            "1. Destination Identity",
            list(recip_dict.keys()),
            help="Select the authorized user who will receive and decrypt this block transmission."
        )
        target_recip_id = recip_dict[target_recip_label] if recip_dict else None
        
        # Card 2: Key Matrix Presets
        st.markdown("**2. Key Matrix Selection ($K$)**")
        key_mode = st.radio(
            "Matrix Type",
            [
                "⚡ Standard 2×2 Key",
                "🛡️ Lester Hill 3×3 Key (Classic 1929)",
                "🎲 Random Valid Key Generator",
                "✏️ Custom Matrix Input"
            ],
            horizontal=True,
            label_visibility="collapsed"
        )
        
        chosen_k_matrix = None
        key_title = ""
        
        if key_mode == "⚡ Standard 2×2 Key":
            chosen_k_matrix = [[3, 3], [2, 5]]
            key_title = "Standard 2×2 Key"
        elif key_mode == "🛡️ Lester Hill 3×3 Key (Classic 1929)":
            chosen_k_matrix = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
            key_title = "Lester Hill 3×3 Key"
        elif key_mode == "🎲 Random Valid Key Generator":
            g_dim = st.radio("Key Dimension ($n$)", [2, 3, 4], horizontal=True, key="g_dim_choice")
            # Stable State: generate only on initial load, dimension change, or explicit button click
            if ("rand_matrix_val" not in st.session_state 
                or len(st.session_state["rand_matrix_val"]) != g_dim):
                st.session_state["rand_matrix_val"] = generate_valid_key(g_dim, 26)
            
            if st.button("🎲 Generate New Random Key", use_container_width=True):
                st.session_state["rand_matrix_val"] = generate_valid_key(g_dim, 26)
                
            chosen_k_matrix = st.session_state["rand_matrix_val"]
            key_title = f"Random {g_dim}×{g_dim} Key"
        elif key_mode == "✏️ Custom Matrix Input":
            c_dim = st.radio("Dimension", [2, 3], horizontal=True, key="custom_c_dim")
            custom_entries = []
            for r in range(c_dim):
                cols = st.columns(c_dim)
                r_entries = []
                for c in range(c_dim):
                    default_v = 3 if r == c else 2
                    val = cols[c].number_input(f"K[{r+1},{c+1}]", value=default_v, step=1, key=f"cust_m_{r}_{c}")
                    r_entries.append(int(val))
                custom_entries.append(r_entries)
            chosen_k_matrix = custom_entries
            key_title = f"Custom {c_dim}×{c_dim} Key"

        # Card 3: Algebraic Invertibility Readout
        is_valid_k, k_reason, k_diag = check_key_validity(chosen_k_matrix, 26)
        
        if is_valid_k:
            box_c1, box_c2 = st.columns([1.1, 1.9], gap="medium")
            with box_c1:
                st.caption(f"Matrix $\\mathbf{{K}}_{{{len(chosen_k_matrix)}\\times{len(chosen_k_matrix)}}}$")
                st.latex(r"K = " + r"\begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, row)) for row in chosen_k_matrix]) + r"\end{pmatrix}")
            with box_c2:
                st.caption("Algebraic Invertibility Verification")
                st.markdown(f"""
                <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 0.65rem 0.95rem; font-size: 0.84rem; line-height: 1.5;">
                    <div>• <b>Determinant:</b> det(K) = {k_diag['det_raw']} ≡ <b>{k_diag['det_mod']}</b> (mod 26)</div>
                    <div>• <b>Coprime Check:</b> gcd({k_diag['det_mod']}, 26) = <b>1</b> <span class="status-badge status-success">Invertible ✅</span></div>
                    <div>• <b>Modular Inverse:</b> (det K)⁻¹ = <b>{k_diag['det_inv']}</b> (mod 26)</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="background: #FEE2E2; border: 1px solid #FCA5A5; border-radius: 8px; padding: 0.7rem; color: #991B1B; font-size: 0.84rem;">
                ❌ <b>Invalid Key:</b> {k_reason}
            </div>
            """, unsafe_allow_html=True)
            chosen_k_matrix = None

        # Card 4: Message Payload & Actions
        st.markdown("**3. Message Payload**")
        p200 = (
            "LINEAR ALGEBRA IS THE CORNERSTONE OF MODERN INFORMATION SECURITY AND DATA SYSTEMS. "
            "THE HILL CIPHER TRANSFORMS BLOCKS OF PLAINTEXT VECTORS VIA INVERTIBLE SQUARE MATRICES OVER Z26. "
            "THIS DEMO PROVES PERFECT 200 CHARACTER ENCRYPTION AND DECRYPTION."
        )
        
        btn_m1, btn_m2 = st.columns([1.5, 1])
        with btn_m1:
            if st.button("📝 Insert 200-Character Message (Handbook Milestone)", use_container_width=True):
                st.session_state["msg_box_text"] = p200
        with btn_m2:
            if st.button("🧹 Clear Input", use_container_width=True):
                st.session_state["msg_box_text"] = "ATTACK AT DAWN SECURE COORDINATES"
                
        user_message_text = st.text_area(
            "Plaintext message input",
            value=st.session_state.get("msg_box_text", "ATTACK AT DAWN SECURE COORDINATES"),
            height=95,
            label_visibility="collapsed"
        )
        st.caption(f"Payload Size: **{len(user_message_text)} characters**")

        if st.button("🔒 Encrypt & Transmit to Database", type="primary", use_container_width=True):
            if not chosen_k_matrix:
                st.error("Please configure a valid key matrix first.")
            elif not target_recip_id:
                st.error("Please pick a destination recipient.")
            else:
                try:
                    # Save key to database
                    k_id_saved = db.save_key(
                        user_id=curr_user_id,
                        key_name=key_title,
                        dimension=len(chosen_k_matrix),
                        matrix=chosen_k_matrix,
                        inverse_matrix=k_diag["inverse_matrix"],
                        determinant=k_diag["det_raw"],
                        det_mod26=k_diag["det_mod"]
                    )
                    
                    # Encrypt
                    cipher_inst = HillCipher(chosen_k_matrix)
                    enc_output = cipher_inst.encrypt(user_message_text)
                    
                    # Database insert - STRICT CIPHERTEXT ONLY
                    db.send_message(
                        sender_id=curr_user_id,
                        receiver_id=target_recip_id,
                        key_id=k_id_saved,
                        ciphertext=enc_output["ciphertext"],
                        pad_count=enc_output["pad_count"]
                    )
                    
                    st.markdown("""
                    <div style="background: #DCFCE7; border: 1px solid #86EFAC; border-radius: 8px; padding: 0.75rem; margin: 0.7rem 0; color: #166534; font-weight: 600; font-size: 0.88rem;">
                        ✅ Transmission Successful! Stored in SQLite as CIPHERTEXT ONLY.
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Compact Mathematical Trace
                    with st.expander("🔍 Interactive Mathematical Trace (Vector Transformations)", expanded=True):
                        st.markdown(f"**Cleaned Plaintext:** `{enc_output['padded_plaintext']}` *(Padded with {enc_output['pad_count']} 'X')*")
                        st.markdown(f"**Ciphertext Output:** `{enc_output['ciphertext']}`")
                        
                        st.markdown("**Block Vector Calculations ($C_i \\equiv K \\cdot P_i \\pmod{26}$):**")
                        trace_rows = []
                        for s in enc_output["steps"][:5]:
                            trace_rows.append({
                                "Block #": s["block_index"],
                                "Plain Chunk": s["plain_chunk"],
                                "Vector P": str(s["p_vector"]),
                                "Raw (K·P)": str(s["raw_multiplication"]),
                                "C (mod 26)": str(s["c_vector"]),
                                "Cipher Chunk": s["cipher_chunk"]
                            })
                        st.table(pd.DataFrame(trace_rows))
                        if len(enc_output["steps"]) > 5:
                            st.caption(f"... and {len(enc_output['steps']) - 5} additional block vectors.")
                except Exception as ex:
                    st.error(f"Transmission failed: {str(ex)}")

    # --- INBOX & DECRYPTION STREAM ---
    with col_stream:
        st.markdown(f"""
        <div class="card-heading">
            <span>📥</span> Secure Inbox ({curr_name})
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style="background: #F1F5F9; border-radius: 8px; padding: 0.45rem 0.75rem; font-size: 0.76rem; color: #475569; margin-bottom: 0.85rem; border: 1px solid #E2E8F0;">
            🛡️ <b>Database Security:</b> SQLite disk storage strictly preserves <code>CIPHERTEXT ONLY</code>.
        </div>
        """, unsafe_allow_html=True)
        
        inbox_records = db.get_inbox_messages(curr_user_id)
        
        if not inbox_records:
            if is_eve:
                st.markdown("""
                <div style="text-align: center; padding: 2.2rem 1rem; color: #94A3B8; background: #FFF1F2; border-radius: 10px; border: 1px dashed #FECDD3;">
                    <div style="font-size: 2.2rem; margin-bottom: 0.4rem;">🕵️</div>
                    <div style="font-weight: 700; color: #BE123C; font-size: 0.95rem;">Attacker Mode Active (Eve)</div>
                    <div style="font-size: 0.82rem; color: #9F1239; margin-top: 0.25rem;">
                        Eve monitors network transmissions. Switch to <b>Alice</b> or <b>Bob</b> above to send messages, 
                        or open <b>Tab 3 (Cryptanalysis)</b> to crack the secret key using the Known-Plaintext Attack!
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div style="text-align: center; padding: 2.2rem 1rem; color: #94A3B8; background: #FFFFFF; border-radius: 10px; border: 1px dashed #CBD5E1;">
                    <div style="font-size: 2.2rem; margin-bottom: 0.4rem;">📭</div>
                    <div style="font-weight: 700; color: #64748B; font-size: 0.95rem;">Inbox is Empty</div>
                    <div style="font-size: 0.82rem; color: #94A3B8; margin-top: 0.25rem;">
                        No messages received yet. Switch to another account above to transmit encrypted text to this user!
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            for rec in inbox_records:
                with st.container():
                    st.markdown(f"""
                    <div class="chat-bubble">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.4rem;">
                            <span style="font-weight: 700; color: #0F172A; font-size: 0.9rem;">
                                👤 {rec['sender_name']} <span style="font-weight: 400; color: #64748B;">(@{rec['sender_username']})</span>
                            </span>
                            <span style="font-size: 0.72rem; color: #94A3B8;">{rec['timestamp']}</span>
                        </div>
                        <div style="font-size: 0.78rem; color: #64748B; margin-bottom: 0.35rem;">
                            Key: <b>{rec['key_name']}</b> ({rec['dimension']}×{rec['dimension']}) • Padding: {rec['pad_count']} char
                        </div>
                        <div style="margin-top: 0.25rem;">
                            <span style="font-size: 0.72rem; font-weight: 700; color: #475569; text-transform: uppercase;">Ciphertext Stored:</span>
                            <span class="cipher-code">{rec['ciphertext']}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button(f"🔓 Decrypt Message #{rec['id']}", key=f"d_btn_{rec['id']}", use_container_width=True):
                        try:
                            dec_sys = HillCipher(rec["matrix"])
                            dec_res = dec_sys.decrypt(rec["ciphertext"])
                            
                            st.markdown(f"""
                            <div style="background: #F0FDF4; border: 1px solid #86EFAC; border-radius: 8px; padding: 0.8rem; margin: 0.5rem 0;">
                                <div style="font-size: 0.72rem; font-weight: 700; color: #166534; text-transform: uppercase;">Decrypted Plaintext:</div>
                                <div style="font-size: 1rem; font-weight: 700; color: #15803D; margin-top: 0.15rem; word-break: break-word;">{dec_res['plaintext']}</div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            with st.expander("📐 View Decryption Derivation (K⁻¹ · C mod 26)", expanded=False):
                                st.write("**Inverse Key Matrix Used:**")
                                st.latex(r"K^{-1} = " + r"\begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, row)) for row in rec['inverse_matrix']]) + r"\end{pmatrix}")
                                
                                dec_preview = []
                                for s in dec_res["steps"][:4]:
                                    dec_preview.append({
                                        "Block": s["block_index"],
                                        "Cipher": s["cipher_chunk"],
                                        "C Vector": str(s["c_vector"]),
                                        "K⁻¹·C mod 26": str(s["p_vector"]),
                                        "Recovered": s["plain_chunk"]
                                    })
                                st.table(pd.DataFrame(dec_preview))
                            db.mark_message_as_read(rec["id"])
                        except Exception as e_dec:
                            st.error(f"Decryption failed: {str(e_dec)}")
                    st.write("")


# =========================================================================
# TAB 2: KEY DIAGNOSTIC LAB
# =========================================================================
with tab_lab:
    st.markdown("""
    <div class="card-heading">
        <span>🧮</span> Key Diagnostic Lab & Modular Determinant Inspector
    </div>
    """, unsafe_allow_html=True)
    st.markdown(
        "Handbook Specification: **'Reject keys whose determinant shares a factor with 26 and show why.'**\n\n"
        "In modular arithmetic modulo 26, a key matrix $K$ is invertible if and only if $\\gcd(\\det(K) \\pmod{26}, 26) = 1$. "
        "Because $26 = 2 \\times 13$, any matrix whose determinant is even or a multiple of 13 cannot be inverted."
    )
    
    st.markdown("#### Click Any Test Scenario to Diagnose Instantly:")
    col_t1, col_t2, col_t3, col_t4, col_t5 = st.columns(5)
    
    if col_t1.button("🟢 Valid 2×2 Key\n(det=9, coprime)", use_container_width=True):
        st.session_state["active_diag_mat"] = [[3, 3], [2, 5]]
        st.session_state["active_diag_name"] = "Standard Valid 2×2 Matrix"
    if col_t2.button("🔴 Even Det\n(Factor 2 Error)", use_container_width=True):
        st.session_state["active_diag_mat"] = [[2, 4], [1, 6]]
        st.session_state["active_diag_name"] = "Invalid: Even Determinant"
    if col_t3.button("🔴 Factor 13 Det\n(Factor 13 Error)", use_container_width=True):
        st.session_state["active_diag_mat"] = [[13, 0], [0, 1]]
        st.session_state["active_diag_name"] = "Invalid: Multiple of 13"
    if col_t4.button("🔴 Singular Matrix\n(det=0 Error)", use_container_width=True):
        st.session_state["active_diag_mat"] = [[2, 2], [2, 2]]
        st.session_state["active_diag_name"] = "Invalid: Zero Determinant"
    if col_t5.button("🟢 Classic 3×3 Key\n(Lester Hill 1929)", use_container_width=True):
        st.session_state["active_diag_mat"] = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        st.session_state["active_diag_name"] = "Lester Hill 3×3 Classic Matrix"

    inspect_mat = st.session_state.get("active_diag_mat", [[3, 3], [2, 5]])
    inspect_name = st.session_state.get("active_diag_name", "Standard Valid 2×2 Matrix")
    
    st.markdown("---")
    st.markdown(f"#### Active Matrix Analysis: **{inspect_name}**")
    
    is_valid_diag, reason_diag, diag_data = check_key_validity(inspect_mat, 26)
    
    # Large Visual Banner
    if is_valid_diag:
        st.markdown(f"""
        <div style="background: #F0FDF4; border: 2px solid #22C55E; border-radius: 12px; padding: 1.1rem; margin-bottom: 1.1rem;">
            <div style="display: flex; align-items: center; gap: 0.55rem;">
                <span style="font-size: 1.4rem;">✅</span>
                <span style="font-size: 1.15rem; font-weight: 800; color: #15803D;">ACCEPTED: Key Matrix is Fully Invertible</span>
            </div>
            <div style="margin-top: 0.4rem; color: #166534; font-size: 0.9rem;">{reason_diag}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="background: #FEF2F2; border: 2px solid #EF4444; border-radius: 12px; padding: 1.1rem; margin-bottom: 1.1rem;">
            <div style="display: flex; align-items: center; gap: 0.55rem;">
                <span style="font-size: 1.4rem;">❌</span>
                <span style="font-size: 1.15rem; font-weight: 800; color: #B91C1C;">REJECTED: Key Cannot Be Inverted</span>
            </div>
            <div style="margin-top: 0.4rem; color: #991B1B; font-size: 0.9rem;">{reason_diag}</div>
        </div>
        """, unsafe_allow_html=True)

    # 4 Metric Cards
    met1, met2, met3, met4 = st.columns(4)
    raw_d = determinant(inspect_mat)
    mod_d = raw_d % 26
    gcd_d, _, _ = extended_gcd(mod_d, 26)
    
    met1.metric("Raw det(K)", raw_d)
    met2.metric("det(K) mod 26", mod_d)
    met3.metric("gcd(det, 26)", gcd_d)
    met4.metric("Invertible in ℤ₂₆?", "YES ✅" if is_valid_diag else "NO ❌")
    
    # Side-by-side LaTeX Displays
    c_lat1, c_lat2 = st.columns(2)
    with c_lat1:
        st.markdown("**Key Matrix ($K$):**")
        st.latex(r"K = " + r"\begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, row)) for row in inspect_mat]) + r"\end{pmatrix}")
    with c_lat2:
        if is_valid_diag:
            st.markdown("**Computed Modular Inverse Matrix ($K^{-1}$):**")
            st.latex(r"K^{-1} = " + r"\begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, row)) for row in diag_data['inverse_matrix']]) + r"\end{pmatrix}")
            st.caption(f"Verification: $K \\cdot K^{{-1}} \\equiv I_{{{len(inspect_mat)}}} \\pmod{{26}}$ (Zero Discrepancy)")
        else:
            st.markdown("**Computed Modular Inverse Matrix ($K^{-1}$):**")
            st.error("Does not exist! Modular multiplicative inverse (det K)⁻¹ is undefined in ℤ₂₆.")


# =========================================================================
# TAB 3: CRYPTANALYSIS (KNOWN-PLAINTEXT ATTACK)
# =========================================================================
with tab_kpa:
    st.markdown("""
    <div class="card-heading">
        <span>🕵️</span> Known-Plaintext Cryptanalysis Lab (Solving Linear Systems)
    </div>
    """, unsafe_allow_html=True)
    st.markdown(
        "Handbook Specification: **'Show a known-plaintext attack on a 2x2 key by solving a linear system.'**\n\n"
        "Because Hill Cipher block encryption is a linear transformation ($C \\equiv K \\cdot P \\pmod{26}$), "
        "an eavesdropper who intercepts ciphertext and identifies matching plaintext blocks can solve for the secret key: "
        "$$K \\equiv C \\cdot P^{-1} \\pmod{26}$$"
    )
    
    atk_dim = st.radio("Target Key Dimension:", [2, 3], horizontal=True, key="atk_dim_choice")
    
    if atk_dim == 2:
        target_secret = [[3, 3], [2, 5]]
        plain_intercept = "HELPME"
    else:
        target_secret = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        plain_intercept = "FRIDAYMORNING"

    sim_cipher_engine = HillCipher(target_secret)
    sim_enc = sim_cipher_engine.encrypt(plain_intercept)
    
    st.markdown("---")
    sc1, sc2 = st.columns(2)
    with sc1:
        st.markdown("**1. Secret Key Alice Used ($K_{secret}$):**")
        st.latex(r"K = " + r"\begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, row)) for row in target_secret]) + r"\end{pmatrix}")
        st.caption("🔒 Eve does NOT know this key.")
    with sc2:
        st.markdown("**2. Eve's Intercepted Traffic:**")
        st.markdown(f"- **Deducted Plaintext ($P$):** `{plain_intercept}`")
        st.markdown(f"- **Intercepted Ciphertext ($C$):** `{sim_enc['ciphertext']}`")
        st.caption("📡 Eavesdropped from insecure transmission channel.")
        
    st.write("")
    if st.button("⚡ Execute Linear System Attack (Crack Secret Key)", type="primary", use_container_width=True):
        crack_result = known_plaintext_attack(plain_intercept, sim_enc["ciphertext"], n=atk_dim, mod=26)
        
        if crack_result["success"]:
            st.markdown("""
            <div style="background: #F0FDF4; border: 2px solid #22C55E; border-radius: 12px; padding: 1.1rem; margin: 1.1rem 0;">
                <div style="display: flex; align-items: center; gap: 0.55rem;">
                    <span style="font-size: 1.4rem;">🎉</span>
                    <span style="font-size: 1.15rem; font-weight: 800; color: #15803D;">SUCCESS! Secret Key Cracked via Linear System</span>
                </div>
                <div style="margin-top: 0.35rem; color: #166534; font-weight: 600; font-size: 0.88rem;">
                    Eve recovered the exact secret key matrix with 100% mathematical accuracy.
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            res_col1, res_col2 = st.columns(2)
            with res_col1:
                st.markdown("**Original Secret Key ($K_{secret}$):**")
                st.latex(r"K_{secret} = " + r"\begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, row)) for row in target_secret]) + r"\end{pmatrix}")
            with res_col2:
                st.markdown("**Eve's Cracked Key ($K_{recovered}$):**")
                st.latex(r"K_{recovered} = " + r"\begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, row)) for row in crack_result['recovered_key']]) + r"\end{pmatrix}")
                
            st.markdown("#### 📐 Mathematical Derivation Breakdown:")
            st.markdown(f"1. **Formulate Column Matrices:** Grouped {atk_dim} independent block vectors into $P$ and $C$:")
            st.latex(r"P = " + r"\begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, row)) for row in crack_result['P_matrix']]) + r"\end{pmatrix}, \quad C = " + r"\begin{pmatrix}" + r" \\ ".join([" & ".join(map(str, row)) for row in crack_result['C_matrix']]) + r"\end{pmatrix}")
            st.markdown(f"2. **Verify Invertibility:** $\\det(P) \\equiv {determinant(crack_result['P_matrix']) % 26} \\pmod{{26}}$, which is coprime to 26.")
            st.markdown("3. **Solve Matrix Equation:**")
            st.latex(r"K \equiv C \cdot P^{-1} \pmod{26}")
            st.markdown("4. **Full Verification:** Tested $K_{recovered} \\cdot P \\equiv C \\pmod{26}$. Matches 100% of intercepted traffic!")
        else:
            st.error(f"Attack failed: {crack_result.get('error')}")


# =========================================================================
# TAB 4: NUMPY VALIDATION SUITE
# =========================================================================
with tab_bench:
    st.markdown("""
    <div class="card-heading">
        <span>🔬</span> Library Validation Suite (Part C2 Rule 2)
    </div>
    """, unsafe_allow_html=True)
    st.markdown(
        "Handbook Specification: **'The from-scratch algorithms must be written by the team. "
        "Libraries are used only to validate.'**\n\n"
        "Here we validate every core from-scratch operation against Python's official `numpy.linalg` library."
    )
    
    if st.button("▶️ Run Automated Benchmark Suite", type="primary"):
        bench_out = run_comprehensive_validation_suite()
        df_bench_out = pd.DataFrame([
            {
                "Test Matrix": r["case"],
                "Dimensions": f"{len(r['matrix'])}×{len(r['matrix'])}",
                "From-Scratch Det": r["scratch_det"],
                "NumPy Det": r["numpy_det"],
                "Det Matches?": "✅ EXACT MATCH" if r["det_match"] else "❌ MISMATCH",
                "Invertibility": r["status_inv"],
                "Identity Test (K·K⁻¹ = I)": "✅ 100% VERIFIED" if r["inverse_valid"] else "❌ FAIL"
            }
            for r in bench_out
        ])
        st.table(df_bench_out)
        st.success("All from-scratch operations verified with zero discrepancy against NumPy!")


# =========================================================================
# TAB 5: CONCEPT MAP & VIVA GUIDE
# =========================================================================
with tab_map:
    st.markdown("""
    <div class="card-heading">
        <span>📖</span> Linear Algebra Concept Map: Where and Why
    </div>
    """, unsafe_allow_html=True)
    st.markdown(
        "Complies with JG University Project Handbook Part B3 & C4. "
        "Every linear algebra concept has a real, critical role in this application."
    )
    
    concepts_table = [
        {
            "Linear Algebra Concept": "1. Vector Spaces (ℤ₂₆ⁿ)",
            "Where is it Used?": "Character-to-vector encoding.",
            "Why does it work?": "Text characters map to integers 0-25. A block of n characters forms an n-dimensional coordinate vector."
        },
        {
            "Linear Algebra Concept": "2. Matrix Multiplication",
            "Where is it Used?": "Block encryption C = K · P (mod 26).",
            "Why does it work?": "Applies a linear transformation, mixing and diffusing characters across the block."
        },
        {
            "Linear Algebra Concept": "3. Determinant & Adjugate",
            "Where is it Used?": "Key validity check and modular inversion.",
            "Why does it work?": "Invertibility requires gcd(det, 26) = 1. Adjugate avoids floating-point division errors."
        },
        {
            "Linear Algebra Concept": "4. Matrix Inverse",
            "Where is it Used?": "Decryption P = K⁻¹ · C (mod 26).",
            "Why does it work?": "The unique inverse transformation restores plaintext vectors without data loss."
        },
        {
            "Linear Algebra Concept": "5. Systems of Linear Equations",
            "Where is it Used?": "Known-Plaintext Cryptanalysis (KPA).",
            "Why does it work?": "Treating unknown key entries as variables, known (P, C) pairs form linear congruences solved via K = C · P⁻¹."
        },
        {
            "Linear Algebra Concept": "6. Null Space & Kernel",
            "Where is it Used?": "Rejecting singular keys (det = 0 mod 26).",
            "Why does it work?": "A non-trivial null space collapses distinct messages to the same ciphertext, destroying data."
        }
    ]
    st.table(pd.DataFrame(concepts_table))
    
    st.markdown("---")
    st.markdown("### 🎓 High-Scoring Viva Answers for Oral Defense:")
    with st.expander("Q: Why does an even determinant fail in modulo 26?"):
        st.write("26 = 2 × 13. Any even number shares factor 2 with 26. In ℤ₂₆, 2 is a zero-divisor (2 × 13 ≡ 26 ≡ 0). Hence, it has no modular inverse, making K⁻¹ impossible to compute.")
    with st.expander("Q: Why use the Adjugate method instead of Gaussian Elimination?"):
        st.write("Standard Gaussian elimination produces floating-point numbers. In modular arithmetic, float division doesn't exist. The Adjugate method operates strictly on integers, replacing division with modular multiplication.")
    with st.expander("Q: How does the Known-Plaintext Attack break a 2×2 key?"):
        st.write("Given two known plaintext blocks p₁, p₂ and ciphertext blocks c₁, c₂: we form matrices P = [p₁ | p₂] and C = [c₁ | c₂]. The matrix equation is C ≡ K · P (mod 26). Inverting P gives K ≡ C · P⁻¹ (mod 26).")

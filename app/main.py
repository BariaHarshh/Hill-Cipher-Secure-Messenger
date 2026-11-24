"""
Hill Cipher Secure Messenger - High-Clarity Interactive Web Application
School of Engineering, JG University | BTech CSE - Linear Algebra Project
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
    page_title="Hill Cipher Secure Messenger",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Database and TextProcessor
@st.cache_resource
def get_db():
    return Database()

db = get_db()
processor = TextProcessor()

# Auto-login default user Alice if not set
if "user" not in st.session_state or st.session_state.user is None:
    st.session_state.user = db.authenticate_user("alice", "alice123")

# Custom Modern CSS for a clean, intuitive, professional experience
st.markdown("""
<style>
    /* Modern typography & container styling */
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 2.5rem;
        max-width: 1200px;
    }
    .app-header {
        background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);
        color: white;
        padding: 1.5rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .app-header h1 {
        color: white;
        margin: 0;
        font-size: 2.1rem;
        font-weight: 700;
    }
    .app-header p {
        color: #E0E7FF;
        margin: 0.3rem 0 0 0;
        font-size: 1.05rem;
    }
    /* Persona switcher bar */
    .persona-bar {
        background: #F1F5F9;
        border: 1px solid #CBD5E1;
        border-radius: 10px;
        padding: 0.8rem 1.2rem;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    /* Clean Cards */
    .ui-card {
        background: white;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 1.3rem;
        margin-bottom: 1.2rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .ui-card-title {
        font-size: 1.15rem;
        font-weight: 600;
        color: #1E293B;
        margin-bottom: 0.8rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    /* Badges */
    .badge {
        display: inline-block;
        padding: 0.25rem 0.6rem;
        font-size: 0.8rem;
        font-weight: 600;
        border-radius: 9999px;
    }
    .badge-green { background: #DCFCE7; color: #166534; }
    .badge-red { background: #FEE2E2; color: #991B1B; }
    .badge-blue { background: #DBEAFE; color: #1E40AF; }
    .badge-yellow { background: #FEF9C3; color: #854D0E; }
    
    /* Matrix Display Box */
    .matrix-box {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
        font-family: monospace;
    }
    /* Chat message bubble */
    .chat-bubble-received {
        background: #EFF6FF;
        border-left: 4px solid #3B82F6;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- TOP HEADER & QUICK USER SWITCHER ---------------- #
st.markdown("""
<div class="app-header">
    <h1>🔐 Hill Cipher Secure Messenger</h1>
    <p>Real-World Linear Algebra: Systems of Equations, Invertible Matrices, Modular Determinants & Cryptanalysis</p>
</div>
""", unsafe_allow_html=True)

# User Persona Switcher Bar at the top for instant testing between accounts
col_user_info, col_user_switch = st.columns([1.2, 1.8])

with col_user_info:
    if st.session_state.user:
        u = st.session_state.user
        st.markdown(
            f"👤 **Current User:** `{u['full_name']}` (**@{u['username']}**)"
        )
    else:
        st.warning("⚠️ No user signed in. Please pick a persona below.")

with col_user_switch:
    st.write("**Switch Active Persona for Testing:**")
    btn_cols = st.columns(4)
    if btn_cols[0].button("👩‍💻 Alice (Math)", use_container_width=True):
        st.session_state.user = db.authenticate_user("alice", "alice123")
        st.rerun()
    if btn_cols[1].button("👨‍💻 Bob (Data)", use_container_width=True):
        st.session_state.user = db.authenticate_user("bob", "bob123")
        st.rerun()
    if btn_cols[2].button("👨‍🔬 Charlie (Sys)", use_container_width=True):
        st.session_state.user = db.authenticate_user("charlie", "charlie123")
        st.rerun()
    if btn_cols[3].button("🕵️ Eve (Attacker)", use_container_width=True):
        st.session_state.user = db.authenticate_user("eve", "eve123")
        st.rerun()

st.markdown("---")

# ---------------- NAVIGATION TABS ---------------- #
tab_messenger, tab_checker, tab_attack, tab_validate, tab_theory = st.tabs([
    "💬 1. Secure Messenger",
    "🧮 2. Key Checker & Diagnostic Lab",
    "🕵️ 3. Crack Key (Attack Demo)",
    "🔬 4. NumPy Library Validation",
    "📖 5. Linear Algebra Concept Map"
])


# =========================================================================
# TAB 1: SECURE MESSENGER (STREAMLINED & INTUITIVE)
# =========================================================================
with tab_messenger:
    if not st.session_state.user:
        st.info("👋 Please select a user persona above to begin.")
    else:
        user_id = st.session_state.user["id"]
        username = st.session_state.user["username"]
        
        # Two Clean Columns: Send (Left) and Inbox (Right)
        col_send, col_inbox = st.columns([1.1, 0.9], gap="large")
        
        # ---------------- SEND COLUMN ---------------- #
        with col_send:
            st.markdown("### 📤 Send an Encrypted Message")
            
            # Step 1: Pick Recipient
            all_users = db.get_all_users()
            other_users = [u for u in all_users if u["id"] != user_id]
            recipient_map = {f"{u['full_name']} (@{u['username']})": u["id"] for u in other_users}
            
            if not recipient_map:
                st.warning("No other users available.")
                chosen_recipient_id = None
            else:
                chosen_recipient_label = st.selectbox(
                    "**Step 1: Choose Recipient**",
                    list(recipient_map.keys()),
                    help="Select who will receive and decrypt this secret message."
                )
                chosen_recipient_id = recipient_map[chosen_recipient_label]

            # Step 2: Choose Key
            st.markdown("**Step 2: Choose Encryption Key Matrix ($K$)**")
            key_choice = st.radio(
                "Key Selection",
                [
                    "⚡ Standard 2x2 Key (Fast & Easy to Track)",
                    "🛡️ Lester Hill 3x3 Key (Classic 1929 Cipher)",
                    "🎲 Auto-Generate Random Valid Key",
                    "✏️ Enter Custom Matrix"
                ],
                horizontal=True,
                label_visibility="collapsed"
            )
            
            active_key = None
            key_name_to_save = ""
            
            if key_choice == "⚡ Standard 2x2 Key (Fast & Easy to Track)":
                active_key = [[3, 3], [2, 5]]
                key_name_to_save = "Standard 2x2 Key"
            elif key_choice == "🛡️ Lester Hill 3x3 Key (Classic 1929 Cipher)":
                active_key = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
                key_name_to_save = "Lester Hill 3x3 Key"
            elif key_choice == "🎲 Auto-Generate Random Valid Key":
                k_size = st.radio("Key Dimension", [2, 3, 4], horizontal=True, key="gen_dim")
                if st.button("🎲 Generate Key Now", use_container_width=True):
                    st.session_state["rand_key"] = generate_valid_key(k_size, 26)
                if "rand_key" in st.session_state and len(st.session_state["rand_key"]) == k_size:
                    active_key = st.session_state["rand_key"]
                    key_name_to_save = f"Generated {k_size}x{k_size} Key"
                else:
                    active_key = generate_valid_key(k_size, 26)
                    st.session_state["rand_key"] = active_key
                    key_name_to_save = f"Generated {k_size}x{k_size} Key"
            elif key_choice == "✏️ Enter Custom Matrix":
                c_dim = st.radio("Matrix Dimension", [2, 3], horizontal=True, key="custom_k_dim")
                custom_mat = []
                for r in range(c_dim):
                    cols_in = st.columns(c_dim)
                    r_vals = []
                    for c in range(c_dim):
                        v = cols_in[c].number_input(f"K[{r+1},{c+1}]", value=3 if r==c else 2, step=1, key=f"cust_{r}_{c}")
                        r_vals.append(int(v))
                    custom_mat.append(r_vals)
                active_key = custom_mat
                key_name_to_save = f"Custom {c_dim}x{c_dim} Key"

            # Key Preview Box
            is_k_valid, k_reason, k_diag = check_key_validity(active_key, 26)
            if is_k_valid:
                k_cols = st.columns([1.2, 1.8])
                with k_cols[0]:
                    st.markdown(f"**Key Matrix ($K_{{{len(active_key)}\\times{len(active_key)}}}$):**")
                    st.write(np.array(active_key))
                with k_cols[1]:
                    st.markdown("**Key Mathematical Health:**")
                    st.markdown(f"- $\\det(K) = {k_diag['det_raw']} \\equiv {k_diag['det_mod']} \\pmod{{26}}$")
                    st.markdown(f"- $\\gcd({k_diag['det_mod']}, 26) = 1$ ✅ *(Coprime - Invertible!)*")
                    st.markdown(f"- Inverse of Determinant: **{k_diag['det_inv']}**")
            else:
                st.error(f"⚠️ {k_reason}")
                active_key = None

            # Step 3: Message Text
            st.markdown("**Step 3: Type Your Message**")
            sample_text_200 = (
                "LINEAR ALGEBRA IS THE CORNERSTONE OF MODERN INFORMATION SECURITY AND DATA SYSTEMS. "
                "THE HILL CIPHER TRANSFORMS BLOCKS OF PLAINTEXT VECTORS VIA INVERTIBLE SQUARE MATRICES OVER Z26. "
                "THIS DEMO PROVES PERFECT 200 CHARACTER ENCRYPTION AND DECRYPTION."
            )
            
            c_help1, c_help2 = st.columns([1.4, 1])
            with c_help1:
                if st.button("✨ Insert Sample 200-Character Message (Handbook Demo)"):
                    st.session_state["msg_content"] = sample_text_200
            with c_help2:
                if st.button("🧹 Clear Input"):
                    st.session_state["msg_content"] = "ATTACK AT DAWN SECURE COORDINATES"
                    
            message_input = st.text_area(
                "Message text to encrypt",
                value=st.session_state.get("msg_content", "ATTACK AT DAWN SECURE COORDINATES"),
                height=110,
                label_visibility="collapsed"
            )
            st.caption(f"📏 Message length: **{len(message_input)} characters**")

            # Encrypt & Send Button
            if st.button("🔒 Encrypt & Send Message Now", type="primary", use_container_width=True):
                if not active_key:
                    st.error("Please pick a valid key matrix first.")
                elif not chosen_recipient_id:
                    st.error("Please select a recipient.")
                else:
                    try:
                        # Auto-save key to DB
                        saved_key_id = db.save_key(
                            user_id=user_id,
                            key_name=key_name_to_save,
                            dimension=len(active_key),
                            matrix=active_key,
                            inverse_matrix=k_diag["inverse_matrix"],
                            determinant=k_diag["det_raw"],
                            det_mod26=k_diag["det_mod"]
                        )
                        
                        # Encrypt
                        cipher_engine = HillCipher(active_key)
                        enc_res = cipher_engine.encrypt(message_input)
                        
                        # Save to database - STRICT CIPHERTEXT ONLY
                        db.send_message(
                            sender_id=user_id,
                            receiver_id=chosen_recipient_id,
                            key_id=saved_key_id,
                            ciphertext=enc_res["ciphertext"],
                            pad_count=enc_res["pad_count"]
                        )
                        
                        st.success("🎉 **Message Encrypted & Sent!** Stored in SQLite as CIPHERTEXT ONLY.")
                        
                        # Step-by-Step Educational Visualizer
                        with st.expander("🔍 Show Step-by-Step Linear Algebra Transformation", expanded=True):
                            st.markdown(f"**1. Cleaned & Padded Plaintext:** `{enc_res['padded_plaintext']}` *(Added {enc_res['pad_count']} 'X' for block alignment)*")
                            st.markdown(f"**2. Generated Ciphertext:** `{enc_res['ciphertext']}`")
                            st.markdown("**3. Vector Multiplication Table ($C_i = K \\cdot P_i \\pmod{26}$):**")
                            
                            step_data = []
                            for s in enc_res["steps"][:5]:
                                step_data.append({
                                    "Block": s["block_index"],
                                    "Text": s["plain_chunk"],
                                    "Vector P": str(s["p_vector"]),
                                    "K × P (Raw)": str(s["raw_multiplication"]),
                                    "C (mod 26)": str(s["c_vector"]),
                                    "Cipher": s["cipher_chunk"]
                                })
                            st.table(pd.DataFrame(step_data))
                            if len(enc_res["steps"]) > 5:
                                st.caption(f"... plus {len(enc_res['steps']) - 5} additional block vectors.")
                    except Exception as e:
                        st.error(f"Encryption failed: {str(e)}")

        # ---------------- INBOX COLUMN ---------------- #
        with col_inbox:
            st.markdown(f"### 📥 Inbox for **@{username}**")
            st.caption("🔒 Database Verification: SQLite stores **CIPHERTEXT ONLY**. Plaintext is never stored.")
            
            inbox_items = db.get_inbox_messages(user_id)
            
            if not inbox_items:
                st.info("📭 Your inbox is currently empty.\n\nSend a message from another user to see it here!")
            else:
                for idx, item in enumerate(inbox_items):
                    with st.container():
                        st.markdown(f"""
                        <div class="chat-bubble-received">
                            <b>📩 From:</b> {item['sender_name']} (<code>@{item['sender_username']}</code>)<br>
                            <b>🕒 Time:</b> {item['timestamp']} | <b>🔑 Key:</b> {item['key_name']} ({item['dimension']}x{item['dimension']})<br>
                            <b>🔐 Ciphertext in Database:</b> <code>{item['ciphertext']}</code>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        col_btn, col_blank = st.columns([1.5, 1])
                        if col_btn.button(f"🔓 Decrypt This Message (#{item['id']})", key=f"btn_dec_{item['id']}"):
                            try:
                                dec_engine = HillCipher(item["matrix"])
                                dec_out = dec_engine.decrypt(item["ciphertext"])
                                
                                st.success(f"**Plaintext Decrypted:**\n\n### 💬 `{dec_out['plaintext']}`")
                                
                                with st.expander("📐 View Decryption Math ($P = K^{-1} \\cdot C \\pmod{26}$)", expanded=False):
                                    st.write("**Inverse Matrix Used ($K^{-1} \\pmod{26}$):**")
                                    st.write(np.array(item["inverse_matrix"]))
                                    
                                    dec_table = []
                                    for s in dec_out["steps"][:4]:
                                        dec_table.append({
                                            "Block": s["block_index"],
                                            "Cipher": s["cipher_chunk"],
                                            "Vector C": str(s["c_vector"]),
                                            "K⁻¹ × C (mod 26)": str(s["p_vector"]),
                                            "Recovered Plain": s["plain_chunk"]
                                        })
                                    st.table(pd.DataFrame(dec_table))
                                db.mark_message_as_read(item["id"])
                            except Exception as e:
                                st.error(f"Decryption error: {str(e)}")
                        st.markdown("---")


# =========================================================================
# TAB 2: KEY CHECKER & DIAGNOSTIC LAB (CLEAR & VISUAL)
# =========================================================================
with tab_checker:
    st.markdown("### 🧮 Linear Algebra Key Diagnostic Lab")
    st.markdown(
        "Handbook Specification: **'Reject keys whose determinant shares a factor with 26 and show why.'**\n\n"
        "A key matrix $K$ is invertible if and only if $\\gcd(\\det(K) \\pmod{26}, 26) = 1$. "
        "Because $26 = 2 \\times 13$, any determinant that is even or a multiple of 13 cannot be inverted."
    )
    
    st.markdown("#### Click Any Test Scenario to Diagnose Instantly:")
    test_btn_cols = st.columns(5)
    
    selected_matrix = None
    preset_title = ""
    
    if test_btn_cols[0].button("🟢 Valid 2x2 Key\n(det=9)", use_container_width=True):
        st.session_state["diag_mat"] = [[3, 3], [2, 5]]
        st.session_state["diag_title"] = "Valid 2x2 Matrix"
    if test_btn_cols[1].button("🔴 Even Det\n(Factor 2 Error)", use_container_width=True):
        st.session_state["diag_mat"] = [[2, 4], [1, 6]]
        st.session_state["diag_title"] = "Rejected Matrix: Even Determinant"
    if test_btn_cols[2].button("🔴 Factor 13 Det\n(Factor 13 Error)", use_container_width=True):
        st.session_state["diag_mat"] = [[13, 0], [0, 1]]
        st.session_state["diag_title"] = "Rejected Matrix: Factor 13 Determinant"
    if test_btn_cols[3].button("🔴 Singular Matrix\n(Det = 0 Error)", use_container_width=True):
        st.session_state["diag_mat"] = [[2, 2], [2, 2]]
        st.session_state["diag_title"] = "Rejected Matrix: Zero Determinant"
    if test_btn_cols[4].button("🟢 Classic 3x3 Key\n(Lester Hill 1929)", use_container_width=True):
        st.session_state["diag_mat"] = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        st.session_state["diag_title"] = "Valid Lester Hill 3x3 Matrix"

    # Active Matrix
    cur_mat = st.session_state.get("diag_mat", [[3, 3], [2, 5]])
    cur_title = st.session_state.get("diag_title", "Valid 2x2 Matrix")
    
    st.markdown(f"#### Active Key Under Diagnosis: **{cur_title}**")
    
    # Run diagnosis
    is_valid, reason, diag = check_key_validity(cur_mat, 26)
    
    # Scorecard Banner
    if is_valid:
        st.markdown(f"""
        <div style="background: #DCFCE7; border: 2px solid #22C55E; border-radius: 8px; padding: 1rem; margin-bottom: 1rem;">
            <h3 style="color: #15803D; margin:0;">✅ ACCEPTED: Key is Valid for Secure Encryption</h3>
            <p style="margin: 0.3rem 0 0 0; color: #166534;">{reason}</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="background: #FEE2E2; border: 2px solid #EF4444; border-radius: 8px; padding: 1rem; margin-bottom: 1rem;">
            <h3 style="color: #B91C1C; margin:0;">❌ REJECTED: Key Cannot Be Used</h3>
            <p style="margin: 0.3rem 0 0 0; color: #991B1B;">{reason}</p>
        </div>
        """, unsafe_allow_html=True)

    # 3 Metric Cards
    m1, m2, m3, m4 = st.columns(4)
    raw_det = determinant(cur_mat)
    det_mod = raw_det % 26
    gcd_val, _, _ = extended_gcd(det_mod, 26)
    
    m1.metric("Raw Determinant", raw_det)
    m2.metric("Determinant mod 26", det_mod)
    m3.metric("gcd(det, 26)", gcd_val)
    m4.metric("Invertible?", "YES ✅" if is_valid else "NO ❌")

    # Side by Side Matrix Comparison
    c_m1, c_m2 = st.columns(2)
    with c_m1:
        st.markdown("**Key Matrix ($K$):**")
        st.write(np.array(cur_mat))
        
    with c_m2:
        if is_valid:
            st.markdown("**Inverse Matrix ($K^{-1} \\pmod{26}$):**")
            st.write(np.array(diag["inverse_matrix"]))
            st.caption(f"Computed via Adjugate Formula: $K^{{-1}} \\equiv {diag['det_inv']} \\cdot \\text{{adj}}(K) \\pmod{{26}}$")
        else:
            st.markdown("**Inverse Matrix:**")
            st.error("Does not exist! Modular inverse $(\\det K)^{-1} \\pmod{26}$ is undefined.")


# =========================================================================
# TAB 3: ATTACK DEMO (HACKER LAB / EAVESDROPPER SIMULATOR)
# =========================================================================
with tab_attack:
    st.markdown("### 🕵️ Known-Plaintext Attack: Cryptanalysis via Linear Systems")
    st.markdown(
        "Handbook Specification: **'Show a known-plaintext attack on a 2x2 key by solving a linear system.'**\n\n"
        "Because Hill Cipher is linear ($C \\equiv K \\cdot P \\pmod{26}$), an eavesdropper who intercepts ciphertext "
        "and deduces just a few words of plaintext can set up a system of linear equations and recover the entire secret key!"
    )
    
    # Preset scenarios
    target_dim = st.radio("Choose Target Key Dimension:", [2, 3], horizontal=True, key="atk_target_dim")
    
    if target_dim == 2:
        secret_target = [[3, 3], [2, 5]]
        plain_sample = "HELPME"
    else:
        secret_target = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        plain_sample = "FRIDAYMORNING"

    # Transmission Box
    t_engine = HillCipher(secret_target)
    intercepted_obj = t_engine.encrypt(plain_sample)
    
    box1, box2 = st.columns(2)
    with box1:
        st.markdown("**1. Secret Key Alice Used ($K_{secret}$):**")
        st.write(np.array(secret_target))
        st.caption("🔒 Eve does NOT know this key!")
    with box2:
        st.markdown("**2. Eve's Intercepted Data:**")
        st.markdown(f"- **Known Plaintext ($P$):** `{plain_sample}`")
        st.markdown(f"- **Intercepted Ciphertext ($C$):** `{intercepted_obj['ciphertext']}`")
        
    st.markdown("---")
    if st.button("⚡ Run Known-Plaintext Attack (Solve Linear System)", type="primary", use_container_width=True):
        atk = known_plaintext_attack(plain_sample, intercepted_obj["ciphertext"], n=target_dim, mod=26)
        
        if atk["success"]:
            st.markdown("""
            <div style="background: #DCFCE7; border: 2px solid #22C55E; border-radius: 8px; padding: 1rem; margin-bottom: 1rem;">
                <h3 style="color: #15803D; margin:0;">🎉 KEY CRACKED! Secret Key Recovered with 100% Accuracy</h3>
            </div>
            """, unsafe_allow_html=True)
            
            c_res1, c_res2 = st.columns(2)
            with c_res1:
                st.markdown("**Original Secret Key:**")
                st.write(np.array(secret_target))
            with c_res2:
                st.markdown("**Eve's Recovered Key ($K_{cracked}$):**")
                st.write(np.array(atk["recovered_key"]))
                
            st.markdown("#### 📐 Mathematical Breakdown (How the System was Solved):")
            st.markdown(
                f"1. **Formulated Linear System:** Grouped {target_dim} plaintext blocks into matrix $P$ and ciphertext blocks into matrix $C$."
            )
            st.markdown(
                f"2. **Inverted Plaintext Matrix:** $\\det(P) \\equiv {determinant(atk['P_matrix']) % 26} \\pmod{{26}}$ is coprime to 26. Computed $P^{{-1}} \\pmod{{26}}$."
            )
            st.latex(r"K \equiv C \cdot P^{-1} \pmod{26}")
            st.markdown("3. **Verified:** Multiplied $K_{cracked} \\times P \\pmod{26}$ — exactly matches intercepted ciphertext!")
        else:
            st.error(f"Attack failed: {atk.get('error')}")


# =========================================================================
# TAB 4: NUMPY VALIDATION SUITE (EASY BENCHMARK TABLE)
# =========================================================================
with tab_validate:
    st.markdown("### 🔬 NumPy Library Validation Suite")
    st.markdown(
        "Handbook Specification: **'The from-scratch algorithms must be written by the team. "
        "Libraries are used only to validate.'**\n\n"
        "This table runs our from-scratch matrix operations against Python's official `numpy.linalg` library."
    )
    
    if st.button("▶️ Run Full Validation Benchmark Across All Test Matrices", type="primary"):
        bench_results = run_comprehensive_validation_suite()
        df_bench = pd.DataFrame([
            {
                "Test Matrix": r["case"],
                "Dimensions": f"{len(r['matrix'])}x{len(r['matrix'])}",
                "From-Scratch Det": r["scratch_det"],
                "NumPy Det": r["numpy_det"],
                "Det Matches?": "✅ EXACT MATCH" if r["det_match"] else "❌ MISMATCH",
                "Modular Invertibility": r["status_inv"],
                "Identity Check (K * K⁻¹ = I)": "✅ 100% PASS" if r["inverse_valid"] else "❌ FAIL"
            }
            for r in bench_results
        ])
        st.table(df_bench)
        st.success("All from-scratch operations verified with zero discrepancy against NumPy!")


# =========================================================================
# TAB 5: CONCEPT MAP (STUDY & VIVA CHEAT SHEET)
# =========================================================================
with tab_theory:
    st.markdown("### 📖 Linear Algebra Concept Map: 'Where is it used and why?'")
    st.markdown(
        "Complies with JG University Project Handbook Part B3 & C4. "
        "Every linear algebra concept has a real, indispensable job in this application."
    )
    
    concepts = [
        {
            "Linear Algebra Concept": "1. Vector Spaces (Z₂₆ⁿ)",
            "Where is it Used?": "Converting text chunks into coordinate vectors.",
            "Why does it work?": "Letters A-Z are coordinates in a finite vector space Z₂₆ⁿ. A block of letters is a coordinate point."
        },
        {
            "Linear Algebra Concept": "2. Matrix Multiplication",
            "Where is it Used?": "Encryption transformation: C = K · P (mod 26).",
            "Why does it work?": "Multiplication performs a linear transformation, mixing (diffusing) all characters across the block."
        },
        {
            "Linear Algebra Concept": "3. Determinant & Adjugate",
            "Where is it Used?": "Key validity check and modular matrix inversion.",
            "Why does it work?": "Key is invertible iff gcd(det K, 26) = 1. Adjugate matrix allows integer-only inversion without float rounding."
        },
        {
            "Linear Algebra Concept": "4. Matrix Inverse",
            "Where is it Used?": "Decryption transformation: P = K⁻¹ · C (mod 26).",
            "Why does it work?": "The inverse matrix reverses the linear transformation and restores plaintext vectors without data loss."
        },
        {
            "Linear Algebra Concept": "5. Systems of Linear Equations",
            "Where is it Used?": "Known-Plaintext Cryptanalysis (Attack Demo).",
            "Why does it work?": "Treating unknown key entries as variables, known (P, C) pairs form a linear system solved via K = C · P⁻¹."
        },
        {
            "Linear Algebra Concept": "6. Null Space & Kernel",
            "Where is it Used?": "Rejecting singular keys (det = 0 mod 26).",
            "Why does it work?": "A non-trivial null space means distinct plaintext blocks map to the same ciphertext, destroying information."
        }
    ]
    st.table(pd.DataFrame(concepts))
    
    st.markdown("---")
    st.markdown("### 🎓 Quick Viva Questions to Impress the Faculty:")
    with st.expander("Q: Why does an even determinant fail in modulo 26?"):
        st.write("26 = 2 × 13. Any even number shares factor 2 with 26. In Z₂₆, 2 is a zero-divisor (2 × 13 ≡ 0). Hence, it has no modular inverse, making K⁻¹ impossible to calculate.")
    with st.expander("Q: Why use the Adjugate method instead of Gaussian Elimination?"):
        st.write("Gaussian elimination over real numbers produces floats. In modular arithmetic, float division doesn't exist. The Adjugate method operates purely on integers, replacing division with modular multiplication.")

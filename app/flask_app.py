"""
CipherMatrix – Flask Backend
Hill Cipher Secure Messenger | School of Engineering, JG University (BTech CSE)
Replaces Streamlit with a full custom Flask + HTML/CSS/JS web application.
"""
import sys, os, json
from flask import Flask, render_template, request, jsonify, session

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from math_engine.core_matrix import (
    check_key_validity, generate_valid_key, determinant, extended_gcd,
)
from math_engine.hill_cipher import HillCipher
from math_engine.linear_systems import known_plaintext_attack
from math_engine.validation import run_comprehensive_validation_suite
from ds.text_processor import TextProcessor
from db.database import Database

# ── App Setup ─────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = "ciphermatrix-jgu-linear-algebra-2024"

db        = Database()
processor = TextProcessor()

# ── JSON Serialization Helper ─────────────────────────────────────────────────
def safe_json(obj):
    """Recursively convert non-serializable types (e.g. numpy int) to Python native."""
    if isinstance(obj, dict):
        return {k: safe_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [safe_json(i) for i in obj]
    try:
        return int(obj)
    except (TypeError, ValueError):
        pass
    try:
        return float(obj)
    except (TypeError, ValueError):
        pass
    return obj


def _get_valid_session_user():
    """Return the current session user if still valid in DB, else default to harsh."""
    user = session.get("user")
    if user and user.get("id"):
        db_user = db.get_user_by_id(user["id"])
        if db_user and db_user.get("username") == user.get("username"):
            return user
    u = db.authenticate_user("harsh", "harsh123")
    session["user"] = safe_json(u)
    return session["user"]


# ── Page Route ───────────────────────────────────────────────────────────────
@app.route("/")
def index():
    _get_valid_session_user()
    return render_template("index.html")


# ── Auth / User APIs ──────────────────────────────────────────────────────────
@app.route("/api/current-user")
def current_user_api():
    return jsonify(safe_json(_get_valid_session_user()))


@app.route("/api/switch-user", methods=["POST"])
def switch_user():
    data = request.get_json()
    uname = data.get("username", "harsh")
    pw_map = {"harsh": "harsh123", "archit": "archit123",
              "meet": "meet123", "minhal": "minhal123"}
    pw = pw_map.get(uname)
    if not pw:
        return jsonify({"success": False, "error": "Unknown user"}), 400
    user = db.authenticate_user(uname, pw)
    if not user:
        return jsonify({"success": False, "error": "Auth failed"}), 401
    session["user"] = safe_json(user)
    return jsonify({"success": True, "user": safe_json(user)})


@app.route("/api/register", methods=["POST"])
def register_user_api():
    data      = request.get_json() or {}
    username  = (data.get("username") or "").strip().lower()
    password  = data.get("password") or ""
    full_name = (data.get("full_name") or "").strip() or username.capitalize()

    if not username or not password:
        return jsonify({"success": False, "error": "Username and password are required."}), 400

    ok, msg, uid = db.register_user(username, password, full_name)
    if not ok:
        return jsonify({"success": False, "error": msg}), 400

    user = db.authenticate_user(username, password)
    session["user"] = safe_json(user)
    return jsonify({"success": True, "message": msg, "user": safe_json(user)})


@app.route("/api/login", methods=["POST"])
def login_user_api():
    data     = request.get_json() or {}
    username = (data.get("username") or "").strip().lower()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"success": False, "error": "Username and password are required."}), 400

    user = db.authenticate_user(username, password)
    if not user:
        return jsonify({"success": False, "error": "Invalid username or password."}), 401

    session["user"] = safe_json(user)
    return jsonify({"success": True, "user": safe_json(user)})


@app.route("/api/users")
def all_users():
    users = db.get_all_users()
    return jsonify(safe_json(users))


# ── Key APIs ──────────────────────────────────────────────────────────────────
@app.route("/api/check-key", methods=["POST"])
def check_key():
    data   = request.get_json()
    matrix = data.get("matrix")
    if not matrix:
        return jsonify({"error": "No matrix provided"}), 400
    is_valid, reason, diag = check_key_validity(matrix, 26)
    return jsonify(safe_json({
        "is_valid":       is_valid,
        "reason":         reason,
        "det_raw":        diag.get("det_raw"),
        "det_mod":        diag.get("det_mod"),
        "det_inv":        diag.get("det_inv"),
        "inverse_matrix": diag.get("inverse_matrix"),
    }))


@app.route("/api/generate-key", methods=["POST"])
def generate_key():
    data = request.get_json()
    dim  = int(data.get("dimension", 2))
    key  = generate_valid_key(dim, 26)
    return jsonify({"matrix": safe_json(key)})


# ── Messaging APIs ────────────────────────────────────────────────────────────
@app.route("/api/encrypt", methods=["POST"])
def encrypt_msg():
    user = _get_valid_session_user()
    if not user:
        return jsonify({"error": "Not authenticated"}), 401

    data         = request.get_json()
    matrix       = data.get("key_matrix")
    key_title    = data.get("key_title", "Custom Key")
    recipient_id = data.get("recipient_id")
    message      = data.get("message", "")

    is_valid, reason, diag = check_key_validity(matrix, 26)
    if not is_valid:
        return jsonify({"error": f"Invalid key: {reason}"}), 400

    k_id = db.save_key(
        user_id=user["id"],
        key_name=key_title,
        dimension=len(matrix),
        matrix=matrix,
        inverse_matrix=diag["inverse_matrix"],
        determinant=diag["det_raw"],
        det_mod26=diag["det_mod"],
    )
    cipher  = HillCipher(matrix)
    enc     = cipher.encrypt(message)

    db.send_message(
        sender_id=user["id"],
        receiver_id=recipient_id,
        key_id=k_id,
        ciphertext=enc["ciphertext"],
        pad_count=enc["pad_count"],
    )

    steps = [
        {
            "block_index":       s["block_index"],
            "plain_chunk":       s["plain_chunk"],
            "p_vector":          s["p_vector"],
            "raw_multiplication":s["raw_multiplication"],
            "c_vector":          s["c_vector"],
            "cipher_chunk":      s["cipher_chunk"],
        }
        for s in enc["steps"][:5]
    ]

    return jsonify(safe_json({
        "success":          True,
        "ciphertext":       enc["ciphertext"],
        "padded_plaintext": enc["padded_plaintext"],
        "pad_count":        enc["pad_count"],
        "total_blocks":     len(enc["steps"]),
        "steps":            steps,
    }))


@app.route("/api/inbox")
def inbox():
    user = _get_valid_session_user()
    if not user:
        return jsonify([])
    messages = db.get_inbox_messages(user["id"])
    return jsonify(safe_json(messages))


@app.route("/api/decrypt", methods=["POST"])
def decrypt_msg():
    data       = request.get_json()
    matrix     = data.get("matrix")
    ciphertext = data.get("ciphertext")
    msg_id     = data.get("msg_id")
    pad_count  = int(data.get("pad_count", 0) or 0)

    cipher = HillCipher(matrix)
    dec    = cipher.decrypt(ciphertext)

    raw_plaintext = dec["plaintext"]
    if pad_count > 0 and len(raw_plaintext) >= pad_count:
        unpadded_plaintext = raw_plaintext[:-pad_count]
    else:
        unpadded_plaintext = raw_plaintext

    if msg_id:
        db.mark_message_as_read(msg_id)

    steps = [
        {
            "block_index": s["block_index"],
            "cipher_chunk":s["cipher_chunk"],
            "c_vector":    s["c_vector"],
            "p_vector":    s["p_vector"],
            "plain_chunk": s["plain_chunk"],
        }
        for s in dec["steps"][:4]
    ]

    return jsonify(safe_json({
        "success": True,
        "plaintext": raw_plaintext,
        "unpadded_plaintext": unpadded_plaintext,
        "pad_count": pad_count,
        "steps": steps,
    }))


# ── Cryptanalysis API ─────────────────────────────────────────────────────────
@app.route("/api/kpa", methods=["POST"])
def kpa():
    data = request.get_json()
    dim  = int(data.get("dimension", 2))

    if dim == 2:
        secret  = [[3, 3], [2, 5]]
        plain   = "HELPME"
    else:
        secret  = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        plain   = "FRIDAYMORNING"

    cipher  = HillCipher(secret)
    enc     = cipher.encrypt(plain)
    result  = known_plaintext_attack(plain, enc["ciphertext"], n=dim, mod=26)

    det_P = 0
    if result.get("P_matrix"):
        det_P = int(determinant(result["P_matrix"]) % 26)

    return jsonify(safe_json({
        "success":        result["success"],
        "target_secret":  secret,
        "plain_intercept":plain,
        "ciphertext":     enc["ciphertext"],
        "recovered_key":  result.get("recovered_key"),
        "P_matrix":       result.get("P_matrix"),
        "C_matrix":       result.get("C_matrix"),
        "det_P":          det_P,
        "error":          result.get("error"),
    }))


# ── Validation API ────────────────────────────────────────────────────────────
@app.route("/api/validate")
def validate():
    bench = run_comprehensive_validation_suite()
    rows  = [
        {
            "case":         r["case"],
            "dim":          len(r["matrix"]),
            "scratch_det":  r["scratch_det"],
            "numpy_det":    r["numpy_det"],
            "det_match":    r["det_match"],
            "status_inv":   r["status_inv"],
            "inverse_valid":r["inverse_valid"],
        }
        for r in bench
    ]
    return jsonify(safe_json(rows))


# ── Entry Point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n  🛡️  CipherMatrix – Flask Server")
    print("  Open in browser → http://127.0.0.1:5000\n")
    app.run(debug=True, host="127.0.0.1", port=5000)

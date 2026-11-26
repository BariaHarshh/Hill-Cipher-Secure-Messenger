# 🔐 Hill Cipher Secure Messenger
### **Linear Algebra University Project | BTech CSE**
**School of Engineering, JG University**

An end-to-end secure messaging application built from first principles of **Linear Algebra** (matrices, determinants, modular inverses, linear transformations, and systems of linear equations), integrated with **SQLite DBMS**, **DSA (Custom Hash Map)**, and a **Flask + HTML/CSS/JS Web UI**.

---

## 🌟 Key Features & Handbook Compliance

| Handbook Requirement | Implementation Details | Status |
|---|---|---|
| **From-Scratch Core Math** | Matrix multiplication, determinant, cofactor, adjugate, and modular inverse implemented without `numpy.linalg` in `math_engine/core_matrix.py`. | ✅ Complete |
| **Key Validity Checker** | Rejects keys whose determinant shares common factors (2 or 13) with 26; outputs detailed mathematical diagnosis. | ✅ Complete |
| **SQLite Database** | Stores `users`, `keys` (with linear algebra metadata), and `messages` (**CIPHERTEXT ONLY**). | ✅ Complete |
| **DSA Integration** | Custom Hash Map (`ds/hash_map.py`) with separate chaining for bidirectional $A \leftrightarrow 0 \dots Z \leftrightarrow 25$ mapping. | ✅ Complete |
| **200+ Char Message Demo** | Demonstrated in test suite and 1-click button in UI with full block-by-block linear transformation trace. | ✅ Complete |
| **Known-Plaintext Attack (KPA)** | Recovers $2 \times 2$ (and $3 \times 3$) keys by solving linear systems $K \equiv C \cdot P^{-1} \pmod{26}$. | ✅ Complete |
| **Library Validation** | All from-scratch functions benchmarked against `numpy.linalg` (`np.matmul`, `np.linalg.det`, etc.). | ✅ Complete |
| **Comprehensive Tests** | 28 automated tests covering normal cases, edge cases, and library comparisons (`pytest`). | ✅ Complete |

---

## 📂 Repository Structure

```
Hill Cipher Secure Messenger/
│
├── README.md                      # Project documentation and quickstart guide
│
├── math_engine/                   # Pure from-scratch Linear Algebra algorithms
│   ├── __init__.py
│   ├── core_matrix.py             # Matrices, determinant, adjugate, modular inverse, key check
│   ├── hill_cipher.py             # HillCipher class (encryption, decryption, trace)
│   ├── linear_systems.py          # Known-plaintext attack & linear system solver
│   └── validation.py              # Benchmarking against numpy.linalg
│
├── db/                            # Database Management System (DBMS)
│   ├── __init__.py
│   ├── schema.sql                 # SQLite relational schema (users, keys, messages)
│   ├── database.py                # Database DAO with secure PBKDF2 password hashing
│   ├── seed.py                    # Seed script populating users, keys, and encrypted messages
│   └── messenger.db               # SQLite database file (generated automatically)
│
├── ds/                            # Data Structures & Algorithms (DSA)
│   ├── __init__.py
│   ├── hash_map.py                # Custom Hash Map with separate chaining
│   └── text_processor.py          # String sanitization, 'X'-padding, and vector chunking
│
├── app/                           # Web Application UI (Flask + HTML/CSS/JS)
│   ├── __init__.py
│   ├── flask_app.py               # Flask REST API & server entry point
│   ├── main.py                    # Legacy Streamlit interface (preserved)
│   ├── templates/
│   │   └── index.html             # Single-page 5-tab interface
│   └── static/
│       ├── css/style.css          # Light cream theme stylesheet
│       └── js/app.js              # Interactive frontend logic
│
├── screenshots/                   # Application UI screenshots
│
├── tests/                         # Unit tests & verification
│   ├── test_math_engine.py        # Core matrix & validity tests
│   ├── test_hill_cipher.py        # 2x2, 3x3, 4x4 & 200-char message tests
│   ├── test_known_plaintext_attack.py # KPA linear system tests
│   └── test_db_and_ds.py          # Hash map & SQLite tests
│
└── report/                        # University Project Report
    ├── FINAL_PROJECT_REPORT.md    # 8-section formal project report (Markdown)
    └── FINAL_PROJECT_REPORT.pdf   # Exported PDF report for submission
```

---

## 🚀 Quickstart & Setup Guide

### 1. Prerequisites
- Python 3.10+ (tested on Python 3.14)
- Dependencies: `numpy`, `flask`, `pytest`, `pandas`

### 2. Installation
Open your terminal in the project directory:
```bash
pip install numpy flask pytest pandas
```

### 3. Initialize & Seed Database
Run the seed script to create initial accounts (`harsh`, `archit`, `meet`, `minhal`), valid key matrices, and sample encrypted messages:
```bash
python db/seed.py
```

### 4. Run the Automated Test Suite
Verify that all 28 tests pass:
```bash
python -m pytest tests/ -v
```

### 5. Launch the Web Application
Start the Flask web server:
```bash
python app/flask_app.py
```
Then open your browser at `http://127.0.0.1:5000`.

---

## 📸 Screenshots

### Secure Messenger (Encryption, Ciphertext-Only Storage & Decryption)
![CipherMatrix Messenger](screenshots/messenger.png)

---

## 🖥️ Application Walkthrough

### 💬 Tab 1: Secure Messenger
- **Login / Register:** Quick 1-click persona switching (`Harsh`, `Archit`, `Meet`, `Minhal`) plus a **Login / Register** modal for creating new accounts.
- **Compose & Encrypt:** Select recipient, choose key dimension ($2 \times 2, 3 \times 3, 4 \times 4$) or generate a valid key, insert sample 200-character message, and view live block-by-block vector multiplication $C_i \equiv K \cdot P_i \pmod{26}$.
- **Inbox & Decryption:** Inspect received messages. Notice that the database stores **CIPHERTEXT ONLY**. Click "Decrypt" to invoke $K^{-1} \pmod{26}$ and view mathematical trace.

### 🧮 Tab 2: Key Checker & Diagnostic Lab
- Test any matrix or select built-in edge cases:
  - Valid keys: displays modular determinant, adjugate, and modular inverse $K^{-1}$.
  - Rejected keys: clearly explains why the key is rejected (e.g. "Determinant is even (shares factor 2 with 26)", "Determinant is a multiple of 13", or "Determinant is 0 mod 26").

### 🕵️ Tab 3: Cryptanalysis (Known-Plaintext Attack)
- Demonstrates how solving systems of linear equations recovers secret keys:
  $$C \equiv K \cdot P \pmod{26} \implies K \equiv C \cdot P^{-1} \pmod{26}$$
- Selects linearly independent plaintext blocks, inverts $P \pmod{26}$, solves for $K$, and confirms a 100% verified match.

### 🔬 Tab 4: NumPy Validation Suite
- Real-time comparison table proving zero discrepancy between our from-scratch algorithms and `numpy.linalg`.

### 📖 Tab 5: Linear Algebra Concept Map
- Complete matrix mapping linking mathematical theory (vector spaces, null spaces, linear transformations, determinants, inverses) to exact engineering functions in this system.

---

## 📐 Mathematical Formulation Summary

1. **Vector Space:** Plaintext message blocks form vectors $\mathbf{p} \in \mathbb{Z}_{26}^n$.
2. **Encryption Transformation:** $\mathbf{c} \equiv K \cdot \mathbf{p} \pmod{26}$.
3. **Decryption Transformation:** $\mathbf{p} \equiv K^{-1} \cdot \mathbf{c} \pmod{26}$.
4. **Invertibility Criterion:** $\gcd(\det(K) \pmod{26}, 26) = 1$.
5. **Adjugate Inversion:** $K^{-1} \equiv (\det K)^{-1} \cdot \text{adj}(K) \pmod{26}$.
6. **Known-Plaintext Attack:** $K \equiv C \cdot P^{-1} \pmod{26}$.

---

## 👥 Team Roles (JG University Handbook Part B4)

- **Harsh (Math Lead):** From-scratch linear algebra algorithms, cofactor expansions, modular inverses, and library validation.
- **Archit (Data Lead):** SQLite schema, DAO implementation, ciphertext-only enforcement, and seed scripts.
- **Meet (Systems Lead):** Custom Hash Map data structure, text processing/padding, and Flask user interface.
- **Minhal (Documentation & QA Lead):** Test suite design, Known-Plaintext Attack module, and final project report.
#   H i l l - C i p h e r - S e c u r e - M e s s e n g e r  
 
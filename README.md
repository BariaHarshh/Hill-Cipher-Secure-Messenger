# 🔐 CipherMatrix — Hill Cipher Secure Messenger

**Linear Algebra University Project | BTech CSE**  
*School of Engineering, JG University*

An end-to-end secure messaging application built from first principles of **Linear Algebra** (matrices, determinants, modular inverses, linear transformations, and systems of linear equations), integrated with **SQLite DBMS**, **DSA (Custom Hash Map)**, and a **Flask + HTML/CSS/JS Web UI**.

---

## 🌟 Key Features & Handbook Compliance

| Handbook Requirement | Implementation Details | Status |
|---|---|---|
| **From-Scratch Core Math** | Matrix multiplication, determinant, cofactor, adjugate, and modular inverse implemented without `numpy.linalg` in `math_engine/core_matrix.py`. | ✅ Complete |
| **Key Validity Checker** | Rejects keys whose determinant shares common factors (`2` or `13`) with `26`; outputs detailed mathematical diagnosis. | ✅ Complete |
| **SQLite Database** | Stores `users`, `keys` (with linear algebra metadata), and `messages` (**CIPHERTEXT ONLY**). | ✅ Complete |
| **DSA Integration** | Custom Hash Map (`ds/hash_map.py`) with separate chaining for bidirectional $A \leftrightarrow 0 \dots Z \leftrightarrow 25$ mapping. | ✅ Complete |
| **200+ Char Message Demo** | Demonstrated in test suite and 1-click button in UI with full block-by-block linear transformation trace. | ✅ Complete |
| **Known-Plaintext Attack (KPA)** | Recovers $2 \times 2$ and $3 \times 3$ keys by solving linear systems $K \equiv C \cdot P^{-1} \pmod{26}$. | ✅ Complete |
| **Library Validation** | All from-scratch functions benchmarked against `numpy.linalg` (`np.matmul`, `np.linalg.det`, etc.). | ✅ Complete |
| **Comprehensive Tests** | 28 automated tests covering normal cases, edge cases, and library comparisons (`pytest`). | ✅ Complete |

---

## 📂 Repository Structure

```text
Hill Cipher Secure Messenger/
├── README.md                              # Project documentation & quickstart guide
├── math_engine/                           # Pure from-scratch Linear Algebra algorithms
│   ├── __init__.py
│   ├── core_matrix.py                     # Matrices, determinant, adjugate, mod inverse, key check
│   ├── hill_cipher.py                     # HillCipher class (encryption, decryption, trace)
│   ├── linear_systems.py                  # Known-plaintext attack & linear system solver
│   └── validation.py                      # Benchmarking against numpy.linalg
├── db/                                    # Database Management System (DBMS)
│   ├── __init__.py
│   ├── schema.sql                         # SQLite relational schema (users, keys, messages)
│   ├── database.py                        # Database DAO with PBKDF2 password hashing
│   ├── seed.py                            # Seed script (users, keys, encrypted messages)
│   └── messenger.db                       # SQLite database file
├── ds/                                    # Data Structures & Algorithms (DSA)
│   ├── __init__.py
│   ├── hash_map.py                        # Custom Hash Map with separate chaining
│   └── text_processor.py                  # Sanitization, 'X'-padding, and vector chunking
├── app/                                   # Web Application UI (Flask + HTML/CSS/JS)
│   ├── __init__.py
│   ├── flask_app.py                       # Flask REST API & server entry point
│   ├── main.py                            # Legacy Streamlit interface
│   ├── templates/
│   │   └── index.html                     # Single-page 5-tab interface
│   └── static/
│       ├── css/style.css                  # Light cream theme stylesheet
│       └── js/app.js                      # Interactive frontend logic
├── tests/                                 # Unit tests & verification
│   ├── test_math_engine.py                # Core matrix & validity tests
│   ├── test_hill_cipher.py                # 2x2, 3x3, 4x4 & 200-char message tests
│   ├── test_known_plaintext_attack.py     # KPA linear system tests
│   └── test_db_and_ds.py                  # Hash map & SQLite tests
└── report/                                # University Project Report
    ├── FINAL_PROJECT_REPORT.md            # Formal 8-section project report (Markdown)
    └── FINAL_PROJECT_REPORT.pdf           # Exported PDF report for submission
```

---

## 🚀 Quickstart & Setup Guide

### 1. Prerequisites
- Python 3.10+ (tested on Python 3.14)
- Dependencies: `numpy`, `flask`, `pytest`, `pandas`

### 2. Installation
```bash
pip install numpy flask pytest pandas
```

### 3. Initialize & Seed Database
Creates the initial accounts (`harsh`, `archit`, `meet`, `minhal`), valid key matrices, and sample encrypted messages:
```bash
python db/seed.py
```

### 4. Run the Automated Test Suite
```bash
python -m pytest tests/ -v
```

### 5. Launch the Web Application
```bash
python app/flask_app.py
```
Open your browser at `http://127.0.0.1:5000`.

---

## 🖥️ Application Walkthrough

### 💬 Tab 1: Secure Messenger
- **Login / Register & Persona Switching:** Quick 1-click switching (`Harsh`, `Archit`, `Meet`, `Minhal`) plus a **Login / Register** modal for creating new accounts.
- **Compose & Encrypt:** Select recipient, choose key dimension ($2 \times 2$, $3 \times 3$, $4 \times 4$) or generate a valid key, load the 200-character sample, and inspect the block-by-block transformation $C_i \equiv K \cdot P_i \pmod{26}$.
- **Inbox & Decryption:** Received messages are stored in SQLite as **CIPHERTEXT ONLY**. Clicking **Decrypt** computes $K^{-1} \cdot C_i \pmod{26}$ and strips padding.

### 🧮 Tab 2: Key Diagnostic Lab
- Tests valid keys and built-in invalid edge cases:
  - Even determinant (shares factor `2` with `26`)
  - Multiple of `13` (shares factor `13` with `26`)
  - Singular matrix ($\det(K) \equiv 0 \pmod{26}$)

### 🕵️ Tab 3: Cryptanalysis (Known-Plaintext Attack)
- Recovers the secret key matrix by solving the linear congruence system:

$$C \equiv K \cdot P \pmod{26} \implies K \equiv C \cdot P^{-1} \pmod{26}$$

### 🔬 Tab 4: NumPy Validation Suite
- Compares from-scratch determinants, matrix products, and modular inverses against `numpy.linalg` with zero discrepancy.

### 📖 Tab 5: Linear Algebra Concept Map
- Maps every Linear Algebra concept (vector spaces, matrix multiplication, determinants, adjugate inverses, linear systems, null space) to its exact engineering role, with viva Q&A.

---

## 📐 Mathematical Formulation Summary

1. **Vector Space:** Plaintext message blocks form vectors $\mathbf{p} \in \mathbb{Z}_{26}^n$.
2. **Encryption:** $\mathbf{c} \equiv K \cdot \mathbf{p} \pmod{26}$.
3. **Decryption:** $\mathbf{p} \equiv K^{-1} \cdot \mathbf{c} \pmod{26}$.
4. **Invertibility Criterion:** $\gcd(\det(K) \bmod 26,\; 26) = 1$.
5. **Adjugate Inversion:** $K^{-1} \equiv (\det K)^{-1} \cdot \operatorname{adj}(K) \pmod{26}$.
6. **Known-Plaintext Attack:** $K \equiv C \cdot P^{-1} \pmod{26}$.

---

## 👥 Team Roles (JG University Handbook Part B4)

| Role | Member | Responsibilities |
|---|---|---|
| **Math Lead** | Harsh | From-scratch linear algebra algorithms, cofactor expansions, modular inverses, and library validation. |
| **Data Lead** | Archit | SQLite schema, DAO implementation, ciphertext-only enforcement, and seed scripts. |
| **Systems Lead** | Meet | Custom Hash Map data structure, text processing/padding, and Flask web UI. |
| **Documentation & QA Lead** | Minhal | Test suite design, Known-Plaintext Attack module, and final project report. |

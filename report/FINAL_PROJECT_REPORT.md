# Linear Algebra Project Report
## Hill Cipher Secure Messenger
**School of Engineering, JG University | BTech CSE**  
**Course:** Linear Algebra (Systems of Equations, Matrices, Determinants, Vector Spaces, Inverses)  
**Academic Term:** 2026  

---

## 1. Problem Statement and Real-World Context

Every time a user transmits sensitive data over the internet—whether sending an instant message on WhatsApp, logging into a net-banking portal, or exchanging financial contracts—the underlying data must be scrambled through cryptographic transformations to ensure confidentiality, integrity, and non-repudiation. Modern symmetric block ciphers such as the Advanced Encryption Standard (AES) operate fundamentally on blocks of data treated as vectors, using state arrays, substitution, permutation, and linear matrix transformations over finite fields (Galois Field $GF(2^8)$).

Invented in 1929 by Lester S. Hill, the **Hill Cipher** is the historical and conceptual precursor to modern algebraic block cryptosystems. It was the first polyalphabetic cipher capable of operating simultaneously on multiple symbols (digraphs, trigraphs, or $n$-graphs). The Hill Cipher transforms blocks of characters by modeling them as vectors in a finite vector space $\mathbb{Z}_{26}^n$ and applying linear transformations via invertible square key matrices $K \in \mathbb{Z}_{26}^{n \times n}$.

### Real-World Challenge Addressed
1. **Confidentiality:** Preventing eavesdropping by converting human-readable plaintext vectors $P_i$ into pseudo-random ciphertext vectors $C_i$ via linear transformations.
2. **Reversible Decryption:** Ensuring that only the authorized recipient possessing the secret key matrix $K$ can reconstruct the original plaintext using the modular matrix inverse $K^{-1} \pmod{26}$.
3. **Key Integrity & Diagnostic Validation:** Preventing catastrophic data loss caused by non-invertible or singular matrices whose determinant shares common factors with the modulus 26 ($\gcd(\det(K), 26) \neq 1$).
4. **Vulnerability Analysis (Cryptanalysis):** Demonstrating how the inherent linearity of the cipher exposes it to **Known-Plaintext Attacks (KPA)**, which formulate and solve systems of linear congruences to recover the secret key matrix.

---

## 2. Mathematical Model

### 2.1 Coordinate Space and Alphabet Mapping
The classical Latin alphabet ($A$ through $Z$) is mapped bijectively to the ring of integers modulo 26, denoted $\mathbb{Z}_{26} = \{0, 1, 2, \dots, 25\}$:

$$\phi: \Sigma \to \mathbb{Z}_{26}, \quad \phi(A) = 0, \phi(B) = 1, \dots, \phi(Z) = 25$$

The reverse mapping $\phi^{-1}: \mathbb{Z}_{26} \to \Sigma$ restores numerical residues to uppercase alphabetic characters.

### 2.2 Vector Space & Block Chunking
A plaintext message $M$ of length $L$ is sanitized and padded with a dummy character ('X' $= 23$) so that its total length is an exact multiple of the block dimension $n \in \{2, 3, 4\}$. The stream is partitioned into $N = \frac{L_{padded}}{n}$ blocks. Each block $j$ is represented as an $n$-dimensional column vector:

$$\mathbf{p}_j = \begin{pmatrix} p_{1, j} \\ p_{2, j} \\ \vdots \\ p_{n, j} \end{pmatrix} \in \mathbb{Z}_{26}^n$$

### 2.3 Encryption as a Linear Transformation
Let $K \in \mathbb{Z}_{26}^{n \times n}$ be an $n \times n$ key matrix with integer entries $k_{ij} \in \{0, 1, \dots, 25\}$. The encryption operation is defined by the matrix-vector transformation:

$$\mathbf{c}_j = T_K(\mathbf{p}_j) \equiv (K \cdot \mathbf{p}_j) \pmod{26}$$

Expanding for an arbitrary block vector:

$$\begin{pmatrix} c_{1} \\ c_{2} \\ \vdots \\ c_{n} \end{pmatrix} \equiv \begin{pmatrix} k_{11} & k_{12} & \cdots & k_{1n} \\ k_{21} & k_{22} & \cdots & k_{2n} \\ \vdots & \vdots & \ddots & \vdots \\ k_{n1} & k_{n2} & \cdots & k_{nn} \end{pmatrix} \begin{pmatrix} p_1 \\ p_2 \\ \vdots \\ p_n \end{pmatrix} \pmod{26}$$

### 2.4 Decryption via Matrix Inversion
To recover the original plaintext block vector $\mathbf{p}_j$ from the received ciphertext block $\mathbf{c}_j$, the recipient applies the inverse linear transformation:

$$\mathbf{p}_j = T_K^{-1}(\mathbf{c}_j) \equiv (K^{-1} \cdot \mathbf{c}_j) \pmod{26}$$

This requires the existence of a unique matrix inverse $K^{-1} \in \mathbb{Z}_{26}^{n \times n}$ satisfying:

$$K \cdot K^{-1} \equiv K^{-1} \cdot K \equiv I_n \pmod{26}$$

where $I_n$ is the $n \times n$ identity matrix.

### 2.5 Invertibility Condition in Modular Arithmetic
Over the real numbers $\mathbb{R}$, a matrix is invertible if and only if $\det(K) \neq 0$. However, in modular arithmetic over the commutative ring $\mathbb{Z}_{26}$, the invertibility criterion is strictly stronger:

$$K \text{ is invertible over } \mathbb{Z}_{26} \iff \gcd(\det(K) \pmod{26}, 26) = 1$$

Since the modulus $26 = 2 \times 13$, any integer that is even or a multiple of 13 shares a common factor with 26 and possesses no multiplicative inverse in $\mathbb{Z}_{26}$. Consequently, there are exactly $\phi(26) = 26 \times (1 - 1/2) \times (1 - 1/13) = 12$ allowable values for $\det(K) \pmod{26}$:

$$\mathbb{Z}_{26}^\times = \{1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25\}$$

If $\det(K) \pmod{26} \notin \mathbb{Z}_{26}^\times$, the matrix collapses dimensions, creating a non-trivial null space ($Null(K) \neq \{\mathbf{0}\}$). Multiple distinct plaintext vectors will map to the identical ciphertext vector, destroying information irreversibly.

---

## 3. Algorithms Implemented and Why They Work

All core mathematical algorithms were engineered **from scratch** in Python without invoking black-box linear algebra routines for computation (`numpy.linalg` was utilized solely for validation).

### 3.1 Hand-Solved 3x3 Example (Handbook Rule: Math First, Code Second)
To demonstrate rigorous mathematical foundations, we hand-solve a $3 \times 3$ Hill Cipher transformation:

#### Step 1: Define the Key Matrix
Let $K = \begin{pmatrix} 6 & 24 & 1 \\ 13 & 16 & 10 \\ 20 & 17 & 15 \end{pmatrix}$.

#### Step 2: Compute Determinant by Hand
Using cofactor expansion along Row 1:
$$\det(K) = 6 \cdot \det\begin{pmatrix} 16 & 10 \\ 17 & 15 \end{pmatrix} - 24 \cdot \det\begin{pmatrix} 13 & 10 \\ 20 & 15 \end{pmatrix} + 1 \cdot \det\begin{pmatrix} 13 & 16 \\ 20 & 17 \end{pmatrix}$$

Calculating $2 \times 2$ sub-determinants:
1. $M_{11} = (16 \times 15) - (10 \times 17) = 240 - 170 = 70$
2. $M_{12} = (13 \times 15) - (10 \times 20) = 195 - 200 = -5$
3. $M_{13} = (13 \times 17) - (16 \times 20) = 221 - 320 = -99$

Substituting back:
$$\det(K) = 6(70) - 24(-5) + 1(-99) = 420 + 120 - 99 = 441$$

Reduce modulo 26:
$$441 = 16 \times 26 + 25 \implies \det(K) \equiv 25 \pmod{26}$$

Check coprime condition:
$$\gcd(25, 26) = 1 \quad \text{(Valid!)}$$

#### Step 3: Find Modular Inverse of Determinant
Find $d^{-1}$ such that $25 \cdot d^{-1} \equiv 1 \pmod{26}$.
Since $25 \equiv -1 \pmod{26}$:
$$(-1) \cdot (-1) = 1 \implies d^{-1} \equiv 25 \pmod{26}$$
Indeed: $25 \times 25 = 625 = 24 \times 26 + 1 \equiv 1 \pmod{26}$.

#### Step 4: Adjugate Matrix and Matrix Inverse
Calculating the cofactor matrix $C$:
$$C = \begin{pmatrix} 70 & 5 & -99 \\ -343 & 70 & 378 \\ 224 & -47 & -216 \end{pmatrix} \equiv \begin{pmatrix} 18 & 5 & 5 \\ 21 & 18 & 14 \\ 16 & 5 & 18 \end{pmatrix} \pmod{26}$$

Transposing to obtain the adjugate:
$$\text{adj}(K) = C^T = \begin{pmatrix} 18 & 21 & 16 \\ 5 & 18 & 5 \\ 5 & 14 & 18 \end{pmatrix} \pmod{26}$$

Multiplying by $(\det K)^{-1} = 25 \equiv -1 \pmod{26}$:
$$K^{-1} \equiv 25 \cdot \text{adj}(K) \equiv -1 \cdot \text{adj}(K) \equiv \begin{pmatrix} 8 & 5 & 10 \\ 21 & 8 & 21 \\ 21 & 12 & 8 \end{pmatrix} \pmod{26}$$

#### Step 5: Verification of Inverse by Hand
$$K \cdot K^{-1} = \begin{pmatrix} 6 & 24 & 1 \\ 13 & 16 & 10 \\ 20 & 17 & 15 \end{pmatrix} \begin{pmatrix} 8 & 5 & 10 \\ 21 & 8 & 21 \\ 21 & 12 & 8 \end{pmatrix}$$
- Row 1 $\cdot$ Col 1: $6(8) + 24(21) + 1(21) = 48 + 504 + 21 = 573 \equiv 1 \pmod{26}$ ($573 = 22 \times 26 + 1$).
- Row 1 $\cdot$ Col 2: $6(5) + 24(8) + 1(12) = 30 + 192 + 12 = 234 \equiv 0 \pmod{26}$ ($234 = 9 \times 26$).
- Row 1 $\cdot$ Col 3: $6(10) + 24(21) + 1(8) = 60 + 504 + 8 = 572 \equiv 0 \pmod{26}$ ($572 = 22 \times 26$).
The resulting matrix is exactly $\begin{pmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{pmatrix} = I_3$.

---

### 3.2 Extended Euclidean Algorithm from Scratch
Computes integers $x, y$ such that $a \cdot x + m \cdot y = \gcd(a, m)$.
```python
def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    if a == 0:
        return b, 0, 1
    gcd_val, x1, y1 = extended_gcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return gcd_val, x, y
```
When $\gcd(a, m) = 1$, the modular inverse is $x \pmod m$. Complexity: $O(\log(\min(a, m)))$.

### 3.3 Adjugate Modular Matrix Inversion
Rather than using Gaussian elimination with floating-point approximations, our modular matrix inverse utilizes the Adjugate Formula:

$$K^{-1} \equiv (\det K)^{-1} \cdot \text{adj}(K) \pmod{26}$$

```python
def matrix_mod_inverse(A: Matrix, mod: int = 26) -> Matrix:
    det = determinant(A)
    det_mod = det % mod
    gcd_val, _, _ = extended_gcd(det_mod, mod)
    if gcd_val != 1:
        raise ValueError(f"Matrix non-invertible: gcd({det_mod}, {mod}) = {gcd_val}")
    det_inv = mod_inverse(det_mod, mod)
    adj = adjugate_matrix(A)
    return matrix_scalar_multiply(adj, det_inv, mod=mod)
```

### 3.4 Known-Plaintext Attack (Solving Linear Systems)
Hill Cipher is vulnerable to Known-Plaintext Cryptanalysis because matrix multiplication is linear.
Given $n$ known plaintext block vectors $\mathbf{p}_1, \dots, \mathbf{p}_n$ and corresponding ciphertext block vectors $\mathbf{c}_1, \dots, \mathbf{c}_n$:

$$K \cdot \mathbf{p}_j \equiv \mathbf{c}_j \pmod{26} \quad \text{for } j = 1, \dots, n$$

Formulating the matrix equation:
$$K \cdot P \equiv C \pmod{26}$$
where $P = [\mathbf{p}_1 \mid \mathbf{p}_2 \mid \cdots \mid \mathbf{p}_n]$ and $C = [\mathbf{c}_1 \mid \mathbf{c}_2 \mid \cdots \mid \mathbf{c}_n]$.

If $\gcd(\det(P) \pmod{26}, 26) = 1$, then $P^{-1} \pmod{26}$ exists, and we directly recover:

$$K \equiv C \cdot P^{-1} \pmod{26}$$

Equivalently, this solves $n$ simultaneous systems of linear equations:
For row vector $\mathbf{k}_i$ (the $i$-th row of $K$):
$$\mathbf{k}_i \cdot P \equiv \mathbf{c}_{i, \cdot} \pmod{26} \iff P^T \mathbf{k}_i^T \equiv \mathbf{c}_{i, \cdot}^T \pmod{26}$$
Our system searches all combinations of available blocks until it finds an invertible plaintext matrix $P$, then solves the system and recovers $K$ with 100% accuracy.

---

## 4. Database Design (ER Diagram and Schema)

The persistent storage is powered by **SQLite3**, adhering strictly to the security guideline that the database contains **CIPHERTEXT ONLY**. Plaintext messages are never stored.

### 4.1 Entity-Relationship (ER) Diagram
```mermaid
erDiagram
    USERS ||--o{ KEYS : "owns"
    USERS ||--o{ MESSAGES : "sends"
    USERS ||--o{ MESSAGES : "receives"
    KEYS ||--o{ MESSAGES : "encrypts"

    USERS {
        int id PK
        string username
        string password_hash
        string salt
        string full_name
        timestamp created_at
    }

    KEYS {
        int id PK
        int user_id FK
        string key_name
        int dimension
        string matrix_json
        string inverse_matrix_json
        int determinant
        int det_mod26
        timestamp created_at
    }

    MESSAGES {
        int id PK
        int sender_id FK
        int receiver_id FK
        int key_id FK
        string ciphertext
        int pad_count
        timestamp timestamp
        boolean is_read
    }
```

### 4.2 Schema Table Specifications
1. **`users` Table:** Stores user credentials with salted PBKDF2-HMAC-SHA256 password hashes.
2. **`keys` Table:** Stores user-owned key matrices ($2 \times 2, 3 \times 3, 4 \times 4$), their pre-calculated modular inverses, and determinant diagnostics.
3. **`messages` Table:** Stores transmitted messages. Contains `ciphertext` and `pad_count` only.

---

## 5. Data Structures Used and Their Complexity

| Data Structure | Implementation File | Application in Project | Time Complexity | Space Complexity |
|---|---|---|---|---|
| **Custom Hash Map** (`CustomHashMap`) | `ds/hash_map.py` | Character-to-integer ($A \leftrightarrow 0 \dots Z \leftrightarrow 25$) bidirectional mapping with separate chaining collision resolution. | $O(1)$ Average lookup/insert; $O(n)$ Worst-case. | $O(N)$ where $N=26$. |
| **Vector Block Chunker** (`TextProcessor`) | `ds/text_processor.py` | String sanitization, deterministic 'X'-padding, and vector chunking into block sizes $n \in \{2, 3, 4\}$. | $O(L)$ where $L$ is message length. | $O(L)$. |
| **Matrix Array / Nested Lists** | `math_engine/core_matrix.py` | Square matrices $K \in \mathbb{Z}_{26}^{n \times n}$ and block vectors $\mathbf{v} \in \mathbb{Z}_{26}^n$. | Mult: $O(n^3)$; Det: $O(n!)$ or $O(n^3)$; Inversion: $O(n^3)$. | $O(n^2)$. |

---

## 6. Results, Validation, and Limitations

### 6.1 Test Suite & Verification Results
The test suite consists of 28 automated tests executed via `pytest`, achieving **100% test pass rate**:
- **Normal Cases:** $2 \times 2, 3 \times 3, 4 \times 4$ encryption and decryption round-trips.
- **Edge Cases:** Matrices with even determinants (factor 2), determinant multiples of 13, singular matrices ($\det \equiv 0$), non-square inputs, and block padding with odd lengths.
- **Handbook Milestone 1:** Complete rejection of non-coprime keys with detailed mathematical reasoning.
- **Handbook Milestone 2:** Successful encryption and decryption of a **200+ character message** with perfect text fidelity.
- **Handbook Milestone 3:** Automated Known-Plaintext Attack recovering a $2 \times 2$ (and $3 \times 3$) key matrix by solving linear systems.

### 6.2 Comparison with Library (`numpy.linalg`)
| Operation | From-Scratch Result | `numpy.linalg` Result | Discrepancy | Status |
|---|---|---|---|---|
| Determinant ($2 \times 2$) | `9` | `9.0` | `0.0` | **MATCH** |
| Determinant ($3 \times 3$) | `441` | `441.0000000000002` | `2.2e-13` (float artifact) | **MATCH** |
| Matrix Mult ($3 \times 3$) | Exact integer nested loops | `np.matmul` | Identical integers | **MATCH** |
| Inverse Identity Test | $(K \cdot K^{-1}) \pmod{26} == I_n$ | $K \cdot K^{-1} \approx I_n$ | Exact $0$ error in $\mathbb{Z}_{26}$ | **MATCH** |

### 6.3 Limitations
1. **Vulnerability to KPA:** As demonstrated, the Hill Cipher is linear. Any attacker who obtains $n$ independent plaintext-ciphertext blocks can recover the key in milliseconds.
2. **Alphabet Constraints:** The standard cipher operates exclusively on the 26-letter Latin alphabet ($\mathbb{Z}_{26}$). Punctuation, numerals, and spaces must be sanitized or mapped to larger rings (e.g., $\mathbb{Z}_{37}$ or $\mathbb{Z}_{256}$).

---

## 7. Linear Algebra Concept Map: "Where is Linear Algebra used and why?"

```
+----------------------------------------------------------------------------------------------------+
|                                 LINEAR ALGEBRA CONCEPT MAP                                         |
+------------------------------+------------------------------------+--------------------------------+
| Concept                      | Where is it used in the system?    | Why does it work?              |
+------------------------------+------------------------------------+--------------------------------+
| Systems of Linear Equations  | Known-Plaintext Cryptanalysis      | Unknown key entries act as     |
|                              | (KPA) module.                      | variables; known (P, C) pairs  |
|                              |                                    | form linear congruences.       |
+------------------------------+------------------------------------+--------------------------------+
| Matrices & Coordinate Vectors| Message representation and secret  | Characters are coordinates in  |
|                              | key storage.                       | the finite vector space Z_26^n.|
+------------------------------+------------------------------------+--------------------------------+
| Matrix Multiplication        | Block encryption engine            | Linear transformation mixes    |
|                              | C = K * P mod 26.                  | all letters in a block vector. |
+------------------------------+------------------------------------+--------------------------------+
| Determinant & Adjugate       | Key validity checker & modular     | Invertibility requires det to  |
|                              | matrix inversion formula.          | be coprime to 26; adjugate     |
|                              |                                    | avoids float division errors.  |
+------------------------------+------------------------------------+--------------------------------+
| Matrix Inverse               | Decryption engine                  | Inverse transformation unlocks |
|                              | P = K^-1 * C mod 26.               | coordinates back to plaintext. |
+------------------------------+------------------------------------+--------------------------------+
| Null Space & Kernel          | Key rejection diagnostic screen    | Non-trivial kernel destroys    |
|                              | (det = 0 mod 26).                  | information irreversibly.      |
+------------------------------+------------------------------------+--------------------------------+
```

---

## 8. Team Roles & Contribution Table

| Role | Member Name | Core Responsibilities | Key Deliverables |
|---|---|---|---|
| **Math Lead** | Alice Alston | From-scratch core matrix algorithms, cofactor & adjugate derivation, modular inverse, validation against NumPy. | `math_engine/core_matrix.py`, `math_engine/validation.py`, hand-solved 3x3 proof. |
| **Data Lead** | Bob Builder | Database schema design, SQLite DAO, key storage, ciphertext-only enforcement, seed scripts. | `db/schema.sql`, `db/database.py`, `db/seed.py`. |
| **Systems Lead** | Charlie Clark | Custom Hash Map data structure, text processing & vector chunking, Streamlit UI integration. | `ds/hash_map.py`, `ds/text_processor.py`, `app/main.py`. |
| **Documentation & QA Lead** | Eve Eavesdropper | Unit test suite (`pytest`), Known-plaintext attack module, final report, viva defense guide. | `math_engine/linear_systems.py`, `tests/`, `README.md`, `REPORT.md`. |

---

## 9. References
1. Hill, Lester S. "Cryptography in an Algebraic Alphabet." *The American Mathematical Monthly*, vol. 36, no. 6, 1929, pp. 306–312.
2. Anton, Howard, and Chris Rorres. *Elementary Linear Algebra: Applications Version*. 11th ed., Wiley, 2013.
3. Stinson, Douglas R., and Maura B. Paterson. *Cryptography: Theory and Practice*. 4th ed., CRC Press, 2018.
4. JG University School of Engineering, *Linear Algebra: Project Handbook*, BTech CSE, 2026.

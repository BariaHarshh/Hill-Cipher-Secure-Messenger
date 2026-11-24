"""
Linear Systems and Known-Plaintext Attack (KPA) Engine
Solves systems of linear congruences modulo 26 to recover secret Hill Cipher key matrices.
"""
from typing import List, Dict, Any, Tuple, Optional
import itertools
from math_engine.core_matrix import (
    Matrix,
    Vector,
    matrix_multiply,
    matrix_vector_multiply,
    matrix_transpose,
    matrix_mod_inverse,
    determinant,
    extended_gcd,
    mod_inverse,
    matrix_mod
)
from ds.text_processor import TextProcessor


def solve_matrix_equation_mod(P: Matrix, C: Matrix, mod: int = 26) -> Tuple[Matrix, Dict[str, Any]]:
    """
    Solves the matrix equation:
        K * P ≡ C (mod 26)
    for unknown key matrix K (n x n).
    
    If P is invertible mod 26:
        K ≡ C * P^(-1) (mod 26)
        
    Also shows equivalence to solving n linear systems:
        P^T * k_i^T ≡ c_i^T (mod 26) for each row i of K.
    """
    det_P = determinant(P)
    det_P_mod = det_P % mod
    gcd_val, _, _ = extended_gcd(det_P_mod, mod)
    
    if gcd_val != 1:
        raise ValueError(
            f"Plaintext matrix P is not invertible mod {mod}: det(P) = {det_P_mod}, gcd({det_P_mod}, {mod}) = {gcd_val}."
        )
        
    det_P_inv = mod_inverse(det_P_mod, mod)
    P_inv = matrix_mod_inverse(P, mod)
    K = matrix_multiply(C, P_inv, mod=mod)
    
    # Formulate row-wise linear system equations for educational clarity
    n = len(P)
    linear_equations = []
    for row_idx in range(n):
        # K[row_idx] * P = C[row_idx]
        eq_str = (
            f"Row {row_idx + 1} of K: "
            + " + ".join([f"k_{{{row_idx+1},{j+1}}} * P_{{{j+1},col}}" for j in range(n)])
            + f" ≡ C_{{{row_idx+1},col}} (mod {mod})"
        )
        linear_equations.append(eq_str)
        
    details = {
        "P": P,
        "C": C,
        "det_P": det_P,
        "det_P_mod": det_P_mod,
        "det_P_inv": det_P_inv,
        "P_inv": P_inv,
        "recovered_K": K,
        "linear_equations": linear_equations
    }
    return K, details


def known_plaintext_attack(
    known_plain: str,
    intercepted_cipher: str,
    n: int = 2,
    mod: int = 26
) -> Dict[str, Any]:
    """
    Executes Known-Plaintext Cryptanalysis to recover n x n key matrix K.
    
    Given known plaintext and intercepted ciphertext pairs:
    1. Splits both into n-character vector blocks.
    2. Identifies a combination of n plaintext column blocks that form an invertible
       n x n matrix P modulo 26 (det(P) coprime to 26).
    3. Solves K = C * P^(-1) mod 26.
    4. Validates recovered key against all known blocks.
    """
    processor = TextProcessor()
    clean_p = processor.sanitize(known_plain)
    clean_c = processor.sanitize(intercepted_cipher)
    
    min_len = min(len(clean_p), len(clean_c))
    if min_len < n * n:
        return {
            "success": False,
            "error": f"Need at least {n*n} characters ({n} blocks of size {n}) of known plaintext/ciphertext.",
            "steps": []
        }
        
    usable_len = (min_len // n) * n
    clean_p = clean_p[:usable_len]
    clean_c = clean_c[:usable_len]
    
    p_blocks, _ = processor.text_to_vector_blocks(clean_p, n)
    c_blocks, _ = processor.text_to_vector_blocks(clean_c, n)
    
    num_blocks = len(p_blocks)
    steps_log: List[Dict[str, Any]] = []
    
    steps_log.append({
        "step": 1,
        "title": "Block Decomposition",
        "details": f"Parsed {num_blocks} corresponding blocks of size {n} from known plaintext and ciphertext."
    })
    
    # Try all combinations of n blocks to find an invertible P matrix
    indices_list = list(range(num_blocks))
    candidate_combinations = list(itertools.combinations(indices_list, n))
    
    found_invertible = False
    chosen_indices = None
    P_matrix = None
    C_matrix = None
    recovery_details = None
    
    for combo in candidate_combinations:
        # Construct candidate P and C as column matrices:
        # P = [p_{combo[0]} | p_{combo[1]} | ... | p_{combo[n-1]}]
        cand_P = [[p_blocks[col][row] for col in combo] for row in range(n)]
        cand_C = [[c_blocks[col][row] for col in combo] for row in range(n)]
        
        det_P = determinant(cand_P) % mod
        gcd_val, _, _ = extended_gcd(det_P, mod)
        
        if gcd_val == 1:
            found_invertible = True
            chosen_indices = combo
            P_matrix = cand_P
            C_matrix = cand_C
            break
            
    if not found_invertible:
        return {
            "success": False,
            "error": (
                f"None of the available {len(candidate_combinations)} block combinations produced an invertible "
                f"plaintext matrix P mod {mod}. All candidate determinants share factors (2 or 13) with {mod}."
            ),
            "steps": steps_log
        }
        
    steps_log.append({
        "step": 2,
        "title": "Selected Linearly Independent Plaintext Blocks",
        "details": (
            f"Selected blocks {list(chosen_indices)} to form matrix P. "
            f"det(P) = {determinant(P_matrix)} ≡ {determinant(P_matrix) % mod} (mod {mod}), "
            f"which is coprime to {mod} (gcd = 1)."
        ),
        "P_matrix": P_matrix,
        "C_matrix": C_matrix,
        "chosen_blocks_plain": ["".join([processor.num_to_char.get(p_blocks[i][r]) for r in range(n)]) for i in chosen_indices],
        "chosen_blocks_cipher": ["".join([processor.num_to_char.get(c_blocks[i][r]) for r in range(n)]) for i in chosen_indices]
    })
    
    # Solve K = C * P^(-1) mod 26
    K, details = solve_matrix_equation_mod(P_matrix, C_matrix, mod=mod)
    
    steps_log.append({
        "step": 3,
        "title": "Modular Matrix Inversion of P",
        "details": (
            f"det(P)^(-1) mod {mod} = {details['det_P_inv']}. "
            f"P^(-1) mod {mod} computed via adjugate matrix formula."
        ),
        "P_inv": details["P_inv"]
    })
    
    steps_log.append({
        "step": 4,
        "title": "Matrix Multiplication K = C * P^(-1) (mod 26)",
        "details": f"Recovered candidate key matrix K of dimension {n}x{n}.",
        "recovered_K": K
    })
    
    # Validation step across all remaining blocks
    is_valid_for_all = True
    mismatches = 0
    for idx, (p_vec, c_vec) in enumerate(zip(p_blocks, c_blocks)):
        predicted_c = matrix_vector_multiply(K, p_vec, mod=mod)
        if predicted_c != c_vec:
            is_valid_for_all = False
            mismatches += 1
            
    steps_log.append({
        "step": 5,
        "title": "Attack Verification",
        "details": (
            f"Tested recovered key against all {num_blocks} known blocks. "
            f"Status: {'VERIFIED CORRECT (100% Match)' if is_valid_for_all else f'FAILED ({mismatches} mismatches)'}."
        ),
        "verified": is_valid_for_all
    })
    
    return {
        "success": is_valid_for_all,
        "recovered_key": K,
        "dimension": n,
        "P_matrix": P_matrix,
        "C_matrix": C_matrix,
        "P_inv": details["P_inv"],
        "steps": steps_log
    }

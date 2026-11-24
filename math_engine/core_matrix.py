"""
Core Matrix Operations for Linear Algebra Hill Cipher Messenger
Implemented completely FROM SCRATCH according to Project Handbook standards.
No numpy.linalg is used for core computations.
"""
from typing import List, Tuple, Dict, Any, Optional
import math
import random

Matrix = List[List[int]]
Vector = List[int]


def matrix_shape(A: Matrix) -> Tuple[int, int]:
    """Returns (rows, cols) of a matrix."""
    if not A or not isinstance(A, list):
        raise ValueError("Matrix must be a non-empty list of lists.")
    rows = len(A)
    cols = len(A[0])
    for row in A:
        if len(row) != cols:
            raise ValueError("All rows in matrix must have identical length.")
    return rows, cols


def matrix_multiply(A: Matrix, B: Matrix, mod: Optional[int] = None) -> Matrix:
    """
    Multiply two matrices A (m x k) and B (k x p) from scratch using nested loops.
    Optionally applies modular arithmetic modulo `mod`.
    """
    rA, cA = matrix_shape(A)
    rB, cB = matrix_shape(B)
    
    if cA != rB:
        raise ValueError(f"Incompatible dimensions for multiplication: ({rA}x{cA}) and ({rB}x{cB})")
    
    result = [[0 for _ in range(cB)] for _ in range(rA)]
    for i in range(rA):
        for j in range(cB):
            dot_sum = 0
            for k in range(cA):
                dot_sum += A[i][k] * B[k][j]
            if mod is not None:
                dot_sum %= mod
            result[i][j] = dot_sum
    return result


def matrix_vector_multiply(A: Matrix, v: Vector, mod: Optional[int] = None) -> Vector:
    """
    Multiply matrix A (n x n) with column vector v (n x 1) from scratch.
    Returns vector of length n.
    """
    rA, cA = matrix_shape(A)
    if cA != len(v):
        raise ValueError(f"Matrix column dimension {cA} does not match vector length {len(v)}")
    
    result = [0 for _ in range(rA)]
    for i in range(rA):
        total = 0
        for j in range(cA):
            total += A[i][j] * v[j]
        if mod is not None:
            total %= mod
        result[i] = total
    return result


def matrix_transpose(A: Matrix) -> Matrix:
    """Computes transpose of matrix A from scratch."""
    rows, cols = matrix_shape(A)
    return [[A[i][j] for i in range(rows)] for j in range(cols)]


def matrix_scalar_multiply(A: Matrix, scalar: int, mod: Optional[int] = None) -> Matrix:
    """Multiply every entry of matrix A by scalar, optionally modulo mod."""
    rows, cols = matrix_shape(A)
    res = [[(A[i][j] * scalar) for j in range(cols)] for i in range(rows)]
    if mod is not None:
        res = [[val % mod for val in row] for row in res]
    return res


def matrix_mod(A: Matrix, mod: int = 26) -> Matrix:
    """Applies modulo `mod` to all elements of matrix A."""
    rows, cols = matrix_shape(A)
    return [[A[i][j] % mod for j in range(cols)] for i in range(rows)]


def identity_matrix(n: int) -> Matrix:
    """Returns n x n identity matrix."""
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def matrix_minor(A: Matrix, row: int, col: int) -> Matrix:
    """
    Returns submatrix formed by removing specified row and column.
    """
    rows, cols = matrix_shape(A)
    return [
        [A[i][j] for j in range(cols) if j != col]
        for i in range(rows) if i != row
    ]


def determinant(A: Matrix) -> int:
    """
    Computes determinant of square matrix A from scratch using recursive cofactor expansion.
    Exact integer arithmetic preserves precision for key analysis.
    """
    rows, cols = matrix_shape(A)
    if rows != cols:
        raise ValueError("Determinant is only defined for square matrices.")
    
    n = rows
    if n == 1:
        return A[0][0]
    if n == 2:
        return A[0][0] * A[1][1] - A[0][1] * A[1][0]
    if n == 3:
        # Optimized 3x3 rule of Sarrus / expansion along first row
        return (
            A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1])
            - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0])
            + A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0])
        )
    
    # General recursive expansion for n >= 4
    det = 0
    for j in range(n):
        sign = 1 if (j % 2 == 0) else -1
        submatrix = matrix_minor(A, 0, j)
        det += sign * A[0][j] * determinant(submatrix)
    return det


def cofactor_matrix(A: Matrix) -> Matrix:
    """
    Computes cofactor matrix C where C_ij = (-1)^(i+j) * det(Minor(A, i, j)).
    """
    rows, cols = matrix_shape(A)
    if rows != cols:
        raise ValueError("Cofactor matrix is only defined for square matrices.")
    
    n = rows
    if n == 1:
        return [[1]]
    
    C = [[0 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            minor = matrix_minor(A, i, j)
            minor_det = determinant(minor)
            sign = 1 if (i + j) % 2 == 0 else -1
            C[i][j] = sign * minor_det
    return C


def adjugate_matrix(A: Matrix) -> Matrix:
    """
    Computes adjugate matrix adj(A) = transpose(cofactor_matrix(A)).
    """
    return matrix_transpose(cofactor_matrix(A))


def extended_gcd(a: int, b: int) -> Tuple[int, int, int]:
    """
    Extended Euclidean Algorithm from scratch.
    Returns (gcd, x, y) such that a*x + b*y = gcd(a, b).
    """
    if a == 0:
        return b, 0, 1
    gcd_val, x1, y1 = extended_gcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return gcd_val, x, y


def mod_inverse(a: int, m: int = 26) -> int:
    """
    Computes modular multiplicative inverse of a modulo m from scratch.
    Finds x such that (a * x) % m == 1.
    Raises ValueError if gcd(a, m) != 1.
    """
    a_mod = a % m
    if a_mod == 0:
        raise ValueError(f"Number {a} has no modular inverse modulo {m} (divisible by {m}).")
    
    gcd_val, x, _ = extended_gcd(a_mod, m)
    if gcd_val != 1:
        raise ValueError(
            f"Number {a} (mod {m} = {a_mod}) is not coprime to {m} (gcd = {gcd_val}). Inverse does not exist."
        )
    return (x % m + m) % m


def matrix_mod_inverse(A: Matrix, mod: int = 26) -> Matrix:
    """
    Computes inverse of square matrix A modulo `mod` from scratch:
    A^(-1) = (det(A)^(-1) * adj(A)) mod 26.
    """
    rows, cols = matrix_shape(A)
    if rows != cols:
        raise ValueError("Matrix must be square to have an inverse.")
    
    det = determinant(A)
    det_mod = det % mod
    
    gcd_val, _, _ = extended_gcd(det_mod, mod)
    if gcd_val != 1:
        raise ValueError(
            f"Matrix is singular modulo {mod}: det(A) = {det} = {det_mod} (mod {mod}), "
            f"gcd({det_mod}, {mod}) = {gcd_val} != 1."
        )
    
    det_inv = mod_inverse(det_mod, mod)
    adj = adjugate_matrix(A)
    inv = matrix_scalar_multiply(adj, det_inv, mod=mod)
    return inv


def check_key_validity(A: Matrix, mod: int = 26) -> Tuple[bool, str, Dict[str, Any]]:
    """
    Performs comprehensive Linear Algebra key validity diagnosis.
    Returns (is_valid, human_readable_reason, detailed_diagnostic_dict).
    """
    try:
        rows, cols = matrix_shape(A)
    except Exception as e:
        return False, f"Malformed matrix: {str(e)}", {}
    
    if rows != cols:
        return False, f"Matrix is not square: dimension is {rows}x{cols}.", {
            "rows": rows, "cols": cols, "square": False
        }
    
    n = rows
    if n not in [2, 3, 4]:
        return False, f"Unsupported matrix dimension {n}x{n}. Supported dimensions are 2x2, 3x3, and 4x4.", {
            "dimension": n, "supported": False
        }
    
    det = determinant(A)
    det_mod = det % mod
    gcd_val, _, _ = extended_gcd(det_mod, mod)
    
    diagnostics = {
        "dimension": n,
        "det_raw": det,
        "det_mod": det_mod,
        "gcd_with_mod": gcd_val,
        "mod": mod,
        "factors_shared": []
    }
    
    if det_mod == 0:
        diagnostics["factors_shared"] = [2, 13]
        reason = (
            f"REJECTED: Determinant is 0 modulo {mod} (det(K) = {det}). "
            f"A zero determinant collapses vector space dimensions, meaning distinct plaintext vectors "
            f"map to identical ciphertext vectors. Information is irreversibly destroyed and decryption is impossible."
        )
        return False, reason, diagnostics
    
    if gcd_val != 1:
        factors = []
        if det_mod % 2 == 0:
            factors.append(2)
        if det_mod % 13 == 0:
            factors.append(13)
        diagnostics["factors_shared"] = factors
        
        factor_desc = " and ".join(str(f) for f in factors)
        reason = (
            f"REJECTED: det(K) = {det} = {det_mod} (mod {mod}) shares common factor(s) [{factor_desc}] with {mod}. "
            f"Since gcd({det_mod}, {mod}) = {gcd_val} != 1, det(K) has no multiplicative modular inverse modulo {mod}. "
            f"Without an inverse determinant, the adjugate formula K^(-1) = (det K)^(-1) * adj(K) mod 26 cannot be computed."
        )
        return False, reason, diagnostics
    
    # Valid key!
    det_inv = mod_inverse(det_mod, mod)
    inv_matrix = matrix_mod_inverse(A, mod)
    diagnostics["det_inv"] = det_inv
    diagnostics["inverse_matrix"] = inv_matrix
    
    reason = (
        f"ACCEPTED: Valid {n}x{n} encryption key. det(K) = {det} = {det_mod} (mod {mod}), "
        f"gcd({det_mod}, {mod}) = 1. Modular inverse of determinant is {det_inv} "
        f"({det_mod} * {det_inv} = {det_mod * det_inv} = 1 mod {mod}). "
        f"A unique matrix inverse K^(-1) exists in the ring of matrices over Z_{mod}."
    )
    return True, reason, diagnostics


def generate_valid_key(n: int, mod: int = 26, max_attempts: int = 5000) -> Matrix:
    """
    Generates a random valid n x n key matrix whose determinant is coprime to `mod`.
    """
    if n not in [2, 3, 4]:
        raise ValueError("Key size must be 2, 3, or 4.")
    
    for _ in range(max_attempts):
        candidate = [[random.randint(0, mod - 1) for _ in range(n)] for _ in range(n)]
        det_val = determinant(candidate) % mod
        gcd_val, _, _ = extended_gcd(det_val, mod)
        if gcd_val == 1:
            return candidate
            
    raise RuntimeError(f"Could not generate a valid {n}x{n} key after {max_attempts} attempts.")

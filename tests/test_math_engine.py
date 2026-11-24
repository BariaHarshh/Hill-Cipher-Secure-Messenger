"""
Unit and Validation Tests for math_engine
Complies with Handbook Part C2 Rule 2:
- Normal case
- Edge case
- Library comparison (numpy.linalg)
"""
import pytest
import numpy as np
from math_engine.core_matrix import (
    matrix_multiply,
    matrix_vector_multiply,
    matrix_transpose,
    matrix_minor,
    determinant,
    cofactor_matrix,
    adjugate_matrix,
    extended_gcd,
    mod_inverse,
    matrix_mod_inverse,
    check_key_validity,
    generate_valid_key,
    identity_matrix
)
from math_engine.validation import (
    validate_matrix_multiply,
    validate_determinant,
    validate_transpose,
    validate_modular_inverse
)


class TestMatrixMultiplication:
    def test_normal_case_and_library_comparison(self):
        """Normal case: 2x2 and 3x3 multiplication compared with np.matmul."""
        A = [[1, 2], [3, 4]]
        B = [[5, 6], [7, 8]]
        match, scratch, np_res, _ = validate_matrix_multiply(A, B)
        assert match
        assert scratch == [[19, 22], [43, 50]]

        A3 = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
        B3 = [[9, 8, 7], [6, 5, 4], [3, 2, 1]]
        match3, scratch3, np_res3, _ = validate_matrix_multiply(A3, B3)
        assert match3

    def test_modulo_multiplication(self):
        """Modular matrix multiplication A * B mod 26."""
        A = [[3, 3], [2, 5]]
        B = [[15, 17], [20, 9]]
        prod = matrix_multiply(A, B, mod=26)
        assert prod == [[1, 0], [0, 1]]

    def test_edge_case_incompatible_dimensions(self):
        """Edge case: incompatible dimensions raise ValueError."""
        A = [[1, 2, 3], [4, 5, 6]]  # 2x3
        B = [[1, 2], [3, 4]]         # 2x2
        with pytest.raises(ValueError):
            matrix_multiply(A, B)


class TestDeterminant:
    def test_normal_cases_and_library_comparison(self):
        """Normal cases: 2x2, 3x3, and 4x4 determinant compared with np.linalg.det."""
        # 2x2
        A2 = [[3, 3], [2, 5]]
        match2, s2, np2, _ = validate_determinant(A2)
        assert match2
        assert s2 == 9

        # 3x3
        A3 = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        match3, s3, np3, _ = validate_determinant(A3)
        assert match3
        assert s3 == 441

        # 4x4
        A4 = [[1, 2, 3, 4], [0, 1, 4, 1], [1, 0, 2, 1], [2, 1, 0, 3]]
        match4, s4, np4, _ = validate_determinant(A4)
        assert match4

    def test_edge_cases(self):
        """Edge cases: singular matrices, zero rows, identical rows."""
        # Matrix with identical rows -> det = 0
        A_id = [[2, 3], [2, 3]]
        assert determinant(A_id) == 0

        # Matrix with all zeros -> det = 0
        A_zero = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        assert determinant(A_zero) == 0

        # Non-square matrix raises ValueError
        with pytest.raises(ValueError):
            determinant([[1, 2, 3], [4, 5, 6]])


class TestModularInverseAndKeyValidity:
    def test_modular_inverse_coprime(self):
        """Normal case: coprime numbers mod 26 have valid inverse."""
        # Test all 12 units in Z_26: {1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25}
        units = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]
        for u in units:
            inv = mod_inverse(u, 26)
            assert (u * inv) % 26 == 1

    def test_modular_inverse_non_coprime_edge_cases(self):
        """Edge cases: numbers sharing factors with 26 (2, 13) raise ValueError."""
        non_units = [0, 2, 4, 6, 8, 10, 12, 13, 14, 16, 18, 20, 22, 24, 26]
        for nu in non_units:
            with pytest.raises(ValueError):
                mod_inverse(nu, 26)

    def test_matrix_modular_inverse(self):
        """Normal case: (K * K^-1) mod 26 == Identity matrix."""
        K = [[3, 3], [2, 5]]
        match, inv_K, prod, _ = validate_modular_inverse(K, 26)
        assert match
        assert prod == [[1, 0], [0, 1]]
        assert inv_K == [[15, 17], [20, 9]]

    def test_key_rejection_even_determinant(self):
        """Handbook requirement: Reject keys with even determinant (shares factor 2 with 26)."""
        # det = 2*6 - 4*1 = 12 - 4 = 8 (even, shares factor 2 with 26)
        K_even = [[2, 4], [1, 6]]
        is_valid, reason, diag = check_key_validity(K_even, 26)
        assert not is_valid
        assert 2 in diag["factors_shared"]
        assert "shares common factor(s)" in reason

    def test_key_rejection_factor_13(self):
        """Handbook requirement: Reject keys whose determinant is a multiple of 13."""
        # det = 13*1 - 0 = 13 (shares factor 13 with 26)
        K_13 = [[13, 0], [0, 1]]
        is_valid, reason, diag = check_key_validity(K_13, 26)
        assert not is_valid
        assert 13 in diag["factors_shared"]
        assert "shares common factor(s)" in reason

    def test_key_rejection_zero_determinant(self):
        """Edge case: Singular matrix with det ≡ 0 mod 26."""
        K_zero = [[2, 2], [2, 2]]
        is_valid, reason, diag = check_key_validity(K_zero, 26)
        assert not is_valid
        assert "Determinant is 0 modulo 26" in reason


class TestKeyGeneration:
    def test_generate_valid_keys(self):
        """Verify random key generator creates valid keys for n=2, 3, 4."""
        for n in [2, 3, 4]:
            key = generate_valid_key(n, 26)
            is_valid, _, _ = check_key_validity(key, 26)
            assert is_valid
            assert len(key) == n
            assert len(key[0]) == n

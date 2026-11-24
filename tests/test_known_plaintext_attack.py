"""
Unit Tests for Known-Plaintext Cryptanalysis (KPA) Engine
Validates linear system formulation and key recovery as required by Handbook Part D.
"""
import pytest
from math_engine.hill_cipher import HillCipher
from math_engine.linear_systems import known_plaintext_attack, solve_matrix_equation_mod
from math_engine.core_matrix import matrix_multiply, determinant, extended_gcd


class TestKnownPlaintextAttack:
    def test_2x2_key_recovery_standard(self):
        """
        CRITICAL HANDBOOK REQUIREMENT:
        'Show a known-plaintext attack on a 2x2 key by solving a linear system.'
        """
        secret_key = [[3, 3], [2, 5]]
        cipher = HillCipher(secret_key)
        
        known_plain = "HELPME"
        enc = cipher.encrypt(known_plain)
        intercepted_cipher = enc["ciphertext"]
        
        # Execute attack
        attack_result = known_plaintext_attack(known_plain, intercepted_cipher, n=2, mod=26)
        
        assert attack_result["success"] is True
        assert attack_result["recovered_key"] == secret_key
        assert attack_result["dimension"] == 2
        
        # Verify algebraic property: C = K * P mod 26
        P = attack_result["P_matrix"]
        C = attack_result["C_matrix"]
        recovered_K = attack_result["recovered_key"]
        assert matrix_multiply(recovered_K, P, mod=26) == C

    def test_3x3_key_recovery(self):
        """Known-plaintext attack on a 3x3 Hill cipher key."""
        secret_key = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        cipher = HillCipher(secret_key)
        
        known_plain = "FRIDAYMORNING"
        enc = cipher.encrypt(known_plain)
        intercepted_cipher = enc["ciphertext"]
        
        attack_result = known_plaintext_attack(known_plain, intercepted_cipher, n=3, mod=26)
        assert attack_result["success"] is True
        assert attack_result["recovered_key"] == secret_key

    def test_block_combination_search_edge_case(self):
        """
        Edge case: Plaintext where the first two blocks happen to have determinant sharing
        factors with 26. The algorithm must search and find an invertible combination.
        """
        secret_key = [[3, 3], [2, 5]]
        cipher = HillCipher(secret_key)
        
        # Suppose known text contains some blocks with det mod 26 sharing factors with 26
        # followed by blocks that form an invertible system
        known_plain = "BBDDHELP"
        enc = cipher.encrypt(known_plain)
        
        attack_result = known_plaintext_attack(known_plain, enc["ciphertext"], n=2, mod=26)
        assert attack_result["success"] is True
        assert attack_result["recovered_key"] == secret_key

    def test_insufficient_length_edge_case(self):
        """Edge case: insufficient characters for n x n system returns descriptive error."""
        res = known_plaintext_attack("A", "B", n=2, mod=26)
        assert res["success"] is False
        assert "Need at least 4 characters" in res["error"]

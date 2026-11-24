"""
Unit Tests for Hill Cipher Encryption & Decryption Engine
Validates round-trip fidelity, padding, and 200-character handbook requirement.
"""
import pytest
from math_engine.hill_cipher import HillCipher


class TestHillCipher:
    def test_2x2_roundtrip(self):
        """Standard 2x2 Hill cipher encryption and decryption."""
        key = [[3, 3], [2, 5]]
        cipher = HillCipher(key)
        
        plaintext = "HELP"
        enc = cipher.encrypt(plaintext)
        dec = cipher.decrypt(enc["ciphertext"])
        
        assert dec["plaintext"] == "HELP"

    def test_3x3_roundtrip_with_padding(self):
        """3x3 Hill cipher with message requiring padding."""
        key = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        cipher = HillCipher(key)
        
        plaintext = "ACT"  # Exactly 3 chars
        enc = cipher.encrypt(plaintext)
        dec = cipher.decrypt(enc["ciphertext"])
        assert dec["plaintext"] == "ACT"

        # Length 5 (needs 1 'X' pad to make 6)
        plaintext_pad = "HELLO"
        enc_pad = cipher.encrypt(plaintext_pad)
        dec_pad = cipher.decrypt(enc_pad["ciphertext"])
        assert enc_pad["pad_count"] == 1
        assert dec_pad["plaintext"] == "HELLOX"

    def test_4x4_roundtrip(self):
        """4x4 Hill cipher encryption and decryption."""
        key = [[3, 12, 8, 14], [20, 11, 5, 11], [11, 6, 21, 8], [22, 21, 20, 2]]
        cipher = HillCipher(key)
        
        plaintext = "MATRIXALGEBRAFORSECURITY"
        enc = cipher.encrypt(plaintext)
        dec = cipher.decrypt(enc["ciphertext"])
        assert dec["plaintext"] == plaintext

    def test_200_character_message_requirement(self):
        """
        CRITICAL HANDBOOK REQUIREMENT:
        'Demonstrate encryption and decryption of a 200-character message.'
        """
        long_message = (
            "LINEAR ALGEBRA FORMS THE MATHEMATICAL FOUNDATION OF MODERN APPLIED CRYPTOGRAPHY. "
            "IN THE HILL CIPHER, MESSAGES ARE CONVERTED INTO VECTORS OVER THE FINITE RING OF INTEGERS MODULO TWENTY SIX. "
            "MATRIX MULTIPLICATION TRANSFORMS PLAINTEXT VECTORS INTO CIPHERTEXT VECTORS. "
            "DECRYPTION USES THE MODULAR ADJUGATE MATRIX INVERSE. THIS DEMONSTRATION CONFIRMS PERFECT FIDELITY."
        )
        assert len(long_message) >= 200, f"Message length is {len(long_message)}, expected >= 200"

        # Test with 2x2 key
        key2 = [[3, 3], [2, 5]]
        cipher2 = HillCipher(key2)
        enc2 = cipher2.encrypt(long_message)
        dec2 = cipher2.decrypt(enc2["ciphertext"])
        assert dec2["plaintext"] == enc2["padded_plaintext"]

        # Test with 3x3 key
        key3 = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
        cipher3 = HillCipher(key3)
        enc3 = cipher3.encrypt(long_message)
        dec3 = cipher3.decrypt(enc3["ciphertext"])
        assert dec3["plaintext"] == enc3["padded_plaintext"]

    def test_sanitization_and_case_insensitivity(self):
        """Ensures punctuation, whitespace, and lower-case letters are cleanly sanitized."""
        key = [[3, 3], [2, 5]]
        cipher = HillCipher(key)
        raw_input = "Attack at dawn! 123 -- meet at @ coordinates #45."
        enc = cipher.encrypt(raw_input)
        dec = cipher.decrypt(enc["ciphertext"])
        assert "ATTACKATDAWNMEETATCOORDINATES" in dec["plaintext"]

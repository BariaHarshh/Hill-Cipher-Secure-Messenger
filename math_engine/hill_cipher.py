"""
Hill Cipher Encryption & Decryption Engine
Implements block vector linear transformations over Z_26 from scratch.
"""
from typing import List, Dict, Any, Tuple
from math_engine.core_matrix import (
    Matrix,
    Vector,
    matrix_vector_multiply,
    matrix_mod_inverse,
    check_key_validity,
    matrix_shape
)
from ds.text_processor import TextProcessor


class HillCipher:
    """
    Hill Cipher implementation operating on n x n invertible key matrices modulo 26.
    Provides encryption, decryption, and full mathematical step-by-step trace.
    """
    def __init__(self, key_matrix: Matrix, mod: int = 26):
        self.mod = mod
        self.key = key_matrix
        self.processor = TextProcessor()
        
        is_valid, reason, diagnostics = check_key_validity(self.key, mod=self.mod)
        if not is_valid:
            raise ValueError(f"Invalid Hill Cipher key: {reason}")
            
        self.n = len(self.key)
        self.diagnostics = diagnostics
        self.det = diagnostics["det_raw"]
        self.det_mod = diagnostics["det_mod"]
        self.det_inv = diagnostics["det_inv"]
        self.inverse_key = diagnostics["inverse_matrix"]

    def encrypt(self, plaintext: str) -> Dict[str, Any]:
        """
        Encrypts plaintext string using Hill Cipher:
        C = (K * P) mod 26 for each block vector P.
        Returns ciphertext, padding info, and pedagogical trace.
        """
        vector_blocks, pad_count = self.processor.text_to_vector_blocks(plaintext, self.n)
        
        cipher_blocks: List[Vector] = []
        steps: List[Dict[str, Any]] = []
        
        start_idx = 0
        padded_text = self.processor.pad(plaintext, self.n)[0]
        
        for idx, p_vec in enumerate(vector_blocks):
            raw_c = matrix_vector_multiply(self.key, p_vec, mod=None)
            c_vec = [val % self.mod for val in raw_c]
            cipher_blocks.append(c_vec)
            
            p_chunk = padded_text[start_idx:start_idx + self.n]
            c_chunk = "".join([self.processor.num_to_char.get(val) for val in c_vec])
            
            steps.append({
                "block_index": idx + 1,
                "plain_chunk": p_chunk,
                "p_vector": p_vec,
                "raw_multiplication": raw_c,
                "c_vector": c_vec,
                "cipher_chunk": c_chunk,
                "equation": f"K * {p_vec}^T = {raw_c}^T ≡ {c_vec}^T (mod {self.mod})"
            })
            start_idx += self.n
            
        ciphertext = self.processor.vector_blocks_to_text(cipher_blocks)
        
        return {
            "ciphertext": ciphertext,
            "padded_plaintext": padded_text,
            "pad_count": pad_count,
            "key": self.key,
            "dimension": self.n,
            "block_count": len(vector_blocks),
            "steps": steps
        }

    def decrypt(self, ciphertext: str) -> Dict[str, Any]:
        """
        Decrypts ciphertext string using inverse key matrix:
        P = (K^(-1) * C) mod 26 for each block vector C.
        Returns recovered plaintext and pedagogical trace.
        """
        clean_cipher = self.processor.sanitize(ciphertext)
        if len(clean_cipher) % self.n != 0:
            raise ValueError(
                f"Ciphertext length {len(clean_cipher)} is not a multiple of key size {self.n}."
            )
            
        cipher_blocks, _ = self.processor.text_to_vector_blocks(clean_cipher, self.n)
        plain_blocks: List[Vector] = []
        steps: List[Dict[str, Any]] = []
        
        start_idx = 0
        for idx, c_vec in enumerate(cipher_blocks):
            raw_p = matrix_vector_multiply(self.inverse_key, c_vec, mod=None)
            p_vec = [val % self.mod for val in raw_p]
            plain_blocks.append(p_vec)
            
            c_chunk = clean_cipher[start_idx:start_idx + self.n]
            p_chunk = "".join([self.processor.num_to_char.get(val) for val in p_vec])
            
            steps.append({
                "block_index": idx + 1,
                "cipher_chunk": c_chunk,
                "c_vector": c_vec,
                "raw_multiplication": raw_p,
                "p_vector": p_vec,
                "plain_chunk": p_chunk,
                "equation": f"K^(-1) * {c_vec}^T = {raw_p}^T ≡ {p_vec}^T (mod {self.mod})"
            })
            start_idx += self.n
            
        plaintext = self.processor.vector_blocks_to_text(plain_blocks)
        
        return {
            "plaintext": plaintext,
            "inverse_key": self.inverse_key,
            "dimension": self.n,
            "block_count": len(cipher_blocks),
            "steps": steps
        }

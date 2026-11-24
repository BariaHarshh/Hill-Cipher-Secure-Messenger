"""
Text Processing and Vector Chunking Data Structure Utilities
Uses CustomHashMap to map characters to integers modulo 26 and vice-versa.
Implements block chunking and deterministic padding with padding analysis.
"""
from typing import List, Tuple
from ds.hash_map import CustomHashMap


class TextProcessor:
    """
    Handles text sanitization, character-number bidirectional mapping via CustomHashMap,
    and vector block chunking for Hill Cipher matrix operations.
    """
    def __init__(self):
        self.char_to_num = CustomHashMap(initial_capacity=37)
        self.num_to_char = CustomHashMap(initial_capacity=37)
        self._initialize_mappings()

    def _initialize_mappings(self):
        # A = 0, B = 1, ..., Z = 25
        for i in range(26):
            char = chr(ord('A') + i)
            self.char_to_num.put(char, i)
            self.num_to_char.put(i, char)

    def sanitize(self, text: str) -> str:
        """
        Extracts uppercase letters A-Z only.
        Hill cipher operates on Z_26 alphabet.
        """
        if not text:
            return ""
        return "".join([c.upper() for c in text if c.isalpha()])

    def pad(self, text: str, block_size: int, pad_char: str = 'X') -> Tuple[str, int]:
        """
        Pads text with pad_char so its length is an exact multiple of block_size.
        Returns (padded_text, padding_count).
        """
        clean = self.sanitize(text)
        rem = len(clean) % block_size
        pad_count = 0
        if rem != 0:
            pad_count = block_size - rem
            clean += pad_char.upper() * pad_count
        return clean, pad_count

    def text_to_vector_blocks(self, text: str, block_size: int) -> Tuple[List[List[int]], int]:
        """
        Sanitizes, pads, and converts text into list of integer vectors of length `block_size`.
        Each block is a column vector representation [x_1, x_2, ..., x_n]^T.
        """
        padded_text, pad_count = self.pad(text, block_size)
        blocks = []
        for i in range(0, len(padded_text), block_size):
            chunk = padded_text[i:i + block_size]
            vector = [self.char_to_num.get(char) for char in chunk]
            blocks.append(vector)
        return blocks, pad_count

    def vector_blocks_to_text(self, blocks: List[List[int]]) -> str:
        """
        Converts integer vector blocks modulo 26 back into string using CustomHashMap.
        """
        chars = []
        for block in blocks:
            for num in block:
                val = num % 26
                char = self.num_to_char.get(val, '?')
                chars.append(char)
        return "".join(chars)

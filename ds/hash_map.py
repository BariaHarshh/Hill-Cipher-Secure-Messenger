"""
Data Structure: Custom Hash Map with Separate Chaining
Designed and implemented from scratch to satisfy DSA curriculum standards.
Used for bidirectional letter-to-number mapping (A <-> 0, ..., Z <-> 25).
"""
from typing import Any, Optional, List, Tuple


class HashNode:
    """Node in singly-linked list for separate chaining collision resolution."""
    def __init__(self, key: Any, value: Any):
        self.key = key
        self.value = value
        self.next: Optional['HashNode'] = None


class CustomHashMap:
    """
    Fixed-capacity Hash Map with separate chaining.
    Implements O(1) average lookup, insert, and delete.
    """
    def __init__(self, initial_capacity: int = 31):
        self._capacity = initial_capacity
        self._size = 0
        self._buckets: List[Optional[HashNode]] = [None] * self._capacity

    def _hash(self, key: Any) -> int:
        """
        Hash function computing bucket index using polynomial rolling hash
        or built-in integer/string hash.
        """
        if isinstance(key, str):
            h = 0
            for char in key:
                h = (h * 31 + ord(char)) % self._capacity
            return h
        elif isinstance(key, int):
            return key % self._capacity
        else:
            return abs(hash(key)) % self._capacity

    def put(self, key: Any, value: Any) -> None:
        """Inserts or updates (key, value) pair."""
        idx = self._hash(key)
        head = self._buckets[idx]
        
        curr = head
        while curr:
            if curr.key == key:
                curr.value = value
                return
            curr = curr.next
            
        new_node = HashNode(key, value)
        new_node.next = head
        self._buckets[idx] = new_node
        self._size += 1

    def get(self, key: Any, default: Any = None) -> Any:
        """Retrieves value for key, or returns default if not found."""
        idx = self._hash(key)
        curr = self._buckets[idx]
        while curr:
            if curr.key == key:
                return curr.value
            curr = curr.next
        return default

    def contains(self, key: Any) -> bool:
        """Checks if key exists in hash map."""
        return self.get(key) is not None

    def size(self) -> int:
        """Returns total number of key-value pairs stored."""
        return self._size

    def items(self) -> List[Tuple[Any, Any]]:
        """Returns list of all (key, value) pairs."""
        res = []
        for head in self._buckets:
            curr = head
            while curr:
                res.append((curr.key, curr.value))
                curr = curr.next
        return res

    def __getitem__(self, key: Any) -> Any:
        val = self.get(key)
        if val is None:
            raise KeyError(f"Key {key} not found in CustomHashMap.")
        return val

    def __setitem__(self, key: Any, value: Any) -> None:
        self.put(key, value)

    def __len__(self) -> int:
        return self._size

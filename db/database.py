"""
Database Access Object (DAO) for Hill Cipher Secure Messenger
Uses SQLite3 and complies with handbook guidelines:
Stores users, keys with linear algebra attributes, and messages (CIPHERTEXT ONLY).
"""
import sqlite3
import os
import json
import hashlib
import secrets
from typing import List, Dict, Any, Optional, Tuple
from contextlib import contextmanager


class Database:
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            # Default to messenger.db in the db directory
            base_dir = os.path.dirname(os.path.abspath(__file__))
            self.db_path = os.path.join(base_dir, "messenger.db")
        else:
            self.db_path = db_path
            
        self.init_db()

    @contextmanager
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
        finally:
            conn.close()

    def init_db(self):
        """Executes schema.sql to ensure tables exist."""
        schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")
        with open(schema_path, "r", encoding="utf-8") as f:
            schema_sql = f.read()
            
        with self.get_connection() as conn:
            conn.executescript(schema_sql)
            conn.commit()

    # ---------------- USER AUTHENTICATION ---------------- #
    @staticmethod
    def _hash_password(password: str, salt_hex: Optional[str] = None) -> Tuple[str, str]:
        """Hashes password using PBKDF2-HMAC-SHA256 with 100,000 iterations."""
        if salt_hex is None:
            salt = secrets.token_bytes(16)
            salt_hex = salt.hex()
        else:
            salt = bytes.fromhex(salt_hex)
            
        key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100000)
        return key.hex(), salt_hex

    def register_user(self, username: str, password: str, full_name: str) -> Tuple[bool, str, Optional[int]]:
        """Registers a new user. Returns (success, message, user_id)."""
        username = username.strip().lower()
        if not username or not password:
            return False, "Username and password cannot be empty.", None
            
        pwd_hash, salt_hex = self._hash_password(password)
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO users (username, password_hash, salt, full_name)
                    VALUES (?, ?, ?, ?)
                    """,
                    (username, pwd_hash, salt_hex, full_name.strip())
                )
                conn.commit()
                return True, "User registered successfully.", cursor.lastrowid
        except sqlite3.IntegrityError:
            return False, f"Username '{username}' already exists.", None

    def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticates user. Returns user dict if credentials match, else None."""
        username = username.strip().lower()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            row = cursor.fetchone()
            if not row:
                return None
                
            pwd_hash, _ = self._hash_password(password, row["salt"])
            if pwd_hash == row["password_hash"]:
                return dict(row)
            return None

    def get_all_users(self) -> List[Dict[str, Any]]:
        """Returns all registered users (excluding sensitive password hashes)."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, full_name, created_at FROM users ORDER BY username ASC")
            return [dict(row) for row in cursor.fetchall()]

    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, full_name, created_at FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    # ---------------- KEY MANAGEMENT ---------------- #
    def save_key(
        self,
        user_id: int,
        key_name: str,
        dimension: int,
        matrix: List[List[int]],
        inverse_matrix: List[List[int]],
        determinant: int,
        det_mod26: int
    ) -> int:
        """Stores key matrix and its mathematical properties securely."""
        matrix_json = json.dumps(matrix)
        inv_json = json.dumps(inverse_matrix)
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO keys (user_id, key_name, dimension, matrix_json, inverse_matrix_json, determinant, det_mod26)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (user_id, key_name, dimension, matrix_json, inv_json, determinant, det_mod26)
            )
            conn.commit()
            return cursor.lastrowid

    def get_user_keys(self, user_id: int) -> List[Dict[str, Any]]:
        """Returns list of keys owned by user."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM keys WHERE user_id = ? ORDER BY id DESC", (user_id,))
            rows = cursor.fetchall()
            keys = []
            for r in rows:
                k = dict(r)
                k["matrix"] = json.loads(k["matrix_json"])
                k["inverse_matrix"] = json.loads(k["inverse_matrix_json"])
                keys.append(k)
            return keys

    def get_key_by_id(self, key_id: int) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM keys WHERE id = ?", (key_id,))
            row = cursor.fetchone()
            if not row:
                return None
            k = dict(row)
            k["matrix"] = json.loads(k["matrix_json"])
            k["inverse_matrix"] = json.loads(k["inverse_matrix_json"])
            return k

    # ---------------- MESSAGING (CIPHERTEXT ONLY) ---------------- #
    def send_message(
        self,
        sender_id: int,
        receiver_id: int,
        key_id: int,
        ciphertext: str,
        pad_count: int = 0
    ) -> int:
        """
        Stores encrypted message.
        CRITICAL HANDBOOK REQUIREMENT: Stored data contains CIPHERTEXT ONLY.
        Plaintext is never written to disk or database.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO messages (sender_id, receiver_id, key_id, ciphertext, pad_count)
                VALUES (?, ?, ?, ?, ?)
                """,
                (sender_id, receiver_id, key_id, ciphertext, pad_count)
            )
            conn.commit()
            return cursor.lastrowid

    def get_inbox_messages(self, user_id: int) -> List[Dict[str, Any]]:
        """Retrieves messages received by the user."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT m.*, u.username as sender_username, u.full_name as sender_name,
                       k.key_name, k.dimension, k.matrix_json, k.inverse_matrix_json
                FROM messages m
                JOIN users u ON m.sender_id = u.id
                JOIN keys k ON m.key_id = k.id
                WHERE m.receiver_id = ?
                ORDER BY m.timestamp DESC
                """,
                (user_id,)
            )
            rows = cursor.fetchall()
            messages = []
            for r in rows:
                item = dict(r)
                item["matrix"] = json.loads(item["matrix_json"])
                item["inverse_matrix"] = json.loads(item["inverse_matrix_json"])
                messages.append(item)
            return messages

    def get_sent_messages(self, user_id: int) -> List[Dict[str, Any]]:
        """Retrieves messages sent by the user."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT m.*, u.username as receiver_username, u.full_name as receiver_name,
                       k.key_name, k.dimension, k.matrix_json
                FROM messages m
                JOIN users u ON m.receiver_id = u.id
                JOIN keys k ON m.key_id = k.id
                WHERE m.sender_id = ?
                ORDER BY m.timestamp DESC
                """,
                (user_id,)
            )
            rows = cursor.fetchall()
            messages = []
            for r in rows:
                item = dict(r)
                item["matrix"] = json.loads(item["matrix_json"])
                messages.append(item)
            return messages

    def mark_message_as_read(self, message_id: int):
        with self.get_connection() as conn:
            conn.execute("UPDATE messages SET is_read = 1 WHERE id = ?", (message_id,))
            conn.commit()

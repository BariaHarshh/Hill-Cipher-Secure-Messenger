"""
Unit Tests for Data Structures (DSA) and Database Integration
Validates CustomHashMap, TextProcessor, and SQLite CRUD operations.
"""
import pytest
import os
import tempfile
from ds.hash_map import CustomHashMap
from ds.text_processor import TextProcessor
from db.database import Database


class TestCustomHashMap:
    def test_insert_and_lookup(self):
        hmap = CustomHashMap(initial_capacity=11)
        hmap.put("A", 0)
        hmap.put("B", 1)
        hmap.put("Z", 25)
        
        assert hmap.get("A") == 0
        assert hmap.get("B") == 1
        assert hmap.get("Z") == 25
        assert hmap.get("UNKNOWN", -1) == -1
        assert len(hmap) == 3

    def test_collision_handling(self):
        """Forces collision with a small capacity map to test chaining."""
        small_map = CustomHashMap(initial_capacity=3)
        small_map.put("key1", 100)
        small_map.put("key2", 200)
        small_map.put("key3", 300)
        small_map.put("key4", 400)
        
        assert small_map.get("key1") == 100
        assert small_map.get("key2") == 200
        assert small_map.get("key3") == 300
        assert small_map.get("key4") == 400
        assert len(small_map) == 4

    def test_overwrite_existing_key(self):
        hmap = CustomHashMap()
        hmap.put("alpha", 1)
        hmap.put("alpha", 99)
        assert hmap.get("alpha") == 99
        assert len(hmap) == 1


class TestTextProcessor:
    def test_bidirectional_mapping(self):
        proc = TextProcessor()
        assert proc.char_to_num.get('A') == 0
        assert proc.char_to_num.get('Z') == 25
        assert proc.num_to_char.get(0) == 'A'
        assert proc.num_to_char.get(25) == 'Z'

    def test_padding_and_chunking(self):
        proc = TextProcessor()
        text = "HELLO"
        blocks, pad_count = proc.text_to_vector_blocks(text, block_size=2)
        assert pad_count == 1
        assert len(blocks) == 3  # HE, LL, OX
        assert blocks[0] == [ord('H') - 65, ord('E') - 65]
        
        recovered_str = proc.vector_blocks_to_text(blocks)
        assert recovered_str == "HELLOX"


class TestDatabaseIntegration:
    @pytest.fixture
    def test_db(self):
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            temp_db_path = f.name
        db = Database(temp_db_path)
        yield db
        if os.path.exists(temp_db_path):
            os.remove(temp_db_path)

    def test_user_registration_and_authentication(self, test_db):
        ok, msg, uid = test_db.register_user("testuser", "secretpass", "Test User")
        assert ok is True
        assert uid is not None

        # Authenticate with correct password
        user = test_db.authenticate_user("testuser", "secretpass")
        assert user is not None
        assert user["username"] == "testuser"

        # Authenticate with incorrect password
        assert test_db.authenticate_user("testuser", "wrongpass") is None

    def test_keys_and_ciphertext_only_storage(self, test_db):
        _, _, uid1 = test_db.register_user("user1", "pwd", "User One")
        _, _, uid2 = test_db.register_user("user2", "pwd", "User Two")

        # Save key
        key_id = test_db.save_key(
            user_id=uid1,
            key_name="Test Key",
            dimension=2,
            matrix=[[3, 3], [2, 5]],
            inverse_matrix=[[15, 17], [20, 9]],
            determinant=9,
            det_mod26=9
        )
        assert key_id is not None

        # Send message (stores ciphertext ONLY)
        msg_id = test_db.send_message(
            sender_id=uid1,
            receiver_id=uid2,
            key_id=key_id,
            ciphertext="HIKROV",
            pad_count=0
        )
        assert msg_id is not None

        # Check inbox of receiver
        inbox = test_db.get_inbox_messages(uid2)
        assert len(inbox) == 1
        assert inbox[0]["ciphertext"] == "HIKROV"
        assert inbox[0]["sender_username"] == "user1"

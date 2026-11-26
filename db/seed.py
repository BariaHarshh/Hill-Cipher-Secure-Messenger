"""
Seed script to populate initial sample users, valid keys, and encrypted messages.
Enables instant demo for faculty evaluation without manual account setup.
"""
import sys
import os

# Add root directory to python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from db.database import Database
from math_engine.core_matrix import check_key_validity
from math_engine.hill_cipher import HillCipher


def seed_database():
    db = Database()
    
    # 1. Create Users: Harsh, Archit, Meet, Minhal
    users_data = [
        ("harsh", "harsh123", "Harsh (Math Lead)"),
        ("archit", "archit123", "Archit (Data Lead)"),
        ("meet", "meet123", "Meet (Systems Lead)"),
        ("minhal", "minhal123", "Minhal (Analyst)")
    ]
    
    user_ids = {}
    for username, pwd, name in users_data:
        ok, msg, uid = db.register_user(username, pwd, name)
        if not ok:
            # User already exists, retrieve ID
            u = db.authenticate_user(username, pwd)
            user_ids[username] = u["id"]
        else:
            user_ids[username] = uid
            
    print(f"Users created/loaded: {user_ids}")
    
    # 2. Add Pre-verified Keys
    sample_keys = [
        ("2x2 Standard Invertible Key", [[3, 3], [2, 5]], 2),
        ("3x3 Hill Classic Invertible Key", [[6, 24, 1], [13, 16, 10], [20, 17, 15]], 3),
        ("4x4 High-Dimension Key", [[3, 12, 8, 14], [20, 11, 5, 11], [11, 6, 21, 8], [22, 21, 20, 2]], 4)
    ]
    
    created_keys = {}
    for user_name in ["harsh", "archit"]:
        uid = user_ids[user_name]
        for name, mat, dim in sample_keys:
            is_valid, reason, diag = check_key_validity(mat, 26)
            if is_valid:
                k_id = db.save_key(
                    user_id=uid,
                    key_name=f"{user_name.capitalize()}'s {name}",
                    dimension=dim,
                    matrix=mat,
                    inverse_matrix=diag["inverse_matrix"],
                    determinant=diag["det_raw"],
                    det_mod26=diag["det_mod"]
                )
                created_keys[f"{user_name}_{dim}"] = k_id
                
    print(f"Sample keys inserted: {len(created_keys)} keys")
    
    # 3. Seed Sample Encrypted Messages (CIPHERTEXT ONLY)
    # Harsh sends Archit a 200+ character message demonstrating the handbook requirement!
    msg_200 = (
        "LINEAR ALGEBRA IS THE FOUNDATION OF MODERN COMPUTING AND INFORMATION SECURITY. "
        "IN BLOCK CIPHERS LIKE THE HILL CIPHER AND AES, INVERTIBLE MATRICES PERFORM DETERMINISTIC "
        "LINEAR TRANSFORMATIONS OVER FINITE FIELDS."
    )
    
    harsh_key_id = created_keys["harsh_2"]
    k_data = db.get_key_by_id(harsh_key_id)
    cipher_engine = HillCipher(k_data["matrix"])
    enc_res = cipher_engine.encrypt(msg_200)
    
    # Save to database (Stores ciphertext ONLY)
    db.send_message(
        sender_id=user_ids["harsh"],
        receiver_id=user_ids["archit"],
        key_id=harsh_key_id,
        ciphertext=enc_res["ciphertext"],
        pad_count=enc_res["pad_count"]
    )
    
    # Archit sends Harsh a 3x3 encrypted message
    archit_key_id = created_keys["archit_3"]
    k_data3 = db.get_key_by_id(archit_key_id)
    cipher_engine3 = HillCipher(k_data3["matrix"])
    enc_res3 = cipher_engine3.encrypt("RETRIEVED CIPHERTEXT AND CONFIRMED VECTOR SUBSPACE PROPERTIES")
    
    db.send_message(
        sender_id=user_ids["archit"],
        receiver_id=user_ids["harsh"],
        key_id=archit_key_id,
        ciphertext=enc_res3["ciphertext"],
        pad_count=enc_res3["pad_count"]
    )
    
    print("Sample messages encrypted and stored (ciphertext only). Seed complete!")


if __name__ == "__main__":
    seed_database()

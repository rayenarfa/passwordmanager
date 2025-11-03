"""
Encryption and decryption utilities
"""

import os
import json
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import config


def derive_key_from_password(password: str, salt: bytes) -> bytes:
    """Derive encryption key from password using PBKDF2"""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=config.PBKDF2_ITERATIONS,
        backend=default_backend()
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return key


def create_cipher_suite(master_password: str, salt: bytes = None) -> tuple:
    """
    Create a cipher suite for encryption/decryption
    
    Returns:
        tuple: (cipher_suite, salt)
    """
    if salt is None:
        salt = os.urandom(config.SALT_SIZE)
    
    key = derive_key_from_password(master_password, salt)
    cipher_suite = Fernet(key)
    return cipher_suite, salt


def encrypt_data(data: dict, master_password: str, salt: bytes = None) -> bytes:
    """
    Encrypt data dictionary
    
    Returns:
        bytes: Encrypted data with salt prepended (salt + encrypted_payload)
    """
    cipher_suite, salt = create_cipher_suite(master_password, salt)
    
    data_json = json.dumps(data)
    encrypted_payload = cipher_suite.encrypt(data_json.encode())
    encrypted_data = salt + encrypted_payload
    
    return encrypted_data


def decrypt_data(encrypted_data: bytes, master_password: str) -> dict:
    """
    Decrypt data from bytes
    
    Returns:
        dict: Decrypted data dictionary
        
    Raises:
        Exception: If decryption fails (wrong password or corrupted data)
    """
    if len(encrypted_data) < config.SALT_SIZE:
        raise ValueError("Invalid encrypted data: too short")
    
    salt = encrypted_data[:config.SALT_SIZE]
    encrypted_payload = encrypted_data[config.SALT_SIZE:]
    
    cipher_suite, _ = create_cipher_suite(master_password, salt)
    decrypted_data = cipher_suite.decrypt(encrypted_payload)
    data = json.loads(decrypted_data.decode())
    
    return data


def load_from_file(file_path: str, master_password: str) -> dict:
    """Load and decrypt data from file"""
    with open(file_path, 'rb') as f:
        encrypted_data = f.read()
    return decrypt_data(encrypted_data, master_password)


def save_to_file(file_path: str, data: dict, master_password: str, existing_salt: bytes = None):
    """Encrypt and save data to file"""
    encrypted_data = encrypt_data(data, master_password, existing_salt)
    with open(file_path, 'wb') as f:
        f.write(encrypted_data)


def get_salt_from_file(file_path: str) -> bytes:
    """Extract salt from existing encrypted file"""
    if not os.path.exists(file_path):
        return None
    
    with open(file_path, 'rb') as f:
        encrypted_data = f.read()
    
    if len(encrypted_data) < config.SALT_SIZE:
        return None
    
    return encrypted_data[:config.SALT_SIZE]




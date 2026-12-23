
import os
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


# ==========================================
# SECUREVAULT CONFIGURATION
# ==========================================

MAGIC = b"SVLT"
VERSION = b"\x01"

SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32

ITERATIONS = 600_000

HEADER_SIZE = 4 + 1 + SALT_SIZE + NONCE_SIZE

MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


# ==========================================
# PASSWORD VALIDATION
# ==========================================

def validate_password(password):

    if not isinstance(password, str):
        raise ValueError("Password must be text.")

    if not password.strip():
        raise ValueError("Password cannot be empty.")

    if len(password) > 1024:
        raise ValueError("Password is too long.")


# ==========================================
# KEY DERIVATION
# ==========================================

def derive_key(password, salt):

    validate_password(password)

    kdf = PBKDF2HMAC(
        algorithm=SHA256(),
        length=KEY_SIZE,
        salt=salt,
        iterations=ITERATIONS
    )

    return kdf.derive(password.encode("utf-8"))


# ==========================================
# FILE ENCRYPTION
# ==========================================

def encrypt_file(input_path, output_path, password):

    validate_password(password)

    input_path = Path(input_path)
    output_path = Path(output_path)

    if not input_path.is_file():
        raise FileNotFoundError("Input file does not exist.")

    if input_path.resolve() == output_path.resolve():
        raise ValueError("Input and output files must be different.")

    if output_path.exists():
        raise FileExistsError("Output file already exists.")

    if input_path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("File exceeds the 50 MB limit.")

    plaintext = input_path.read_bytes()

    # Generate random salt and nonce
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)

    # Derive encryption key
    key = derive_key(password, salt)

    # Initialize AES-256-GCM
    aesgcm = AESGCM(key)

    # Construct authenticated header
    header = MAGIC + VERSION + salt + nonce

    # Encrypt data
    ciphertext = aesgcm.encrypt(
        nonce,
        plaintext,
        header
    )

    # Save encrypted output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(header + ciphertext)

    return output_path


# ==========================================
# FILE DECRYPTION
# ==========================================

def decrypt_file(input_path, output_path, password):

    validate_password(password)

    input_path = Path(input_path)
    output_path = Path(output_path)

    if not input_path.is_file():
        raise FileNotFoundError("Encrypted file does not exist.")

    if input_path.resolve() == output_path.resolve():
        raise ValueError("Input and output files must be different.")

    if output_path.exists():
        raise FileExistsError("Output file already exists.")

    if input_path.stat().st_size > MAX_FILE_SIZE + HEADER_SIZE + 16:
        raise ValueError("Encrypted file exceeds the allowed size.")

    encrypted_data = input_path.read_bytes()

    if len(encrypted_data) < HEADER_SIZE + 16:
        raise ValueError("Invalid or corrupted encrypted file.")

    # Read header
    magic = encrypted_data[:4]
    version = encrypted_data[4:5]

    if magic != MAGIC:
        raise ValueError("Invalid SecureVault file format.")

    if version != VERSION:
        raise ValueError("Unsupported file version.")

    # Extract salt and nonce
    salt_start = 5
    salt_end = salt_start + SALT_SIZE

    salt = encrypted_data[salt_start:salt_end]
    nonce = encrypted_data[salt_end:HEADER_SIZE]

    ciphertext = encrypted_data[HEADER_SIZE:]

    # Derive key using supplied password
    key = derive_key(password, salt)

    aesgcm = AESGCM(key)

    try:
        plaintext = aesgcm.decrypt(
            nonce,
            ciphertext,
            encrypted_data[:HEADER_SIZE]
        )

    except InvalidTag:
        raise ValueError(
            "Incorrect password or encrypted file has been modified."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(plaintext)

    return output_path

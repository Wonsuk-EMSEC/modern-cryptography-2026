"""Part03 reuses Part02's hybrid-encryption implementation.

Extend encrypt_file in part02/starter/encryption.py to support every recipient;
this module exposes the same functions without a second implementation.
"""
from labs.lab05.part02.starter.encryption import (
    decrypt_file, encrypt_file, extract_session_key,
)

__all__ = ["encrypt_file", "decrypt_file", "extract_session_key"]

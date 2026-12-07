"""Load student functions from the Part that owns each implementation.

This adapter contains no cryptographic exercise implementation. Part03 reuses
Part02's functions; completing an earlier Part also supplies later Parts.
"""
from __future__ import annotations
from importlib import import_module
from types import SimpleNamespace

STUDENT_MODULES = {
    1: "labs.lab05.part01.starter.keys",
    2: "labs.lab05.part02.starter.encryption",
    3: "labs.lab05.part03.starter.recipients",
    4: "labs.lab05.part04.starter.signatures",
    5: "labs.lab05.part05.starter.messages",
    6: "labs.lab05.part06.starter.substitution",
    7: "labs.lab05.part07.starter.trust",
    8: "labs.lab05.part08.starter.revocation",
}

PART_FUNCTIONS = {
    1: ('create_identity', 'export_public_key', 'import_key', 'primary_fingerprints'),
    2: ('encrypt_file', 'decrypt_file', 'extract_session_key', 'decrypt_with_session_key'),
    3: (),
    4: ('sign_detached', 'verified_signer', 'verify_pinned'),
    5: ('sign_encrypt', 'decrypt_verify'),
    6: ('recipient_matches',),
    7: ('certify_key', 'set_ownertrust', 'key_validity'),
    8: ('apply_revocation', 'export_secret_key'),
}


def load_implementation() -> SimpleNamespace:
    functions = {}
    for number, module_name in STUDENT_MODULES.items():
        module = import_module(module_name)
        for name in PART_FUNCTIONS[number]:
            functions[name] = getattr(module, name)
    return SimpleNamespace(**functions)

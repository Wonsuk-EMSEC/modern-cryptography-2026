"""Part05 student TODOs; execute inside the course Docker image.

Use labs.lab05.common.run_gpg with the supplied isolated practice keyring.
The wrapper supplies the runtime passphrase without putting it in source code.
"""
from __future__ import annotations
from pathlib import Path
from labs.lab05.common import run_gpg, status_records


def sign_encrypt(home: Path, signer: str, recipients: list[str], source: Path,
                 destination: Path, *, allow_untrusted: bool = False) -> None:
    """Part05: produce one inline signed-and-encrypted OpenPGP message.

    Use SHA256, AES256, no compression and binary output. Do not substitute a
    separate signature or wrap a signature file as ordinary literal content.
    """
    # TODO: Combine signing and encryption with explicit signer/recipient keys.
    raise NotImplementedError("Part05: sign and encrypt")


def decrypt_verify(home: Path, source: Path, destination: Path,
                   expected_primary: str) -> bool:
    """Part05: publish plaintext only after decryption AND pinned verification.

    Return False for unsigned messages, wrong signers, invalid/expired/revoked
    signatures or failed integrity checks. Rejected content must not overwrite
    an existing destination; remove temporary unauthenticated output.
    """
    # TODO: Check decryption integrity, exactly one signature and primary pin.
    raise NotImplementedError("Part05: decrypt and authenticate")

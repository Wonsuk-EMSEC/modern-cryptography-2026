"""Part02 student TODOs; execute inside the course Docker image.

Use labs.lab05.common.run_gpg with the supplied isolated practice keyring.
The wrapper supplies the runtime passphrase without putting it in source code.
"""
from __future__ import annotations
from pathlib import Path
from labs.lab05.common import run_gpg, status_records


def encrypt_file(home: Path, recipients: list[str], source: Path, destination: Path,
                 *, armor: bool = False, allow_untrusted: bool = False) -> None:
    """Parts02–03: AES256 hybrid encryption, no compression, all recipients.

    Reject an empty recipient list with ValueError. Default to binary output.
    Default trust policy is PGP. An explicit allow_untrusted=True models a
    Part06 attack override; it never authenticates the recipient's identity.
    Normal recipients are independently pinned and locally certified first.
    """
    # TODO: Select each full fingerprint, the data cipher and output format.
    raise NotImplementedError("Parts02–03: hybrid encryption")


def decrypt_file(home: Path, source: Path, destination: Path) -> None:
    """Part02: decrypt; publish plaintext only after integrity checks succeed.

    Propagate GpgError on rejection, preserving a pre-existing output file.
    """
    # TODO: Decrypt to a temporary output and publish only after success.
    raise NotImplementedError("Part02: authenticated decryption")


def extract_session_key(home: Path, ciphertext: Path) -> str:
    """Part02: recover this practice message's algorithm-prefixed session key.

    Return the SESSION_KEY status value, e.g. an algorithm identifier followed
    by hexadecimal material. Do not print it, retain raw stderr, or log it.
    """
    # TODO: Ask GnuPG to decrypt and report the session key; validate success.
    raise NotImplementedError("Part02: runtime-only session-key extraction")


def decrypt_with_session_key(home: Path, key: str, source: Path, destination: Path) -> None:
    """Part02: decrypt in a keyring without private keys using only this key.

    Pass the override via --override-session-key-fd and input_data rather than
    a command-line secret; publish only after integrity verification succeeds.
    """
    # TODO: Supply the key through standard input, not a source-code constant.
    raise NotImplementedError("Part02: session-key-only decryption")

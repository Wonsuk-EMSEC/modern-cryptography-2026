"""Part04 student TODOs; execute inside the course Docker image.

Use labs.lab05.common.run_gpg with the supplied isolated practice keyring.
The wrapper supplies the runtime passphrase without putting it in source code.
"""
from __future__ import annotations
from pathlib import Path
from labs.lab05.common import run_gpg, status_records


def sign_detached(home: Path, signer: str, source: Path, signature: Path) -> None:
    """Part04: create a binary detached SHA256 signature with the selected key."""
    # TODO: Select the signer by full primary fingerprint and create the signature.
    raise NotImplementedError("Part04: detached signature")


def verified_signer(home: Path, signature: Path, source: Path) -> str | None:
    """Part04: return exactly one valid signer's primary fingerprint or None.

    Inspect process status and machine records. Reject missing, bad, expired,
    revoked or ambiguous signatures. Attribute signing subkeys to their primary.
    An unestablished signer identity does not invalidate the signature math.
    """
    # TODO: Fail closed; GOODSIG text and short key IDs do not identify a person.
    raise NotImplementedError("Part04: signature verification")


def verify_pinned(home: Path, signature: Path, source: Path, expected_primary: str) -> bool:
    """Parts04/06: combine signature verification with an independent full pin."""
    # TODO: Authenticate the verified primary against the external expected key.
    raise NotImplementedError("Part04: independently pinned signer")

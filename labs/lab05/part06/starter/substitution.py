"""Part06 student TODOs; execute inside the course Docker image.

Use labs.lab05.common.run_gpg with the supplied isolated practice keyring.
The wrapper supplies the runtime passphrase without putting it in source code.
"""
from __future__ import annotations
from pathlib import Path
from labs.lab05.common import run_gpg, status_records


def recipient_matches(home: Path, expected_primary: str) -> bool:
    """Part06: check a full independent recipient pin BEFORE encrypting.

    Inspect primary fingerprints in the candidate keyring. A matching UID or
    short key ID is insufficient. Encryption must then select the pinned key
    by that exact fingerprint rather than searching for its displayed name.
    """
    # TODO: Reject malformed pins and check the candidate key's primary identity.
    raise NotImplementedError("Part06: recipient fingerprint verification")

"""Part08 student TODOs; execute inside the course Docker image.

Use labs.lab05.common.run_gpg with the supplied isolated practice keyring.
The wrapper supplies the runtime passphrase without putting it in source code.
"""
from __future__ import annotations
from pathlib import Path
from labs.lab05.common import run_gpg, status_records


def apply_revocation(home: Path, certificate: Path) -> None:
    """Part08: import the distributed revocation certificate and update state."""
    # TODO: Apply the certificate to this observer, not every actor automatically.
    raise NotImplementedError("Part08: revocation distribution")


def export_secret_key(home: Path, fingerprint: str, destination: Path) -> None:
    """Part08 ONLY: export only the practice encryption subkey for compromise.

    Select the sole RSA encryption subkey and use a secret-subkey export; the
    primary signing/certification secret must remain an unusable dummy.
    The export remains passphrase protected. The experiment explicitly grants
    the attacker its passphrase/unlocked material as well; a protected key file
    alone is a different threat model. Never use real or instructor keys.
    """
    # TODO: Export only the exact encryption subkey (not the primary secret).
    raise NotImplementedError("Part08: controlled private-key compromise")

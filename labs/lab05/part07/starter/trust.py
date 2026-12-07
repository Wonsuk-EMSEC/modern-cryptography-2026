"""Part07 student TODOs; execute inside the course Docker image.

Use labs.lab05.common.run_gpg with the supplied isolated practice keyring.
The wrapper supplies the runtime passphrase without putting it in source code.
"""
from __future__ import annotations
from pathlib import Path
from labs.lab05.common import run_gpg, status_records


def certify_key(home: Path, certifier: str, subject: str, *, local: bool = False) -> None:
    """Part07: certify a subject after independently verifying its fingerprint.

    Both fingerprints are full primary fingerprints; the certifier's private
    key is present locally and the subject's fingerprint was checked separately.
    local=True creates a non-exportable local certification for this user's
    own decision. The default creates an exportable certification that another
    user can receive. Ordinary certifications do not delegate ownertrust.
    """
    # TODO: Certify the subject with the explicit certification key.
    raise NotImplementedError("Part07: key certification")


def set_ownertrust(home: Path, fingerprint: str, level: str) -> None:
    """Part07: set unknown/never/marginal/full introducer trust and rebuild trustdb.

    Do not give an introducer ultimate trust. Ownertrust stays local: exporting
    the public certificate does not export this setting. Unknown and explicitly
    never-trusted are distinct settings; neither establishes a trust path.
    """
    # TODO: Import the selected ownertrust record and recompute the PGP trustdb.
    raise NotImplementedError("Part07: local ownertrust")


def key_validity(home: Path, fingerprint: str) -> str:
    """Part07: return the primary pub record's validity code from --with-colons."""
    # TODO: Obtain computed key validity rather than returning ownertrust.
    raise NotImplementedError("Part07: computed key validity")

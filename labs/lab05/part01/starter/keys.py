"""Part01 student TODOs; execute inside the course Docker image.

Use labs.lab05.common.run_gpg with the supplied isolated practice keyring.
The wrapper supplies the runtime passphrase without putting it in source code.
"""
from __future__ import annotations
from pathlib import Path
from labs.lab05.common import run_gpg, status_records


def create_identity(home: Path, uid: str) -> str:
    """Part01: create an RSA3072 cert/sign primary and RSA3072 encryption subkey.

    Expire both after one day. Return the full primary fingerprint reported by
    KEY_CREATED; the primary key alone must not be used as an encryption key.
    The wrapper supplies the practice passphrase; do not disable protection.
    Its explicit AES256/SHA256/Uncompressed key preferences omit AEAD so that
    these generated v4 recipients use the laboratory's SEIPD-v1 profile.
    """
    # TODO: Generate the primary, obtain its fingerprint, then add its subkey.
    raise NotImplementedError("Part01: protected primary key and encryption subkey")


def export_public_key(home: Path, signer: str, destination: Path) -> None:
    """Part01: export only the selected public key as ASCII armor."""
    # TODO: Write the selected public certificate, never its secret material.
    raise NotImplementedError("Part01: public-key export")


def import_key(home: Path, source: Path) -> None:
    """Part01: import the explicitly supplied OpenPGP file into this keyring."""
    # TODO: Import and propagate a process failure.
    raise NotImplementedError("Part01: public-key import")


def primary_fingerprints(listing: bytes) -> list[str]:
    """Part01: parse primary fpr records from --with-colons key listings.

    Preserve primary-key order and exclude subkey fingerprints. The fingerprint
    occupies field 10 of an fpr record. A UID or short key ID proves no identity.
    """
    # TODO: Associate each fingerprint with its preceding pub or sub record.
    raise NotImplementedError("Part01: primary-key fingerprints")

"""Prepare public exchange files and container-private practice identities."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import secrets
import shutil
import tempfile
from .common import DEFAULT_WORKSPACE, configure_home, stop_agent

IDENTITIES = {
    "alice": "Alice <alice@lab05.test>",
    "bob": "Bob <bob@lab05.test>",
    "charlie": "Charlie <charlie@lab05.test>",
    "eve": "Bob <bob@lab05.test>",
}


def prepare_workspace(output: Path, implementation=None) -> dict:
    """Call Part01 student operations; never ship fixed passwords or private keys."""
    if implementation is None:
        from .student import load_implementation
        implementation = load_implementation()
    output = output.resolve()
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    private_root = None
    homes = []
    try:
        private_parent = Path("/tmp/course-lab05")
        private_parent.mkdir(mode=0o700, exist_ok=True)
        private_root = Path(tempfile.mkdtemp(prefix="session-", dir=private_parent))
        (output / "exchange/public").mkdir(parents=True)
        (private_root / "revocations").mkdir(mode=0o700)
        manifest = {"schema_version": 2, "private_root": str(private_root), "actors": {}}
        for name, uid in IDENTITIES.items():
            home = private_root / "actors" / name
            homes.append(home)
            configure_home(home, secrets.token_urlsafe(24))
            fingerprint = implementation.create_identity(home, uid)
            public_key = Path("exchange/public") / f"{name}.asc"
            implementation.export_public_key(home, fingerprint, output / public_key)
            certificate = home / "openpgp-revocs.d" / (fingerprint + ".rev")
            armored = certificate.read_text(encoding="utf-8")
            marker = ":-----BEGIN PGP PUBLIC KEY BLOCK-----"
            if marker not in armored:
                raise RuntimeError("Unexpected automatic revocation certificate format")
            revocation = private_root / "revocations" / f"{name}.asc"
            revocation.write_text(armored.replace(marker, marker[1:], 1), encoding="utf-8")
            revocation.chmod(0o600)
            manifest["actors"][name] = {
                "fingerprint": fingerprint, "uid": uid, "home": str(home),
                "public_key": public_key.as_posix(), "revocation": str(revocation),
            }
        (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        return manifest
    except BaseException:
        for home in homes:
            if home.exists():
                stop_agent(home)
        if private_root is not None:
            shutil.rmtree(private_root)
        shutil.rmtree(output)
        raise
    finally:
        for home in homes:
            if home.exists():
                stop_agent(home)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_WORKSPACE)
    args = parser.parse_args()
    try:
        prepare_workspace(args.output)
    except FileExistsError:
        parser.exit(2, "Workspace already exists; choose a fresh --output directory.\n")
    except NotImplementedError as error:
        parser.exit(1, f"Complete Part01 before setup: {error}\n")
    print(f"Practice exchange created: {args.output}")
    print("Four passphrase-protected RSA identities remain in container-private /tmp.")
    print("Keys expire in one day; recreate fixtures after the container is replaced.")


if __name__ == "__main__":
    main()

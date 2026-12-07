"""GnuPG process plumbing shared by the exercises and their checks.

Cryptographic operations belong in each Part's starter directory. These helpers keep
practice keyrings separate from personal configuration and parse status lines.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parent
DEFAULT_WORKSPACE = ROOT / "output" / "checker"
LEGACY_KEY_PREFERENCES = "AES256 SHA256 Uncompressed"


class GpgError(RuntimeError):
    def __init__(self, result: subprocess.CompletedProcess[bytes]):
        super().__init__(f"GnuPG exited with status {result.returncode}")
        self.result = result


def configure_home(home: Path, passphrase: str | None = None) -> Path:
    """Create a private actor home and optionally store its runtime passphrase.

    The passphrase file stays beside the secret keyring, outside the shared
    exchange directory. It supplies unattended GnuPG calls without placing a
    secret in command arguments or consuming the command's input stream.
    """
    home = home.resolve()
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    home.chmod(0o700)
    if passphrase is not None:
        if not isinstance(passphrase, str) or any(char in passphrase for char in "\r\n\0"):
            raise ValueError("The practice passphrase must be one text line")
        path = home / ".lab05-passphrase"
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            os.fchmod(stream.fileno(), 0o600)
            stream.write(passphrase + "\n")
    return home


def run_gpg(home: Path, arguments: list[str], *, input_data: bytes | None = None,
            check: bool = True) -> subprocess.CompletedProcess[bytes]:
    """Run against one isolated keyring; stdout/stderr are bytes.

    Machine-readable status lines are on stderr, mixed with human diagnostics.
    Call with check=False when a rejection is an expected experimental result.
    RFC 4880 compatibility, the PGP trust model, and certification thresholds
    are explicit lab settings, independent of version-specific defaults.
    This function never chooses a cryptographic operation.
    """
    home = configure_home(home)
    environment = os.environ.copy()
    environment["LC_ALL"] = "C"
    command = [
        "gpg", "--no-options", "--homedir", str(home), "--batch", "--no-tty",
        "--pinentry-mode", "loopback", "--status-fd", "2",
        "--rfc4880", "--trust-model", "pgp",
        "--default-preference-list", LEGACY_KEY_PREFERENCES,
        "--completes-needed", "1", "--marginals-needed", "3", "--max-cert-depth", "5",
        "--no-auto-key-retrieve", "--no-auto-key-import",
        "--auto-key-locate", "clear",
    ]
    passphrase = home / ".lab05-passphrase"
    if passphrase.is_file():
        passphrase.chmod(0o600)
        command += ["--passphrase-file", str(passphrase)]
    command += [str(argument) for argument in arguments]
    result = subprocess.run(command, input=input_data, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, env=environment, timeout=180)
    if check and result.returncode:
        raise GpgError(result)
    return result


def status_records(stderr: bytes) -> list[tuple[str, list[str]]]:
    """Keep GnuPG's machine protocol, excluding localized diagnostic text."""
    records = []
    for line in stderr.decode("utf-8", errors="replace").splitlines():
        if line.startswith("[GNUPG:] "):
            fields = line[len("[GNUPG:] "):].split()
            if fields:
                records.append((fields[0], fields[1:]))
    return records


def stop_agent(home: Path) -> None:
    """Stop only the agent belonging to this lab's supplied keyring."""
    subprocess.run(["gpgconf", "--homedir", str(home.resolve()), "--kill", "gpg-agent"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15,
                   check=False)


def load_workspace(workspace: Path) -> dict:
    manifest = workspace / "manifest.json"
    if not manifest.is_file():
        raise RuntimeError("Run python3 -m labs.lab05.setup before checking a Part")
    result = json.loads(manifest.read_text(encoding="utf-8"))
    if result.get("schema_version") != 2:
        raise ValueError("Unsupported Lab05 workspace version; prepare a new workspace")
    actors = result.get("actors")
    if not isinstance(actors, dict) or not actors:
        raise ValueError("Lab05 workspace has no actor homes")
    for name, actor in actors.items():
        home = Path(actor.get("home", ""))
        if not home.is_absolute() or not home.is_dir():
            raise RuntimeError(
                f"Private keyring for {name} is unavailable in this container. "
                "Run python3 -m labs.lab05.setup with a new --output directory."
            )
    return result

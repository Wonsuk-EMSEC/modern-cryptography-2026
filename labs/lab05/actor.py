"""Operate one manual Lab05 actor with a container-private GnuPG home."""

from __future__ import annotations

import argparse
import getpass
import json
import os
from pathlib import Path
import re
import sys

from .common import GpgError, ROOT, configure_home, run_gpg, stop_agent


IDENTITIES = {
    "alice": "Alice <alice@lab05.test>",
    "bob": "Bob <bob@lab05.test>",
    "charlie": "Charlie <charlie@lab05.test>",
    # Deliberately claim Bob's name and address for the substitution experiment.
    "eve": "Bob <bob@lab05.test>",
}


def actor_paths() -> tuple[str, Path, Path]:
    actor = os.environ.get("LAB05_ACTOR", "")
    if actor not in IDENTITIES:
        raise ValueError("Run this command inside a lab05-alice/bob/charlie/eve service")
    home = Path(os.environ.get("GNUPGHOME", "/tmp/lab05/gnupg")).resolve()
    exchange = Path(os.environ.get("LAB05_EXCHANGE", "/exchange")).resolve()
    if home.is_relative_to(ROOT.parents[1]) or home.is_relative_to(exchange):
        raise ValueError("The actor's secret keyring must remain outside shared directories")
    return actor, home, exchange


def initialize_actor() -> None:
    from .student import load_implementation

    exercises = load_implementation()

    actor, home, exchange = actor_paths()
    local_metadata = home / ".lab05-identity.json"
    if local_metadata.exists():
        metadata = json.loads(local_metadata.read_text(encoding="utf-8"))
        fingerprint = metadata["fingerprint"]
        print(f"Reusing {actor}'s existing private keyring.")
    else:
        passphrase = getpass.getpass("Practice private-key passphrase: ")
        if not passphrase:
            raise ValueError("Choose a nonempty practice passphrase")
        if passphrase != getpass.getpass("Repeat passphrase: "):
            raise ValueError("Passphrases did not match")
        configure_home(home, passphrase)
        fingerprint = None
    try:
        if fingerprint is None:
            fingerprint = exercises.create_identity(home, IDENTITIES[actor])
        if not isinstance(fingerprint, str) or re.fullmatch(r"[0-9A-Fa-f]{40}", fingerprint) is None:
            raise ValueError("create_identity must return the complete RSA primary fingerprint")
        fingerprint = fingerprint.upper()
        metadata = {"actor": actor, "uid": IDENTITIES[actor], "fingerprint": fingerprint}
        # Keep a successful key-generation step if the student's export TODO
        # is unfinished, so rerunning init can resume without duplicating keys.
        local_metadata.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        local_metadata.chmod(0o600)
        public_key = exchange / "public" / f"{actor}.asc"
        public_key.parent.mkdir(parents=True, exist_ok=True)
        exercises.export_public_key(home, fingerprint, public_key)
        actor_directory = exchange / "actors"
        actor_directory.mkdir(parents=True, exist_ok=True)
        (actor_directory / f"{actor}.json").write_text(
            json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
        print(f"Initialized {actor}: {fingerprint}")
        print(f"Public key exported to {public_key}; verify its fingerprint independently.")
    finally:
        stop_agent(home)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="operation", required=True)
    subparsers.add_parser("init", help="create an actor using completed Part01 functions")
    command = subparsers.add_parser("gpg", help="run isolated GnuPG: gpg -- ARGUMENTS")
    command.add_argument("arguments", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    try:
        if args.operation == "init":
            initialize_actor()
        else:
            _, home, _ = actor_paths()
            arguments = args.arguments
            if arguments[:1] == ["--"]:
                arguments = arguments[1:]
            if not arguments:
                parser.error("supply GnuPG arguments after gpg --")
            # Session-key disclosure is an explicit Part02/03/08 experiment.
            # GnuPG emits it only when the caller selects --show-session-key.
            result = run_gpg(home, arguments, input_data=None if sys.stdin.isatty()
                             else sys.stdin.buffer.read(), check=False)
            sys.stdout.buffer.write(result.stdout)
            sys.stderr.buffer.write(result.stderr)
            raise SystemExit(result.returncode)
    except NotImplementedError as error:
        parser.exit(1, f"Complete Part01 TODOs first: {error}\n")
    except (GpgError, OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"Actor operation failed: {error}\n")


if __name__ == "__main__":
    main()

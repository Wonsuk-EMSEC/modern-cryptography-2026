"""Shared fixture transport and observations for Lab05's per-Part checks.

Exercise scenarios live in partNN/tests/check.py. Private keyrings stay in the
container's private fixture tree; shared artifacts contain public evidence.
"""
from __future__ import annotations
from pathlib import Path
import json
import shutil
import tempfile
from labs.lab05.common import (
    ROOT, GpgError, configure_home, load_workspace, run_gpg, status_records, stop_agent,
)
from labs.lab05.packets import encrypted_fields, read_packets, signature_fields


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


class Experiment:
    def __init__(self, number: int, implementation, workspace: Path):
        if number not in range(1, 9):
            raise ValueError("Part must be between 1 and 8")
        self.number = number
        self.implementation = implementation
        self.workspace = workspace.resolve()
        self.manifest = load_workspace(self.workspace)
        self.actors = self.manifest["actors"]
        checks = self.workspace / "exchange/checks"
        checks.mkdir(parents=True, exist_ok=True)
        self.artifacts = Path(tempfile.mkdtemp(prefix=f"part{number:02d}-", dir=checks))
        self.private = Path(self.manifest["private_root"]) / "checks" / self.artifacts.name
        self.private.mkdir(mode=0o700, parents=True)
        self.homes: set[Path] = set()
        self.message = ROOT / "data/message.txt"
        self.notice = ROOT / "data/notice.txt"

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        for home in self.homes:
            if home.exists():
                stop_agent(home)

    def actor(self, name: str) -> Path:
        home = Path(self.actors[name]['home'])
        self.homes.add(home)
        return home

    def fpr(self, name: str) -> str:
        return self.actors[name]['fingerprint']

    def observer(self, label: str, names: tuple[str, ...]=()) -> Path:
        home = self.private / label
        configure_home(home)
        self.homes.add(home)
        for name in names:
            self.implementation.import_key(home, self.workspace / self.actors[name]['public_key'])
        return home

    def cloned_actor(self, name: str, label: str) -> Path:
        """Snapshot a persona within private fixture storage to isolate checks.

        This does not transfer its key to another actor. Part08 alone performs
        the deliberate secret-key export into an adversary's keyring.
        """
        source = self.actor(name)
        stop_agent(source)
        home = self.private / label
        shutil.copytree(source, home, ignore=shutil.ignore_patterns('S.gpg-agent*', 'S.dirmngr*', '*.lock'))
        self.homes.add(home)
        return home

    def certified_actor(self, name: str, label: str, peers: tuple[str, ...]) -> Path:
        """Prepare normal delivery using independently checked recipient keys.

        This supplied fixture repeats Part01's explicit fingerprint check and
        local certification; students implement the trust experiments in Part07.
        It never sets an introducer's ownertrust or bypasses the PGP policy.
        """
        home = self.cloned_actor(name, label)
        for peer in peers:
            expected = self.fpr(peer)
            if expected == self.fpr(name):
                continue
            self.implementation.import_key(home, self.workspace / self.actors[peer]['public_key'])
            listing = run_gpg(home, ['--with-colons', '--fingerprint', '--list-keys', expected])
            require(self.implementation.primary_fingerprints(listing.stdout) == [expected],
                    'Verify the full primary fingerprint before local certification')
            run_gpg(home, ['--yes', '--local-user', self.fpr(name),
                           '--cert-digest-algo', 'SHA256', '--quick-lsign-key', expected])
        run_gpg(home, ['--check-trustdb'])
        return home

    def save_status(self, label: str, result) -> None:
        require(not any((tag == 'SESSION_KEY' for tag, _ in status_records(result.stderr))), 'Session-key status must never enter a shared log')
        (self.artifacts / f'{label}.status.txt').write_bytes(f'returncode: {result.returncode}\n'.encode() + result.stderr)

    def packet_summary(self, home: Path, ciphertext: Path, label: str) -> tuple[int, int]:
        """Observe the explicit RFC4880 PKESK/SEIPD-v1 compatibility profile."""
        observed = encrypted_fields(ciphertext.read_bytes())
        result = run_gpg(home, ['--list-packets', str(ciphertext)])
        (self.artifacts / f'{label}-packets.txt').write_bytes(result.stdout)
        self.save_status(label + '-packets', result)
        require(b':compressed packet:' not in result.stdout, 'Disable compression')
        keys = result.stdout.count(b':pubkey enc packet:')
        encrypted = result.stdout.count(b':encrypted data packet:')
        require(encrypted == 1, 'Use one integrity-protected encrypted-data packet')
        require(b'mdc_method: 2' in result.stdout, 'Use the integrity-protected compatibility format')
        info = [fields for tag, fields in status_records(result.stderr) if tag == 'DECRYPTION_INFO']
        require(len(info) == 1 and len(info[0]) >= 2 and (info[0][1] == '9'), 'Use AES256')
        for tag, fields in status_records(result.stderr):
            if tag == 'VALIDSIG':
                require(len(fields) >= 9 and fields[7] == '8', 'Use SHA256 for inline signatures')
        # --unwrap retains the inner packet stream instead of publishing the
        # literal payload; version checks below inspect actual encoded bytes.
        unwrapped = run_gpg(home, ['--unwrap', '--decrypt', str(ciphertext)])
        self.save_status(label + '-inner', unwrapped)
        inner = read_packets(unwrapped.stdout)
        tags = [packet.tag for packet in inner]
        require(8 not in tags and 11 in tags, 'Inspect uncompressed Literal Data after decryption')
        if 4 in tags or 2 in tags:
            require(tags == [4, 11, 2], 'Expected inline one-pass signature, literal data, signature')
            one_pass = inner[0].body
            require(len(one_pass) == 13 and one_pass[0] == 3 and one_pass[2:4] == bytes([8, 1]),
                    'Inspect the one-pass version and SHA256/RSA algorithms')
            signed = signature_fields(inner[-1])
            require(signed['algorithm'] == 1 and signed['hash_algorithm'] == 8,
                    'Inspect a v4 RSA/SHA256 Signature packet')
            observed['signature_version'] = signed['version']
            observed['one_pass_version'] = one_pass[0]
        else:
            require(tags == [11], 'Unsigned plaintext must be one Literal Data packet')
        observed['inner_tags'] = tags
        (self.artifacts / f'{label}-format.json').write_text(
            json.dumps(observed, indent=2) + '\n', encoding='utf-8')
        require((keys, encrypted) == (observed['pkesk_count'], observed['seipd_count']),
                'Binary packet parsing and GnuPG observations must agree')
        return (keys, encrypted)

    def failure_decrypt(self, home: Path, source: Path, label: str) -> None:
        destination = self.artifacts / f'{label}.txt'
        sentinel = b'Existing verified output; preserve on failure.\n'
        destination.write_bytes(sentinel)
        try:
            self.implementation.decrypt_file(home, source, destination)
        except GpgError as error:
            self.save_status(label, error.result)
            require(destination.read_bytes() == sentinel, 'Rejected decryption must preserve existing output')
            return
        raise AssertionError('Decryption should report failure')

    def record_signature(self, home: Path, signature: Path, source: Path, label: str) -> None:
        packets = read_packets(signature.read_bytes())
        require(len(packets) == 1 and packets[0].tag == 2,
                'A detached message signature is one Signature packet')
        encoded = signature_fields(packets[0])
        require(encoded['version'] == 4 and encoded['algorithm'] == 1
                and encoded['hash_algorithm'] == 8,
                'Inspect the actual v4 RSA/SHA256 message signature')
        (self.artifacts / f'{label}-signature-format.json').write_text(
            json.dumps(encoded, indent=2) + '\n', encoding='utf-8')
        result = run_gpg(home, ['--verify', str(signature), str(source)], check=False)
        self.save_status(label, result)
        for tag, fields in status_records(result.stderr):
            if tag == 'VALIDSIG':
                require(len(fields) >= 9 and fields[7] == '8', 'Use SHA256 for detached signatures')

    def import_into(self, name: str, *peers: str) -> Path:
        home = self.actor(name)
        for peer in peers:
            self.implementation.import_key(home, self.workspace / self.actors[peer]['public_key'])
        return home

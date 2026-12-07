"""Part02 OpenPGP behavior checks; run in the course container."""
from __future__ import annotations
from pathlib import Path
import sys
import re

# Also support direct execution of this file from the repository checkout.
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from labs.lab05.common import run_gpg
from labs.lab05.packets import binary_data, encrypted_fields, read_packets
from labs.lab05.tests.support import Experiment, require

PART = 2


def check(implementation, workspace: Path) -> dict:
    with Experiment(PART, implementation, workspace) as experiment:
        sender = experiment.certified_actor('alice', 'sender', ('bob',))
        bob = experiment.actor('bob')
        first, second = (experiment.artifacts / 'message.gpg', experiment.artifacts / 'repeat.gpg')
        for destination in (first, second):
            implementation.encrypt_file(sender, [experiment.fpr('bob')], experiment.message, destination)
        require(first.read_bytes() != second.read_bytes(), 'Repeated encryption must be randomized')
        plaintext = experiment.artifacts / 'message.txt'
        implementation.decrypt_file(bob, first, plaintext)
        require(plaintext.read_bytes() == experiment.message.read_bytes(), 'Round trip changed the file')
        require(experiment.packet_summary(bob, first, 'message') == (1, 1), 'Expected one PKESK and one SEIPD')
        experiment.failure_decrypt(experiment.actor('alice'), first, 'alice-rejected')
        experiment.failure_decrypt(experiment.actor('eve'), first, 'eve-rejected')
        armored = experiment.artifacts / 'message.asc'
        implementation.encrypt_file(sender, [experiment.fpr('bob')], experiment.message, armored, armor=True)
        require(armored.read_bytes().startswith(b'-----BEGIN PGP MESSAGE-----'), 'Create ASCII armor')
        dearmored = experiment.artifacts / 'dearmored.gpg'
        run_gpg(sender, ['--yes', '--output', str(dearmored), '--dearmor', str(armored)])
        implementation.decrypt_file(bob, dearmored, experiment.artifacts / 'dearmored.txt')
        require((experiment.artifacts / 'dearmored.txt').read_bytes() == experiment.message.read_bytes(), 'Armor changed the content')
        require(binary_data(armored.read_bytes()) == dearmored.read_bytes(), 'Dearmor must preserve the exact armored packet bytes')
        public_only = experiment.observer('outer-only')
        external = run_gpg(public_only, ['--list-only', '--list-packets', str(first)])
        (experiment.artifacts / 'outer-packets.txt').write_bytes(external.stdout)
        experiment.save_status('outer-packets', external)
        require(b':literal data packet:' not in external.stdout, 'Without a key, inspect only outer packets')
        require(not run_gpg(public_only, ['--with-colons', '--list-secret-keys']).stdout.strip(), 'Outer observer has no private keys')
        key = implementation.extract_session_key(bob, first)
        other_key = implementation.extract_session_key(bob, second)
        require(re.fullmatch(r'9:[0-9A-Fa-f]{64}', key) is not None and re.fullmatch(r'9:[0-9A-Fa-f]{64}', other_key) is not None, 'AES256 session key must have algorithm 9 and exactly 32 key bytes')
        require(key != other_key, 'Separate messages need independent session keys')
        empty = experiment.observer('session-only')
        recovered = experiment.artifacts / 'session-only.txt'
        implementation.decrypt_with_session_key(empty, key, first, recovered)
        require(recovered.read_bytes() == experiment.message.read_bytes(), 'Session-key-only recovery failed')
        require(b'sec:' not in run_gpg(empty, ['--with-colons', '--list-secret-keys']).stdout, 'The session-only experiment must not import private keys')
        corrupted = experiment.artifacts / 'tampered.gpg'
        damaged = bytearray(first.read_bytes())
        data_packet = next(packet for packet in read_packets(first.read_bytes()) if packet.tag == 18)
        offset = data_packet.encoded_body_offset(len(data_packet.body) - 1)
        damaged[offset] ^= 1
        (experiment.artifacts / 'tampered-byte-offset.txt').write_text(str(offset) + '\n')
        corrupted.write_bytes(damaged)
        experiment.failure_decrypt(bob, corrupted, 'integrity-rejected')
        evidence = {'round_trip': True, 'randomized_encryption': True, 'pkesk_packets': 1, 'encrypted_data_packets': 1, 'binary_bytes': first.stat().st_size, 'armor_bytes': armored.stat().st_size, 'session_only_decryption': True, 'different_message_session_keys': True, 'tampering_rejected': True, 'armor_preserves_packet_bytes': True, 'session_key_bytes': 32, 'pkesk_version': 3, 'seipd_version': 1}
        evidence["artifacts"] = str(experiment.artifacts)
        return evidence


def main() -> int:
    from labs.lab05.check import run_cli
    return run_cli(PART, checker=check)


if __name__ == "__main__":
    raise SystemExit(main())

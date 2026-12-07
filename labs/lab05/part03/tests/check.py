"""Part03 OpenPGP behavior checks; run in the course container."""
from __future__ import annotations
import csv
from pathlib import Path
import sys

# Also support direct execution of this file from the repository checkout.
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from labs.lab05.tests.support import Experiment, require

PART = 3


def check(implementation, workspace: Path) -> dict:
    with Experiment(PART, implementation, workspace) as experiment:
        sender = experiment.certified_actor('alice', 'sender', ('bob', 'charlie'))
        rows = []
        groups = (('bob',), ('bob', 'charlie'), ('bob', 'charlie', 'alice'))
        for size in (1024, 1024 * 1024, 10 * 1024 * 1024):
            source = experiment.artifacts / f'input-{size}.bin'
            source.write_bytes((bytes(range(256)) * ((size + 255) // 256))[:size])
            for recipients in groups:
                label = f'size-{size}-recipients-{len(recipients)}'
                ciphertext = experiment.artifacts / f'{label}.gpg'
                implementation.encrypt_file(sender, [experiment.fpr(name) for name in recipients], source, ciphertext)
                session_keys = []
                for name in recipients:
                    target = experiment.artifacts / f'decoded-{size}.bin'
                    implementation.decrypt_file(experiment.actor(name), ciphertext, target)
                    require(target.read_bytes() == source.read_bytes(), f'{name} decryption differs')
                    session_keys.append(implementation.extract_session_key(experiment.actor(name), ciphertext))
                require(len(set(session_keys)) == 1, 'Recipients of ONE message recover the SAME session key')
                pkesk, encrypted = experiment.packet_summary(experiment.actor('bob'), ciphertext, label)
                require(pkesk == len(recipients), 'Add one PKESK per recipient')
                experiment.failure_decrypt(experiment.actor('eve'), ciphertext, label + '-eve-rejected')
                rows.append({'input_bytes': size, 'recipients': len(recipients), 'pkesk_packets': pkesk, 'encrypted_data_packets': encrypted, 'ciphertext_bytes': ciphertext.stat().st_size, 'same_session_key': True})
        with (experiment.artifacts / 'measurements.csv').open('w', newline='', encoding='utf-8') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        try:
            implementation.encrypt_file(sender, [], experiment.message, experiment.artifacts / 'empty.gpg')
        except ValueError:
            pass
        else:
            raise AssertionError('Reject an empty recipient list with ValueError')
        evidence = {'measurement_rows': len(rows), 'recipient_counts': '1,2,3', 'input_sizes': '1KiB,1MiB,10MiB', 'same_key_per_message': True, 'measurements': str(experiment.artifacts / 'measurements.csv')}
        evidence["artifacts"] = str(experiment.artifacts)
        return evidence


def main() -> int:
    from labs.lab05.check import run_cli
    return run_cli(PART, checker=check)


if __name__ == "__main__":
    raise SystemExit(main())

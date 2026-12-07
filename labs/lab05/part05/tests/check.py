"""Part05 OpenPGP behavior checks; run in the course container."""
from __future__ import annotations
import csv
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from labs.lab05.common import run_gpg, status_records
from labs.lab05.tests.support import Experiment, require

PART = 5


def check(implementation, workspace: Path) -> dict:
    with Experiment(PART, implementation, workspace) as experiment:
        alice = experiment.certified_actor('alice', 'alice-sender', ('bob',))
        eve = experiment.certified_actor('eve', 'eve-sender', ('bob',))
        bob = experiment.certified_actor('bob', 'bob-receiver', ('alice', 'eve'))
        decisions = []

        def observe_encrypted(path: Path, label: str, expected_sender: bool) -> None:
            result = run_gpg(bob, ['--yes', '--output', os.devnull, '--decrypt', str(path)],
                             check=False)
            experiment.save_status(label, result)
            tags = {tag for tag, _ in status_records(result.stderr)}
            decisions.append({
                'case': label, 'encrypted': True,
                'decryption_ok': result.returncode == 0 and 'DECRYPTION_OKAY' in tags,
                'mdc_ok': result.returncode == 0 and 'GOODMDC' in tags,
                'signature_valid': result.returncode == 0 and 'VALIDSIG' in tags,
                'expected_alice': expected_sender,
            })

        eve_notice = experiment.artifacts / 'eve-notice.txt'
        eve_notice.write_bytes(experiment.notice.read_bytes() + b'\nA different message supplied by Eve.\n')
        for name, sender in (('alice', alice), ('eve', eve)):
            source = experiment.notice if name == 'alice' else eve_notice
            unsigned = experiment.artifacts / f'{name}-encrypted-only.gpg'
            implementation.encrypt_file(sender, [experiment.fpr('bob')], source, unsigned)
            plain = experiment.artifacts / f'{name}-encrypted-only.txt'
            implementation.decrypt_file(bob, unsigned, plain)
            require(plain.read_bytes() == source.read_bytes(), 'Anyone with Bob public key can encrypt')
            rejected = experiment.artifacts / f'{name}-unsigned-authenticated.txt'
            rejected.write_bytes(b'retain verified output')
            require(implementation.decrypt_verify(bob, unsigned, rejected, experiment.fpr('alice')) is False,
                    'Encryption alone must not authenticate Alice')
            require(rejected.read_bytes() == b'retain verified output', 'Preserve output when authentication fails')
            observe_encrypted(unsigned, name + '-encryption-only', False)

            detached = experiment.artifacts / f'{name}-signature-only.sig'
            implementation.sign_detached(sender, experiment.fpr(name), source, detached)
            actual = implementation.verified_signer(bob, detached, source)
            expected = implementation.verify_pinned(bob, detached, source, experiment.fpr('alice'))
            require(actual == experiment.fpr(name), 'The signature-only case must identify the actual signer')
            require(expected is (name == 'alice'), 'A valid Eve signature must not authenticate Alice')
            experiment.record_signature(bob, detached, source, name + '-signature-only')
            decisions.append({'case': name + '-signature-only', 'encrypted': False,
                              'decryption_ok': None, 'mdc_ok': None,
                              'signature_valid': actual is not None, 'expected_alice': expected})

        signed = experiment.artifacts / 'alice-signed-encrypted.gpg'
        implementation.sign_encrypt(alice, experiment.fpr('alice'), [experiment.fpr('bob')],
                                    experiment.notice, signed)
        accepted = experiment.artifacts / 'alice-authenticated.txt'
        require(implementation.decrypt_verify(bob, signed, accepted, experiment.fpr('alice')) is True,
                'Accept decryption plus the independently pinned Alice inline signature')
        require(accepted.read_bytes() == experiment.notice.read_bytes(), 'Authenticated content differs')
        experiment.packet_summary(bob, signed, 'signed-encrypted')
        observe_encrypted(signed, 'alice-sign-and-encrypt', True)

        fake = experiment.artifacts / 'eve-signed-encrypted.gpg'
        implementation.sign_encrypt(eve, experiment.fpr('eve'), [experiment.fpr('bob')],
                                    experiment.notice, fake)
        actual_eve = experiment.artifacts / 'eve-authenticated-as-eve.txt'
        require(implementation.decrypt_verify(bob, fake, actual_eve, experiment.fpr('eve')) is True,
                'Eve inline signature is valid under Eve own key')
        rejected = experiment.artifacts / 'impostor-authenticated.txt'
        require(implementation.decrypt_verify(bob, fake, rejected, experiment.fpr('alice')) is False,
                'A valid Eve signature cannot authenticate Alice')
        require(not rejected.exists(), 'Do not publish wrongly attributed content')
        observe_encrypted(fake, 'eve-sign-and-encrypt', False)
        require(all(row['decryption_ok'] and row['mdc_ok'] for row in decisions if row['encrypted']),
                'All controlled ciphertexts must pass decryption and MDC independently of sender identity')
        with (experiment.artifacts / 'decisions.csv').open('w', newline='', encoding='utf-8') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(decisions[0]))
            writer.writeheader()
            writer.writerows(decisions)
        return {'both_senders_encrypt': True, 'unsigned_not_authenticated': True,
                'signature_only_compared': True, 'alice_signed_encryption_accepted': True,
                'eve_impersonation_rejected': True, 'inline_signature_packets': True,
                'decision_rows': len(decisions), 'artifacts': str(experiment.artifacts)}


def main() -> int:
    from labs.lab05.check import run_cli
    return run_cli(PART, checker=check)


if __name__ == '__main__':
    raise SystemExit(main())

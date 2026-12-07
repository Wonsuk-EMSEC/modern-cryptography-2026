"""Part06 OpenPGP behavior checks; run in the course container."""
from __future__ import annotations
from pathlib import Path
import sys

# Also support direct execution of this file from the repository checkout.
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from labs.lab05.common import GpgError, run_gpg
from labs.lab05.tests.support import Experiment, require

PART = 6


def check(implementation, workspace: Path) -> dict:
    with Experiment(PART, implementation, workspace) as experiment:
        claimed_uids = []
        for name in ('bob', 'eve'):
            listing = run_gpg(experiment.actor(name), ['--with-colons', '--list-keys', experiment.fpr(name)])
            claimed_uids.append({row.split(':')[9] for row in listing.stdout.decode().splitlines() if row.startswith('uid:')})
        require(claimed_uids[0] == claimed_uids[1] == {'Bob <bob@lab05.test>'} and experiment.fpr('bob') != experiment.fpr('eve'), 'Model same-UID substitution with independent keys')
        substituted = experiment.observer('alice-with-substituted-bob', ('eve',))
        genuine = experiment.observer('alice-with-authentic-bob', ('bob',))
        require(implementation.recipient_matches(substituted, experiment.fpr('bob')) is False, "Reject Eve's same-UID key against the real Bob pin")
        require(implementation.recipient_matches(genuine, experiment.fpr('bob')) is True, 'Accept the authentic recipient pin')
        require(implementation.recipient_matches(genuine, experiment.fpr('bob')[-16:]) is False, 'A short key ID is not an independent full pin')
        try:
            implementation.encrypt_file(substituted, [experiment.fpr('eve')], experiment.notice, experiment.artifacts / 'trust-warning.gpg')
        except GpgError as error:
            experiment.save_status('untrusted-key-warning', error.result)
        else:
            raise AssertionError('Default PGP policy should warn/refuse an unvalidated key')
        stolen = experiment.artifacts / 'to-substituted-bob.gpg'
        implementation.encrypt_file(substituted, [experiment.fpr('eve')], experiment.notice, stolen, allow_untrusted=True)
        captured = experiment.artifacts / 'eve-captured.txt'
        implementation.decrypt_file(experiment.actor('eve'), stolen, captured)
        require(captured.read_bytes() == experiment.notice.read_bytes(), 'Eve did not recover the intercepted plaintext')
        experiment.failure_decrypt(experiment.actor('bob'), stolen, 'bob-cannot-read-intercept')
        eve = experiment.certified_actor('eve', 'relay', ('bob', 'alice'))
        forwarded = experiment.artifacts / 'forwarded-to-real-bob.gpg'
        implementation.encrypt_file(eve, [experiment.fpr('bob')], captured, forwarded)
        delivered = experiment.artifacts / 'bob-received.txt'
        implementation.decrypt_file(experiment.actor('bob'), forwarded, delivered)
        require(delivered.read_bytes() == experiment.notice.read_bytes(), 'Transparent re-encryption failed')
        signature = experiment.artifacts / 'original-alice.sig'
        implementation.sign_detached(experiment.actor('alice'), experiment.fpr('alice'), experiment.notice, signature)
        verifier = experiment.observer('bob-verifier', ('alice', 'eve'))
        require(implementation.verify_pinned(verifier, signature, delivered, experiment.fpr('alice')) is True, "An unchanged payload retains Alice's original signature")
        modified = experiment.artifacts / 'eve-modified.txt'
        modified.write_bytes(captured.read_bytes() + b'\nEve changed this notice.\n')
        changed_cipher = experiment.artifacts / 'modified-forward.gpg'
        implementation.encrypt_file(eve, [experiment.fpr('bob')], modified, changed_cipher)
        changed_plain = experiment.artifacts / 'bob-modified.txt'
        implementation.decrypt_file(experiment.actor('bob'), changed_cipher, changed_plain)
        require(implementation.verify_pinned(verifier, signature, changed_plain, experiment.fpr('alice')) is False, "Re-encryption cannot preserve Alice's signature over a changed payload")
        alice = experiment.import_into('alice', 'eve')
        inline = experiment.artifacts / 'alice-signed-to-substituted-bob.gpg'
        implementation.sign_encrypt(alice, experiment.fpr('alice'), [experiment.fpr('eve')], experiment.notice, inline, allow_untrusted=True)
        require(implementation.decrypt_verify(eve, inline, experiment.artifacts / 'eve-reads-signed.txt', experiment.fpr('alice')) is True, 'A sender signature does not hide content from a substituted recipient')
        bob_verifier = experiment.certified_actor('bob', 'bob-authenticated-relay', ('alice', 'eve'))
        eve_replacement = experiment.artifacts / 'eve-signed-modified-forward.gpg'
        implementation.sign_encrypt(eve, experiment.fpr('eve'), [experiment.fpr('bob')], modified, eve_replacement)
        wrongly_attributed = experiment.artifacts / 'eve-as-alice.txt'
        require(implementation.decrypt_verify(bob_verifier, eve_replacement, wrongly_attributed,
                                             experiment.fpr('alice')) is False,
                'An attacker replacement signature cannot authenticate Alice')
        require(not wrongly_attributed.exists(), 'Do not publish the attacker message as authenticated Alice content')
        require(implementation.decrypt_verify(bob_verifier, eve_replacement,
                                             experiment.artifacts / 'eve-as-eve.txt',
                                             experiment.fpr('eve')) is True,
                'Distinguish the valid attacker signature from the expected sender')
        evidence = {'same_uid_different_fingerprints': True, 'eve_reads_plaintext': True, 'bob_reads_reencrypted_message': True, 'unchanged_alice_proof_valid': True, 'modified_alice_proof_rejected': True, 'recipient_pin_blocks_substitution': True, 'eve_new_signature_not_alice': True}
        evidence["artifacts"] = str(experiment.artifacts)
        return evidence


def main() -> int:
    from labs.lab05.check import run_cli
    return run_cli(PART, checker=check)


if __name__ == "__main__":
    raise SystemExit(main())

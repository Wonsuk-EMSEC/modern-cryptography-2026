"""Part04 OpenPGP behavior checks; run in the course container."""
from __future__ import annotations
from pathlib import Path
import sys

# Also support direct execution of this file from the repository checkout.
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from labs.lab05.tests.support import Experiment, require

PART = 4


def check(implementation, workspace: Path) -> dict:
    with Experiment(PART, implementation, workspace) as experiment:
        home = experiment.observer('verifier', ('alice', 'eve'))
        signature = experiment.artifacts / 'alice.sig'
        implementation.sign_detached(experiment.actor('alice'), experiment.fpr('alice'), experiment.notice, signature)
        require(not signature.read_bytes().startswith(b'-----BEGIN'), 'Use binary detached signatures')
        require(implementation.verified_signer(home, signature, experiment.notice) == experiment.fpr('alice'), 'Valid Alice signature rejected')
        experiment.record_signature(home, signature, experiment.notice, 'valid-unknown-identity')
        modified = experiment.artifacts / 'modified.txt'
        modified.write_bytes(experiment.notice.read_bytes() + b'\nAltered notice.\n')
        require(implementation.verified_signer(home, signature, modified) is None, 'Modified file accepted')
        experiment.record_signature(home, signature, modified, 'changed-document')
        broken = experiment.artifacts / 'broken.sig'
        raw = bytearray(signature.read_bytes())
        raw[-1] ^= 1
        broken.write_bytes(raw)
        require(implementation.verified_signer(home, broken, experiment.notice) is None, 'Modified signature accepted')
        experiment.record_signature(home, broken, experiment.notice, 'changed-signature')
        eve_signature = experiment.artifacts / 'eve.sig'
        implementation.sign_detached(experiment.actor('eve'), experiment.fpr('eve'), experiment.notice, eve_signature)
        require(implementation.verified_signer(home, eve_signature, experiment.notice) == experiment.fpr('eve'), "Eve's own valid signature should verify")
        require(implementation.verify_pinned(home, eve_signature, experiment.notice, experiment.fpr('alice')) is False, 'Eve is not Alice')
        missing = experiment.observer('missing-key', ('bob',))
        require(implementation.verified_signer(missing, signature, experiment.notice) is None, 'Missing key treated as success')
        experiment.record_signature(missing, signature, experiment.notice, 'unknown-key')
        empty = experiment.artifacts / 'empty.sig'
        empty.write_bytes(b'')
        require(implementation.verified_signer(home, empty, experiment.notice) is None, 'Empty signature accepted')
        evidence = {'valid_signature': True, 'tampered_message_rejected': True, 'tampered_signature_rejected': True, 'eve_signature_valid_but_not_alice': True, 'missing_key_rejected': True}
        evidence["artifacts"] = str(experiment.artifacts)
        return evidence


def main() -> int:
    from labs.lab05.check import run_cli
    return run_cli(PART, checker=check)


if __name__ == "__main__":
    raise SystemExit(main())

"""Part08 OpenPGP behavior checks; run in the course container."""
from __future__ import annotations
from pathlib import Path
import shutil
import sys

# Also support direct execution of this file from the repository checkout.
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from labs.lab05.common import GpgError, stop_agent
from labs.lab05.tests.support import Experiment, require

PART = 8


def check(implementation, workspace: Path) -> dict:
    with Experiment(PART, implementation, workspace) as experiment:
        alice = experiment.cloned_actor('alice', 'alice-current')
        implementation.import_key(alice, experiment.workspace / experiment.actors['bob']['public_key'])
        implementation.certify_key(alice, experiment.fpr('alice'), experiment.fpr('bob'), local=True)
        stale = experiment.private / 'alice-stale'
        stop_agent(alice)
        shutil.copytree(alice, stale, ignore=shutil.ignore_patterns('S.gpg-agent*', 'S.dirmngr*', '*.lock'))
        experiment.homes.add(stale)
        compromised = experiment.observer('eve-compromised-bob', ('bob',))
        ciphertexts = []
        session_keys = []
        for index in range(3):
            source = experiment.artifacts / f'old-message-{index}.txt'
            source.write_bytes(experiment.message.read_bytes() + f'\nArchive message {index}\n'.encode())
            encrypted = experiment.artifacts / f'old-message-{index}.gpg'
            implementation.encrypt_file(alice, [experiment.fpr('bob')], source, encrypted)
            ciphertexts.append((source, encrypted))
            session_keys.append(implementation.extract_session_key(experiment.actor('bob'), encrypted))
            experiment.failure_decrypt(compromised, encrypted, f'before-compromise-{index}')
        require(len(set(session_keys)) == len(session_keys), 'Archived messages must have separate session keys')
        leaked = experiment.private / 'bob-secret.asc'
        implementation.export_secret_key(experiment.actor('bob'), experiment.fpr('bob'), leaked)
        shutil.copy2(experiment.actor('bob') / '.lab05-passphrase', compromised / '.lab05-passphrase')
        implementation.import_key(compromised, leaked)
        try:
            implementation.sign_detached(compromised, experiment.fpr('bob'), experiment.notice, experiment.artifacts / 'compromised-primary.sig')
        except GpgError as error:
            experiment.save_status('encryption-subkey-cannot-sign', error.result)
        else:
            raise AssertionError('Compromising only the encryption subkey must not expose the primary signing key')
        require(not (experiment.artifacts / 'compromised-primary.sig').exists(), 'Failed signing must not publish a signature')
        for index, (source, encrypted) in enumerate(ciphertexts):
            target = experiment.artifacts / f'after-compromise-{index}.txt'
            implementation.decrypt_file(compromised, encrypted, target)
            require(target.read_bytes() == source.read_bytes(), 'Compromised long-term key did not recover the archive')
        published = experiment.artifacts / 'bob-revocation.asc'
        shutil.copy2(Path(experiment.actors['bob']['revocation']), published)
        implementation.apply_revocation(alice, published)
        try:
            implementation.encrypt_file(alice, [experiment.fpr('bob')], experiment.notice, experiment.artifacts / 'new-refreshed.gpg')
        except GpgError as error:
            experiment.save_status('new-encryption-revoked', error.result)
        else:
            raise AssertionError('Ordinary PGP policy must reject new encryption to the revoked key')
        implementation.encrypt_file(stale, [experiment.fpr('bob')], experiment.notice, experiment.artifacts / 'new-stale.gpg')
        implementation.apply_revocation(compromised, published)
        for index, (source, encrypted) in enumerate(ciphertexts):
            target = experiment.artifacts / f'after-revocation-{index}.txt'
            implementation.decrypt_file(compromised, encrypted, target)
            require(target.read_bytes() == source.read_bytes(), 'Revocation must not be mistaken for cryptographic erasure')
        evidence = {'archive_messages': len(ciphertexts), 'different_session_keys': True, 'before_compromise_rejected': True, 'after_compromise_decrypts': True, 'refreshed_new_encryption_rejected': True, 'stale_new_encryption_succeeds': True, 'after_revocation_archive_still_decrypts': True, 'forward_secrecy': False, 'encryption_subkey_only': True, 'primary_signing_unavailable': True}
        evidence["artifacts"] = str(experiment.artifacts)
        return evidence


def main() -> int:
    from labs.lab05.check import run_cli
    return run_cli(PART, checker=check)


if __name__ == "__main__":
    raise SystemExit(main())

"""Part01 OpenPGP behavior checks; run in the course container."""
from __future__ import annotations
from pathlib import Path
import sys
import json

# Also support direct execution of this file from the repository checkout.
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from labs.lab05.common import run_gpg
from labs.lab05.packets import public_key_fields, read_packets, signature_fields
from labs.lab05.tests.support import Experiment, require

PART = 1


def check(implementation, workspace: Path) -> dict:
    with Experiment(PART, implementation, workspace) as experiment:
        home = experiment.observer('exchanged', ('alice', 'bob'))
        listing = run_gpg(home, ['--with-colons', '--fingerprint', '--fingerprint', '--list-keys'])
        (experiment.artifacts / 'keys.colons').write_bytes(listing.stdout)
        found = implementation.primary_fingerprints(listing.stdout)
        require(len(found) == 2 and set(found) == {experiment.fpr('alice'), experiment.fpr('bob')}, 'Return primary fingerprints and exclude subkeys')
        require(implementation.primary_fingerprints(b'') == [], 'An empty listing has no keys')
        secret_listing = run_gpg(home, ['--with-colons', '--list-secret-keys'])
        require(b'sec:' not in secret_listing.stdout, 'Public exchange must not import a secret key')
        observed_keys = {}
        require(len({entry['home'] for entry in experiment.actors.values()}) == 4, 'Keep all four GnuPG homes independent')
        for name in ('alice', 'bob', 'charlie', 'eve'):
            source = experiment.actor(name)
            material = run_gpg(source, ['--with-colons', '--fingerprint', '--fingerprint', '--list-keys', experiment.fpr(name)]).stdout
            rows = [line.split(':') for line in material.decode().splitlines()]
            require(experiment.actors[name]['uid'] in {row[9] for row in rows if row[0] == 'uid'}, 'Generate the requested User ID')
            keys = [row for row in rows if row[0] in {'pub', 'sub'}]
            require(len(keys) == 2 and all((row[2:4] == ['3072', '1'] for row in keys)), 'Create one RSA3072 primary and one RSA3072 encryption subkey')
            primary, subkey = keys
            require('c' in primary[11].lower() and 's' in primary[11].lower() and ('e' not in primary[11]) and ('e' in subkey[11].lower()), 'Use cert/sign-only primary and encryption subkey')
            require(all((row[6].isdigit() and int(row[6]) > int(row[5]) for row in keys)), 'Practice keys must expire')
            protected = list((source / 'private-keys-v1.d').glob('*.key'))
            require(len(protected) >= 2 and all((b'protected-private-key' in p.read_bytes() for p in protected)), 'Practice private keys must remain passphrase protected')
            exported = experiment.artifacts / f'{name}-public.asc'
            implementation.export_public_key(source, experiment.fpr(name), exported)
            details = run_gpg(home, ['--list-packets', str(exported)]).stdout
            require(b':secret key packet:' not in details and b':secret sub key packet:' not in details, 'Export only public material')
            (experiment.artifacts / f'{name}-public-packets.txt').write_bytes(details)
            packets = read_packets(exported.read_bytes())
            encoded_keys = [public_key_fields(packet) for packet in packets if packet.tag in {6, 14}]
            require([key['tag'] for key in encoded_keys] == [6, 14], 'Inspect one primary and one subkey packet')
            require(all(key['version'] == 4 and key['algorithm'] == 1 and key['bits'] == 3072 for key in encoded_keys), 'Inspect actual v4 general RSA3072 packets')
            require(encoded_keys[0]['fingerprint'] == experiment.fpr(name), 'Compute the v4 SHA1 fingerprint from the encoded public-key packet')
            require(encoded_keys[0]['long_key_id'] == primary[4], 'Long Key ID is the low 64 bits of the v4 fingerprint')
            signatures = [signature_fields(packet) for packet in packets if packet.tag == 2]
            primary_flags = [flag for item in signatures if item['signature_type'] in {0x10, 0x11, 0x12, 0x13} for flag in item['key_flags']]
            features = [feature for item in signatures if item['signature_type'] in {0x10, 0x11, 0x12, 0x13} for feature in item['features']]
            require(features and all(feature & 1 and not feature & 0x0a for feature in features), 'Advertise MDC support without AEAD features in this compatibility key profile')
            bindings = [item for item in signatures if item['signature_type'] == 0x18]
            require(primary_flags and all(flag & 3 == 3 and not flag & 12 for flag in primary_flags), 'Primary key flags must permit signing/certification only')
            require(len(bindings) == 1 and bindings[0]['key_flags'] and all(flag & 12 == 12 and not flag & 2 for flag in bindings[0]['key_flags']), 'Inspect the encryption subkey binding signature and Key Flags')
            checked = run_gpg(source, ['--with-colons', '--check-sigs', experiment.fpr(name)])
            require(not any(line.startswith(b'sig:-:') for line in checked.stdout.splitlines()), 'Subkey binding signatures must verify')
            (experiment.artifacts / f'{name}-certifications.colons').write_bytes(checked.stdout)
            observed_keys[name] = {'keys': encoded_keys, 'binding_signature_version': bindings[0]['version'], 'binding_key_flags': bindings[0]['key_flags']}
        trusted = experiment.certified_actor('alice', 'local-acceptance', ('bob',))
        accepted = run_gpg(trusted, ['--with-colons', '--list-keys', experiment.fpr('bob')])
        require(any(line.startswith(b'pub:f:') for line in accepted.stdout.splitlines()), 'A verified locally certified Bob key is valid for normal delivery')
        (experiment.artifacts / 'locally-certified-bob.colons').write_bytes(accepted.stdout)
        (experiment.artifacts / 'key-format.json').write_text(json.dumps(observed_keys, indent=2) + '\n')
        evidence = {'primary_keys': 2, 'rsa3072_primary_and_subkey': True, 'protected_private_keys': True, 'public_exchange_only': True, 'key_version': 4, 'rsa_algorithm': 1, 'subkey_binding_verified': True, 'normal_recipient_locally_certified': True}
        evidence["artifacts"] = str(experiment.artifacts)
        return evidence


def main() -> int:
    from labs.lab05.check import run_cli
    return run_cli(PART, checker=check)


if __name__ == "__main__":
    raise SystemExit(main())

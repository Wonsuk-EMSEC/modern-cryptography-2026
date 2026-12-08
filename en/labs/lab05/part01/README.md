# Part01: Key Generation and Exchange

[한국어](../../../../labs/lab05/part01/README.md) | **English**

[Lab05 shared guide](../README.md) · [Submission report](../REPORT_TEMPLATE.md)

## Connection to the lecture

Use **actual PDF pages** of [#6_Crypto Application_Email Encryption.pdf](../../../../labs/lab05/%236_Crypto%20Application_Email%20Encryption.pdf),
not printed slide numbers. Related slide titles are:

- Page 22: **Primary Key and Subkeys**
- Page 23: **User ID, Key ID and Fingerprint**
- Page 24: **Key Ring**
- Page 25: **Key Management in GnuPG**

```mermaid
flowchart LR
    host["Host terminal<br/>Start and connect to containers"] --> course["course terminal<br/>setup · Part01 check"]
    host -.-> alice["Alice tab · lab05-alice<br/>Initialize keys · list keys and fingerprints"]
    host -.-> bob["Bob tab · lab05-bob<br/>Initialize keys · list keys and fingerprints"]
```

Automated checks need only `course`. For direct role observations, open Alice/Bob
tabs using the [connection and initialization guide](../README.md#role-terminals).

## Preparation and files to edit

No earlier Part is required. First implement the key-generation/public-key-export functions below and prepare the practice fixtures.

- [Student code: starter/keys.py](../../../../labs/lab05/part01/starter/keys.py)
- [Check code: tests/check.py](../../../../labs/lab05/part01/tests/check.py)
- [Shared GnuPG tool](../../../../labs/lab05/common.py) and [synthetic inputs](../../../../labs/lab05/data/)

Run the preparation and check commands below in **`/workspace` inside the course container** after preparing
the environment in the shared guide. Follow its RSA 3072-bit/AES-256/SHA-256
interoperability settings and experiment boundaries. Use only the supplied
runtime-generated material; never leave private keys, passphrases, or raw
session keys in the repository, shared directory, logs, or report.

For initial preparation, implement `create_identity()` and `export_public_key()`, then run the following command once. Skip it when the workspace already exists. Follow the [shared guide](../README.md) for fresh output paths when regenerating fixtures.

```console
python3 -m labs.lab05.setup --output labs/lab05/output/checker
```

## Execution and checks

```console
cd /workspace
python3 -m labs.lab05.part01.tests.check
```

`python3 -m labs.lab05.check --part 1` or
`make -C labs/lab05 grade PART=1` checks the same Part. If you prepared a
different workspace, pass its path through `--workspace` to the check. Failure
is expected while TODOs remain. Inspect public artifacts and rejection cases
in the printed output path, and answer every checkpoint question below.

## Background

The Primary Key [SC] and Encryption Subkey [E] are **separate RSA key pairs**.
A Subkey Binding Signature from the primary connects the subkey to it. General
RSA algorithm IDs plus Key Flags distinguish their uses; each key has its own
fingerprint. A v4 fingerprint is a **160-bit SHA-1 identifier (40 hexadecimal
digits)** based on the public-key packet. The Long Key ID is its low 64 bits.
This is separate from SHA-256 selected for message signatures.
[RFC 4880 §§5.2.1, 12.2](https://www.rfc-editor.org/rfc/rfc4880.html#section-12.2)

Keep the shared wrapper's `--rfc4880` and
`--default-preference-list 'AES256 SHA256 Uncompressed'` during key generation.
Preferences advertised in recipient self-signatures also affect message format.
Old keys with GnuPG 2.4.4's default AEAD preferences can produce draft Tag 20;
**regenerate keys in a fresh workspace** instead of reusing pre-profile fixtures.
This profile retains MDC support; verify actual PKESK v3/SEIPD v1 packets.

A public-key store can contain both your own public keys and peers' public
keys. Ownertrust is separate local information. Actual files/directories vary
with GnuPG version and keyboxd settings; inspect the environment rather than
assuming a filename such as `pubring.kbx`. Import does not validate identity.
Compare a normal recipient's full fingerprint through an independent channel,
then **locally certify** the key. Displaying a fingerprint and generating a
certification signature are separate actions.

## Experiments

**Goal:** Understand PGP key structure and public-key distribution. Implement
`create_identity()`, `export_public_key()`, `import_key()`, and `primary_fingerprints()`.

| Step | Experiment |
|---|---|
| 01-1 | Generate passphrase-protected RSA 3072-bit keys for Alice and Bob |
| 01-2 | Inspect the signing/certification Primary Key and RSA Encryption Subkey |
| 01-3 | Compare Public Keyring and Secret Keyring listings and roles |
| 01-4 | Export public keys only and import them into another keyring |
| 01-5 | Compare names, email addresses, Key IDs, and full fingerprints |
| 01-6 | Compare against an independent trusted full fingerprint, then locally certify normal recipient keys |
| 01-7 | Check private-key passphrase protection and the automatically generated revocation certificate's location |

`primary_fingerprints()` must return only full primary-key fingerprints in order,
excluding subkey fingerprints. A key file's UID or a fingerprint delivered with
that file cannot replace independent identity verification. The automated check
provides an independently prepared reference fingerprint. Inspect protection
settings and public metadata without printing private keys or passphrases.

GnuPG features to consult: `--full-generate-key`, `--list-keys`,
`--list-secret-keys`, `--fingerprint`, `--armor --export`, `--import`, and
`--show-keys`.

**Run the commands below in initialized Alice/Bob role terminals, not course.**
First confirm that `printenv LAB05_ACTOR` prints `alice` or `bob` for the intended
tab. If the output is missing or different, check the [connection guide](../README.md#role-terminals).

```console
printenv LAB05_ACTOR
```

Once the role matches, inspect the following public metadata.

```console
python3 -m labs.lab05.actor gpg -- --list-keys
python3 -m labs.lab05.actor gpg -- --list-secret-keys
python3 -m labs.lab05.actor gpg -- --list-sigs
python3 -m labs.lab05.actor gpg -- --fingerprint
python3 -m labs.lab05.actor gpg -- --with-subkey-fingerprint --list-keys
gpgconf --list-dirs homedir
```

Use `--quick-lsign-key` only on a verified full fingerprint to create local
certification. Supplied fixture preparation checks an independent reference
before preparing this certification in an isolated normal sender keyring.
Completing Part07 early is unnecessary; Part07 implements and compares local
versus exportable certifications.

## Expected observations

The primary/subkey are separate RSA3072 keys with separate fingerprints and [SC]/[E] uses. Inspect the binding signature and public-only export, then observe that normal delivery uses a key locally certified after full-fingerprint checking.

## Checkpoint Questions

1. How do the purposes and fingerprints of a Primary Key and Encryption Subkey differ?
2. What do a matching email address, Key ID, and fingerprint each establish? Why is a separate trusted channel needed?
3. Which different problems do a private-key passphrase and a revocation certificate address?
4. Distinguish SHA-1 v4 fingerprints, Long Key IDs, and SHA-256 message signatures; explain the extra record created by local certification.

## Cleanup and reset

Rerunning the same Part check uses a fresh observation path. Distinguish current
artifacts from old runs; do not apply ad hoc revocation/ownertrust changes to
base participants' keyrings. Do not reuse manually modified trust state for
automated checks. After key expiry or container recreation, follow the
[shared guide](../README.md) to prepare a fresh workspace. Never submit private
keys, passphrases, or raw session keys.

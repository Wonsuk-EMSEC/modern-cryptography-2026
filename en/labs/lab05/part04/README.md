# Part04: Digital Signature

[한국어](../../../../labs/lab05/part04/README.md) | **English**

[Lab05 shared guide](../README.md) · [Submission report](../REPORT_TEMPLATE.md)

## Connection to the lecture

Use **actual PDF pages** of [#6_Crypto Application_Email Encryption.pdf](../../../../labs/lab05/%236_Crypto%20Application_Email%20Encryption.pdf),
not printed slide numbers. Related slide titles are:

- Page 34: **Digital Signature in PGP**

## Preparation and files to edit

Prerequisite implementations: [Part01](../part01/README.md). Their functions are reused in this Part.

- [Student code: starter/signatures.py](../../../../labs/lab05/part04/starter/signatures.py)
- [Check code: tests/check.py](../../../../labs/lab05/part04/tests/check.py)
- [Shared GnuPG tool](../../../../labs/lab05/common.py) and [synthetic inputs](../../../../labs/lab05/data/)

Run all commands in **`/workspace` inside the course container** after preparing
the environment in the shared guide. Follow its RSA 3072-bit/AES-256/SHA-256
interoperability settings and experiment boundaries. Use only the supplied
runtime-generated material; never leave private keys, passphrases, or raw
session keys in the repository, shared directory, logs, or report.

## Execution and checks

```console
cd /workspace
python3 -m labs.lab05.part04.tests.check
```

`python3 -m labs.lab05.check --part 4` or
`make -C labs/lab05 grade PART=4` checks the same Part. If you prepared a
different workspace, pass its path through `--workspace` to the check. Failure
is expected while TODOs remain. Inspect public artifacts and rejection cases
in the printed output path, and answer every checkpoint question below.

## Background

Cryptographic Signature Validity means a signature verifies for that key and
message. Public Key Identity Validation concerns whether it is the expected
person's key. A `Good signature` message, UID, or exit code alone cannot replace
both decisions. Read `VALIDSIG` with failure statuses and compare the full
signing-key or linked primary fingerprint against an independent reference.

| Lab03 | Lab05 |
|---|---|
| RSA-PSS | RSASSA-PKCS1-v1_5 |
| Standalone cryptographic signature | OpenPGP v4 Signature Packet (Tag 2) |

Signature processing hashes the message/signature metadata and verifies a
specified encoding. Describing it only as “encrypting a hash with the private
key” is insufficient. [RFC 8017 §8.2](https://www.rfc-editor.org/rfc/rfc8017.html#section-8.2)

## Experiments

**Goal:** Distinguish mathematical signature validity from trust in the signer.
Implement `sign_detached`, `verified_signer`, and `verify_pinned`. Create binary
SHA-256 detached signatures and interpret machine-readable statuses together
with the process return code. `verified_signer` returns the full primary-key
fingerprint for one valid signature; failure, expiration, revocation, or
ambiguous results must return `None`.

| Step | Experiment |
|---|---|
| 04-1 | Alice creates a Detached Signature over a synthetic file |
| 04-2 | Bob verifies using Alice's public key |
| 04-3 | Modify part of the original file and verify again |
| 04-4 | Modify the signature file and verify again |
| 04-5 | Eve creates a separate signature over the same original file |
| 04-6 | Confirm the signature verifies with Eve's public key but identifies a different signer fingerprint |
| 04-7 | Compare missing-signer-key verification with verification when the key is present but identity trust is unestablished |

Do not accept the expected sender solely on a `Good signature` message or UID.
Unestablished identity trust does not itself invalidate signature math.
Conversely, a pinned fingerprint cannot make a missing or modified signature
valid. Distinguish signing-subkey and primary-key fingerprints when both are
provided in `VALIDSIG`.

## Expected observations

The original/valid signature verifies; message/signature tampering and missing public keys are rejected. A key without established identity trust can still verify signature math. A mathematically valid Eve signature is not Alice if the full fingerprints differ.

**Checkpoint questions**

1. Compare the actual signer and results for the original, modified message, modified signature, and Eve's signature.
2. Why are a missing public key and unestablished identity trust different states?
3. Which separate checks address signature validity, sender identity, and confidentiality?
4. How do Lab03 RSA-PSS and OpenPGP RSASSA-PKCS1-v1_5/Signature Packets differ?

## Cleanup and reset

Rerunning the same Part check uses a fresh observation path. Distinguish current
artifacts from old runs; do not apply ad hoc revocation/ownertrust changes to
base participants' keyrings. Do not reuse manually modified trust state for
automated checks. After key expiry or container recreation, follow the
[shared guide](../README.md) to prepare a fresh workspace. Never submit private
keys, passphrases, or raw session keys.

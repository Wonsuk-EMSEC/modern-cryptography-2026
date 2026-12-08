# Part02: Hybrid Encryption and Packet Analysis

[한국어](../../../../labs/lab05/part02/README.md) | **English**

[Lab05 shared guide](../README.md) · [Submission report](../REPORT_TEMPLATE.md)

## Connection to the lecture

Use **actual PDF pages** of [#6_Crypto Application_Email Encryption.pdf](../../../../labs/lab05/%236_Crypto%20Application_Email%20Encryption.pdf),
not printed slide numbers. Related slide titles are:

- Page 32: **Hybrid Encryption in PGP**
- Page 33: **Hybrid Decryption in PGP**
- Page 35: **OpenPGP Packet Structure**

## Preparation and files to edit

Prerequisite implementations: [Part01](../part01/README.md). Their functions are reused in this Part.

- [Student code: starter/encryption.py](../../../../labs/lab05/part02/starter/encryption.py)
- [Check code: tests/check.py](../../../../labs/lab05/part02/tests/check.py)
- [Shared GnuPG tool](../../../../labs/lab05/common.py) and [synthetic inputs](../../../../labs/lab05/data/)

Run all commands in **`/workspace` inside the course container** after preparing
the environment in the shared guide. Follow its RSA 3072-bit/AES-256/SHA-256
interoperability settings and experiment boundaries. Use only the supplied
runtime-generated material; never leave private keys, passphrases, or raw
session keys in the repository, shared directory, logs, or report.

## Execution and checks

```console
cd /workspace
python3 -m labs.lab05.part02.tests.check
```

`python3 -m labs.lab05.check --part 2` or
`make -C labs/lab05 grade PART=2` checks the same Part. If you prepared a
different workspace, pass its path through `--workspace` to the check. Failure
is expected while TODOs remain. Inspect public artifacts and rejection cases
in the printed output path, and answer every checkpoint question below.

## Background

Encrypt file data with a random AES-256 session key and protect that key with
the recipient's RSA public key. This interoperability exercise uses
**RSAES-PKCS1-v1_5** for session-key transport, distinct from message-signature
RSASSA-PKCS1-v1_5 in purpose and encoding.

```mermaid
flowchart LR
    file["Original file"] --> aes["AES-256 encryption"]
    key["Random session key K"] --> aes
    key --> rsa["Protect K with Bob's RSA public key"]
    subgraph message["OpenPGP message to deliver"]
        pkesk["PKESK · protected session key"]
        seipd["SEIPD · encrypted file"]
    end
    rsa --> pkesk
    aes --> seipd
```

Key version and packet version differ. Inspect **PKESK v3 (Tag 1)** and
**SEIPD v1 (Tag 18)** alongside the v4 keys. Distinguish outer packets from
Literal Data (Tag 11) after decryption, and confirm Compressed Data (Tag 8) is
absent. SEIPD v1 uses OpenPGP CFB with a SHA-1-based MDC. MDC is neither HMAC nor
AEAD, and **successful MDC verification does not authenticate the sender**.
[RFC 4880 §§5.1, 5.13](https://www.rfc-editor.org/rfc/rfc4880.html#section-5.13)

Select `--rfc4880` and
`--default-preference-list 'AES256 SHA256 Uncompressed'` during key generation
as well. In the inspected 2.4.4 environment, earlier default-AEAD-preference keys
produced draft Tag 20 with `--rfc4880` alone, distinct from RFC 9580 SEIPD v2.
Do not assume `--force-mdc` fixes this: follow [Part01](../part01/README.md)'s fresh-key procedure and inspect
actual PKESK v3/SEIPD v1 and AES-256 again.

SEIPD v2 is the modern AEAD-based format. Introduce the difference only in
theory; do not implement or experiment with it here. ASCII Armor is a
Base64-based representation, not encryption. Dearmoring one armored message
recovers the same encrypted packets it contains.
[RFC 9580 §§5.13.2, 6](https://www.rfc-editor.org/rfc/rfc9580.html#section-5.13.2)

## Experiments

**Goal:** Observe how file data and its session key are protected separately.
Implement `encrypt_file`, `decrypt_file`, `extract_session_key`, and
`decrypt_with_session_key`. Use AES256, disabled compression, and explicit full
recipient fingerprints. An empty recipient list must raise `ValueError`.

| Step | Experiment |
|---|---|
| 02-1 | Alice encrypts a synthetic file to Bob |
| 02-2 | Decrypt with Bob's private key and compare bytes against the original |
| 02-3 | Confirm decryption fails in Alice's and Eve's keyrings |
| 02-4 | Encrypt the same file twice and compare ciphertexts |
| 02-5 | Use `--list-packets` to distinguish outer packets from internal packets visible after decryption |
| 02-6 | Compare ASCII Armor and Binary formats and examine the `--dearmor` result |
| 02-7 | Bob extracts that message's session key at runtime |
| 02-8 | Decrypt using only that session key in an empty keyring with no private key |
| 02-9 | Modify encrypted data and confirm integrity verification fails |

| Packet | Tag | Role to observe in this exercise |
|---|---|---|
| Public-Key Encrypted Session Key | 1 | Session key protected with a recipient public key |
| Symmetrically Encrypted Integrity Protected Data | 18 | SEIPD v1 encrypted data and integrity protection |
| Compressed Data | 8 | Present when compression is used; this lab disables compression |
| Literal Data | 11 | File contents and metadata visible after decryption |

Raw session keys are secret. Extract and use session keys only for the supplied
temporary materials; never leave keys in logs, files, or your report. Report
extraction success, key equality, and decryption results only. Independently
encrypted Binary and Armor files can differ because of randomness, so
distinguish format conversion from separate encryption runs. Never use output
from a failed decryption as valid plaintext.

Features to consult: `--encrypt`, `--decrypt`, `--list-packets`, `--dearmor`,
`--show-session-key`, and `--override-session-key`.

## Expected observations

Bob recovers the original; Alice/Eve fail. Independent encryptions produce different ciphertexts/session keys. The AES-256 session-key algorithm identifier is `9`, with 32 key bytes (64 hexadecimal digits). Session-key-only decryption succeeds in an empty keyring. Inspect PKESK v3/SEIPD v1 and disabled compression, not tags alone. Tampering must fail by exit/status checks while preserving previous verified output.

## Checkpoint Questions

1. Why can two ciphertexts of the same plaintext differ, and what are the respective roles of RSA and AES?
2. What does successful decryption using only a session key in an environment without private keys demonstrate?
3. How do the functions of armor and SEIPD integrity protection differ?
4. Explain how MDC differs from HMAC, AEAD, and sender authentication, and record how temporary plaintext was handled on failure.

## Cleanup and reset

Rerunning the same Part check uses a fresh observation path. Distinguish current
artifacts from old runs; do not apply ad hoc revocation/ownertrust changes to
base participants' keyrings. Do not reuse manually modified trust state for
automated checks. After key expiry or container recreation, follow the
[shared guide](../README.md) to prepare a fresh workspace. Never submit private
keys, passphrases, or raw session keys.

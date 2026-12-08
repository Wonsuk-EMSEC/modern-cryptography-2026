# Part05: Sign and Encrypt

[한국어](../../../../labs/lab05/part05/README.md) | **English**

[Lab05 shared guide](../README.md) · [Submission report](../REPORT_TEMPLATE.md)

## Connection to the lecture

Use **actual PDF pages** of [#6_Crypto Application_Email Encryption.pdf](../../../../labs/lab05/%236_Crypto%20Application_Email%20Encryption.pdf),
not printed slide numbers. Related slide titles are:

- Page 35: **OpenPGP Packet Structure**
- Page 36: **Sign and Encrypt**

## Preparation and files to edit

Prerequisite implementations: [Part01](../part01/README.md) · [Part02](../part02/README.md) · [Part04](../part04/README.md). Their functions are reused in this Part.

- [Student code: starter/messages.py](../../../../labs/lab05/part05/starter/messages.py)
- [Check code: tests/check.py](../../../../labs/lab05/part05/tests/check.py)
- [Shared GnuPG tool](../../../../labs/lab05/common.py) and [synthetic inputs](../../../../labs/lab05/data/)

Run all commands in **`/workspace` inside the course container** after preparing
the environment in the shared guide. Follow its RSA 3072-bit/AES-256/SHA-256
interoperability settings and experiment boundaries. Use only the supplied
runtime-generated material; never leave private keys, passphrases, or raw
session keys in the repository, shared directory, logs, or report.

## Execution and checks

```console
cd /workspace
python3 -m labs.lab05.part05.tests.check
```

`python3 -m labs.lab05.check --part 5` or
`make -C labs/lab05 grade PART=5` checks the same Part. If you prepared a
different workspace, pass its path through `--workspace` to the check. Failure
is expected while TODOs remain. Inspect public artifacts and rejection cases
in the printed output path, and answer every checkpoint question below.

## Background

Encryption protects content for the recipient, but anyone can encrypt to
Bob's public key. A signature supports signing-key verification without hiding
the file. Sign and Encrypt combines both in one message. Distinguish **four
decisions**: decryption success, ciphertext MDC validation, signature validation,
and the expected sender's fingerprint match.

```mermaid
flowchart LR
    file["File"] --> sign["Sign with Alice's private key"]
    sign --> encrypt["Encrypt to Bob"]
    encrypt --> decrypt["Bob decrypts<br/>Check MDC"]
    decrypt --> verify["Verify signature<br/>Compare with independently verified Alice fingerprint"]
    verify --> decision{"All checks pass?"}
    decision -->|Yes| accept["Save authenticated plaintext"]
    decision -->|No| reject["Reject · preserve existing output"]
```

The message contains PKESK (Tag 1) and SEIPD (Tag 18). Inside SEIPD, the main
packets are One-Pass Signature (Tag 4), Literal Data (Tag 11), and Signature
(Tag 2), in that order. Use [Part04](../part04/README.md)'s detached signatures
for the Signature Only comparison.
[RFC 4880 §§5.4, 11.3](https://www.rfc-editor.org/rfc/rfc4880.html#section-11.3)

## Experiments

**Goal:** Explore confidentiality, integrity, and sender authentication.
Implement `sign_encrypt` and `decrypt_verify` to actually sign and encrypt
within one OpenPGP message. A separate adjacent signature file is not a
substitute.

| Step | Experiment |
|---|---|
| 05-1 | Alice sends Bob an encryption-only message |
| 05-2 | Eve also encrypts a different message to Bob's public key |
| 05-3 | Bob decrypts both messages |
| 05-4 | Alice sends a message with signing and encryption combined |
| 05-5 | Bob decrypts and verifies against Alice's independently pinned primary fingerprint |
| 05-6 | Compare a message created by Eve but presented as Alice's |
| 05-7 | Observe the actual inline-signature packet structure after decryption |

With compression disabled, observe Tag 1 and Tag 18 outside the compatibility
message and One-Pass Signature (Tag 4), Literal Data (Tag 11), and Signature
(Tag 2) inside the encrypted area. Use `--sign --encrypt`; obtain the expected
sender from an independent trust reference rather than the received message
itself. Record decryption success separately from sender acceptance. Do not use
plaintext from failed verification as authenticated input.

### Compare three modes and four decisions

Use Part04's Signature Only result to complete this table. Record decryption
and MDC as N/A for unencrypted signed files; keep signature validity and the
expected Alice fingerprint match separate. Compare against `decisions.csv`.

| Mode | Decryption success | Ciphertext integrity (MDC) | Signature math validity | Expected sender fingerprint verified |
|---|---|---|---|---|
| Encryption Only | Observe | Observe | Observe/N/A | Observe |
| Signature Only | N/A | N/A | Observe | Observe |
| Sign and Encrypt | Observe | Observe | Observe | Observe |

## Expected observations

Record the four decisions separately for Encryption Only, Signature Only, and Sign and Encrypt. Mark inapplicable decryption/MDC fields N/A. Eve can also produce valid ciphertext for Bob; Eve's valid signature does not satisfy Alice's identity. Inspect actual outer/inner packets of the combined message.

## Checkpoint Questions

1. Does the fact that only Bob can decrypt establish that Alice sent the message?
2. Where are inline-signature packets located, and when can you inspect them?
3. What prevents accepting a message correctly signed by Eve as Alice's message?
4. For the three modes, what do decryption, MDC, signature, and sender-fingerprint checks each establish, and which fields are N/A?

## Cleanup and reset

Rerunning the same Part check uses a fresh observation path. Distinguish current
artifacts from old runs; do not apply ad hoc revocation/ownertrust changes to
base participants' keyrings. Do not reuse manually modified trust state for
automated checks. After key expiry or container recreation, follow the
[shared guide](../README.md) to prepare a fresh workspace. Never submit private
keys, passphrases, or raw session keys.

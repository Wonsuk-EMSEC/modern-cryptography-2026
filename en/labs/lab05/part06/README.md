# Part06: Public Key Substitution Attack

[한국어](../../../../labs/lab05/part06/README.md) | **English**

[Lab05 shared guide](../README.md) · [Submission report](../REPORT_TEMPLATE.md)

## Connection to the lecture

Use **actual PDF pages** of [#6_Crypto Application_Email Encryption.pdf](../../../../labs/lab05/%236_Crypto%20Application_Email%20Encryption.pdf),
not printed slide numbers. Related slide titles are:

- Page 38: **Public Key Substitution Attack**

## Preparation and files to edit

Prerequisite implementations: [Part01](../part01/README.md) · [Part02](../part02/README.md) · [Part04](../part04/README.md) · [Part05](../part05/README.md). Their functions are reused in this Part.

- [Student code: starter/substitution.py](../../../../labs/lab05/part06/starter/substitution.py)
- [Check code: tests/check.py](../../../../labs/lab05/part06/tests/check.py)
- [Shared GnuPG tool](../../../../labs/lab05/common.py) and [synthetic inputs](../../../../labs/lab05/data/)

Run all commands in **`/workspace` inside the course container** after preparing
the environment in the shared guide. Follow its RSA 3072-bit/AES-256/SHA-256
interoperability settings and experiment boundaries. Use only the supplied
runtime-generated material; never leave private keys, passphrases, or raw
session keys in the repository, shared directory, logs, or report.

## Execution and checks

```console
cd /workspace
python3 -m labs.lab05.part06.tests.check
```

`python3 -m labs.lab05.check --part 6` or
`make -C labs/lab05 grade PART=6` checks the same Part. If you prepared a
different workspace, pass its path through `--workspace` to the check. Failure
is expected while TODOs remain. Inspect public artifacts and rejection cases
in the printed output path, and answer every checkpoint question below.

## Background

Eve's substitute Bob key is an independent key with the same UID but a
different full fingerprint. The attack abuses a mistaken key-to-identity
binding rather than breaking RSA or AES. Explicitly ignore a trust warning only
in the attack. Normal delivery requires fingerprint checking and local
certification. [GnuPG key certification](https://www.gnupg.org/documentation/manuals/gnupg/OpenPGP-Key-Management.html)

A signature cannot restore confidentiality after content was exposed to a
wrongly selected recipient. Verification against genuine Alice's key can still
prevent accepting a modified original signature or a fresh Eve signature as an
authenticated Alice message.

```mermaid
flowchart LR
    fake["Eve's public key<br/>Same UID as Bob"] -.->|Mistakenly accepted as Bob's key| alice["Alice"]
    alice -->|Encrypt to Eve's key| eve["Eve<br/>Decrypt, read, possibly modify"]
    eve -->|Re-encrypt to real Bob's key| bob["Bob<br/>Decryption succeeds"]
```

The diagram assumes the attack explicitly bypasses the trust warning. Checking
Bob’s full fingerprint through an independent channel before encryption blocks the substitution.

## Experiments

**Goal:** Reproduce a middle-person attack when the binding between a public
key and a person is unverified. Eve's key has Bob's UID but a different full
primary fingerprint. Reuse the functions and fingerprint-pinning policy from
Parts02, 04, and 05, and implement `recipient_matches`. Before encryption, check
that the candidate keyring contains the **full primary fingerprint** obtained
through a separate trusted channel; then select that exact fingerprint as the
recipient.

| Step | Experiment |
|---|---|
| 06-1 | Inspect Eve's key with Bob's name and email address in its UID |
| 06-2 | Compare genuine Bob and Eve full fingerprints |
| 06-3 | Deliver Eve's substitute public key to a separate Alice practice keyring |
| 06-4 | Record the trust warning/unverified state and explicitly reproduce ignoring it |
| 06-5 | Eve decrypts a message Alice encrypted to the substitute key |
| 06-6 | Eve re-encrypts the message to Bob's actual public key and forwards it |
| 06-7 | Bob decrypts the forwarded message |
| 06-8 | Compare forwarding Alice's original signed message unchanged with modifying its contents |
| 06-9 | Block key substitution by checking Bob's full fingerprint from a separate trusted channel |

Use a trust-check override **only in designated Part06 attack calls**;
never make it the shared wrapper's default policy. Normal forwarding to real
Bob uses full-fingerprint checking and local certification before encryption. Eve being able to read and
re-encrypt a message does not establish an ability to create a new valid Alice
signature. With Bob trusting genuine Alice's key, record verification for both
an unchanged original/message signature and a modified message.
Also confirm that Eve can read an inline signed/encrypted message if mistakenly
selected as its recipient; distinguish that from Eve's new signature being
accepted as Alice's identity.

## Expected observations

Ignoring the warning only in designated attack calls lets Eve read and re-encrypt to real Bob. Normal full-fingerprint/local-certification checks block substitution. Forwarding Alice's unchanged signed content preserves its signature; modified or freshly Eve-signed content is not accepted as Alice.

## Checkpoint Questions

1. Does this attack exploit RSA/AES or the binding between a public key and identity?
2. Does Bob's successful decryption establish that Eve did not read the message on the way?
3. Which parts of this attack do fingerprint checking and Alice's signature each prevent?

## Cleanup and reset

Rerunning the same Part check uses a fresh observation path. Distinguish current
artifacts from old runs; do not apply ad hoc revocation/ownertrust changes to
base participants' keyrings. Do not reuse manually modified trust state for
automated checks. After key expiry or container recreation, follow the
[shared guide](../README.md) to prepare a fresh workspace. Never submit private
keys, passphrases, or raw session keys.

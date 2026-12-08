# Part08: Key Revocation and Forward Secrecy

[한국어](../../../../labs/lab05/part08/README.md) | **English**

[Lab05 shared guide](../README.md) · [Submission report](../REPORT_TEMPLATE.md)

## Connection to the lecture

Use **actual PDF pages** of [#6_Crypto Application_Email Encryption.pdf](../../../../labs/lab05/%236_Crypto%20Application_Email%20Encryption.pdf),
not printed slide numbers. Related slide titles are:

- Page 39: **Can We Use This Public Key?**
- Page 40: **Key Expiration vs. Key Revocation**

## Preparation and files to edit

Prerequisite implementations: [Part01](../part01/README.md) · [Part02](../part02/README.md) · [Part07](../part07/README.md). Their functions are reused in this Part.

- [Student code: starter/revocation.py](../../../../labs/lab05/part08/starter/revocation.py)
- [Check code: tests/check.py](../../../../labs/lab05/part08/tests/check.py)
- [Shared GnuPG tool](../../../../labs/lab05/common.py) and [synthetic inputs](../../../../labs/lab05/data/)

Run all commands in **`/workspace` inside the course container** after preparing
the environment in the shared guide. Follow its RSA 3072-bit/AES-256/SHA-256
interoperability settings and experiment boundaries. Use only the supplied
runtime-generated material; never leave private keys, passphrases, or raw
session keys in the repository, shared directory, logs, or report.

## Execution and checks

```console
cd /workspace
python3 -m labs.lab05.part08.tests.check
```

`python3 -m labs.lab05.check --part 8` or
`make -C labs/lab05 grade PART=8` checks the same Part. If you prepared a
different workspace, pass its path through `--workspace` to the check. Failure
is expected while TODOs remain. Inspect public artifacts and rejection cases
in the printed output path, and answer every checkpoint question below.

## Background

Compromise of the signing/certification primary [SC] affects forgery of
message/key certifications; compromise of the encryption subkey [E] exposes
session keys and past messages protected for that subkey. They are separate key
pairs even within one certificate. Distinguish their effects. This experiment
compromises the actual ability to use the long-term decryption key.

Primary Key revocation affects use of the certificate linked to that primary;
revoking a particular Encryption Subkey is limited to that subkey's use.
Expiration follows a configured validity period, whereas revocation applies
signed revocation information. Both depend on received information and policy;
neither physically deletes the private key.
[RFC 4880 §§5.2.1, 5.2.3.6](https://www.rfc-editor.org/rfc/rfc4880.html#section-5.2.1)

**Revocation does not destroy the private key or restore the confidentiality of previously encrypted messages.**

```mermaid
flowchart LR
    before["Before compromise<br/>Eve cannot decrypt archived messages"] --> leak["Bob's encryption subkey and passphrase leak<br/>Eve can decrypt archived messages"]
    leak --> revoke["Distribute revocation information"]
    revoke --> fresh["Updated sender<br/>New encryption to Bob rejected"]
    revoke --> stale["Stale sender<br/>New encryption to Bob still possible"]
    leak -.-> archive["Leaked key still decrypts archives<br/>after revocation"]
```

Revocation changes acceptance of new encryption; it does not erase leaked private keys or recorded ciphertexts.

## Experiments

**Goal:** Distinguish private-key compromise, revocation distribution, and the
confidentiality of old messages. Use `export_secret_key`, `apply_revocation`,
and the previous encryption/decryption functions. Export private keys only in
this Part's temporary private area. Although the API remains named
`export_secret_key`, export **only private encryption subkey [E] material**.
The primary [SC] is a dummy without secret material, so Eve's attempt to sign
a new message with Bob's primary must fail. Observe this signing failure
alongside successful decryption of old ciphertext.

| Step | Experiment |
|---|---|
| 08-1 | Alice sends Bob several different encrypted messages |
| 08-2 | Record only whether their session keys differ |
| 08-3 | Assume Eve collected past ciphertexts |
| 08-4 | Reproduce compromise of only Bob's private encryption subkey [E] and passphrase in a temporary Eve keyring |
| 08-5 | Eve decrypts past ciphertexts after compromise |
| 08-6 | Inspect Bob's revocation certificate and apply revocation information to the key |
| 08-7 | Distribute/import the revocation information into Alice's refreshed keyring |
| 08-8 | Confirm refreshed Alice rejects new encryption to the revoked key |
| 08-9 | Compare new encryption in a separate keyring without revocation information |
| 08-10 | Check whether the compromised private key still decrypts old ciphertexts after revocation |

Distinguish copying only a protected private-key file from **compromising the
ability to actually use the private key**. The automated check reproduces the
latter by conveying the temporary passphrase only inside the private area,
without printing it. Never put private keys, passphrases, or session keys in the
exchange directory.

Creating a revocation certificate differs from applying and distributing its
information. Use experimental evidence to explain whether different session
keys per message provide forward secrecy with this lab's long-term RSA
decryption key. Revocation does not erase a compromised private key or change
the bytes of recorded ciphertext. Record outcomes for both refreshed
participants and participants without updated keys.

## Expected observations

Eve fails before compromise but reads old ciphertext after obtaining usable Bob decryption material. A refreshed peer rejects new encryption after revocation; a stale peer can still attempt it. Record that the compromised key continues decrypting old messages after revocation.

## Checkpoint Questions

1. Why can compromise of a long-term private key reveal past ciphertexts even when session keys differ per message?
2. How do generating a revocation certificate, applying it locally, and distributing it to other participants differ?
3. How does compromise of only a passphrase-protected key file differ from the compromise assumed in this experiment?
4. Which operations does revocation prevent in this experiment, and which exposure cannot be undone?
5. Why can Eve decrypt old messages but not sign with Bob's primary when only the encryption subkey is compromised?
6. Compare the scopes and updates of primary revocation, subkey revocation, and expiration.

## Cleanup and reset

Rerunning the same Part check uses a fresh observation path. Distinguish current
artifacts from old runs; do not apply ad hoc revocation/ownertrust changes to
base participants' keyrings. Do not reuse manually modified trust state for
automated checks. After key expiry or container recreation, follow the
[shared guide](../README.md) to prepare a fresh workspace. Never submit private
keys, passphrases, or raw session keys.

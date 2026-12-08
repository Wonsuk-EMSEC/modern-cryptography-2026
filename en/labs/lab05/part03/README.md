# Part03: Multiple Recipients

[한국어](../../../../labs/lab05/part03/README.md) | **English**

[Lab05 shared guide](../README.md) · [Submission report](../REPORT_TEMPLATE.md)

## Connection to the lecture

Use **actual PDF pages** of [#6_Crypto Application_Email Encryption.pdf](../../../../labs/lab05/%236_Crypto%20Application_Email%20Encryption.pdf),
not printed slide numbers. Related slide titles are:

- Page 37: **Encryption for Multiple Recipients**

## Preparation and files to edit

Prerequisite implementations: [Part01](../part01/README.md) · [Part02](../part02/README.md). Their functions are reused in this Part.

- [Student code: starter/recipients.py](../../../../labs/lab05/part03/starter/recipients.py)
- [Check code: tests/check.py](../../../../labs/lab05/part03/tests/check.py)
- [Shared GnuPG tool](../../../../labs/lab05/common.py) and [synthetic inputs](../../../../labs/lab05/data/)

This Part has no new TODOs. Reuse [Part02 encryption code](../../../../labs/lab05/part02/starter/encryption.py) and complete multiple-recipient support there. `starter/recipients.py` connects those functions.

Run all commands in **`/workspace` inside the course container** after preparing
the environment in the shared guide. Follow its RSA 3072-bit/AES-256/SHA-256
interoperability settings and experiment boundaries. Use only the supplied
runtime-generated material; never leave private keys, passphrases, or raw
session keys in the repository, shared directory, logs, or report.

## Execution and checks

```console
cd /workspace
python3 -m labs.lab05.part03.tests.check
```

`python3 -m labs.lab05.check --part 3` or
`make -C labs/lab05 grade PART=3` checks the same Part. If you prepared a
different workspace, pass its path through `--workspace` to the check. Failure
is expected while TODOs remain. Inspect public artifacts and rejection cases
in the printed output path, and answer every checkpoint question below.

## Background

Even with multiple recipients, **one ciphertext uses one session key** for
its file data. Protect that same key separately for each recipient by adding
PKESK packets. K1/K2/K3/K4 labels in the actual page 37 diagram
refer to **recipient-specific protections of the same session key**, not
different session keys. [RFC 4880 §5.1](https://www.rfc-editor.org/rfc/rfc4880.html#section-5.1)

```mermaid
flowchart LR
    key["Same session key K"] --> bob["Protect with Bob's public key"]
    key --> charlie["Protect with Charlie's public key"]
    key --> alice["Protect with Alice's public key"]
    file["Original file"] --> aes["Encrypt once with K"]
    key --> aes
    subgraph message["Three recipients · one message"]
        b["PKESK for Bob"]
        c["PKESK for Charlie"]
        a["PKESK for Alice"]
        data["One SEIPD"]
    end
    bob --> b
    charlie --> c
    alice --> a
    aes --> data
```

Measure uncompressed **Binary OpenPGP messages** to exclude armor/compression
effects. Do not assume a fixed theoretical ciphertext length; measure PKESK
count, SEIPD count, and actual ciphertext bytes.

## Experiments

**Goal:** Measure which message components grow with additional recipients and
the efficiency of hybrid encryption. Apply Part02's functions to multiple
recipient inputs.

| Step | Experiment |
|---|---|
| 03-1 | Generate Charlie's key and exchange public keys |
| 03-2 | Encrypt to Bob alone |
| 03-3 | Encrypt to Bob and Charlie |
| 03-4 | Encrypt to Alice, Bob, and Charlie |
| 03-5 | Every designated recipient in each configuration decrypts the same file |
| 03-6 | Compare equality of session keys extracted by different recipients from the same ciphertext |
| 03-7 | Measure PKESK packets, Encrypted Data packets, and file size for each recipient count |

Disable compression and use files of **1 KiB, 1 MiB, and 10 MiB**: 1024,
1,048,576, and 10,485,760 bytes, respectively. Fill out the following table for
each file size, measuring nine configurations in total. Do not record raw
session keys. Distinguish comparisons among recipients of one ciphertext from
comparisons across separate encryption runs.

| Recipients | PKESK count | SEIPD count | Ciphertext size |
|---|---|---|---|
| Bob | Measure | Measure | Measure |
| Bob, Charlie | Measure | Measure | Measure |
| Alice, Bob, Charlie | Measure | Measure | Measure |

Use the check's `measurements.csv` and packet records to complete the tables.
Explain the relative contribution of adding a recipient as file size grows.

## Expected observations

Observe one PKESK per recipient and one SEIPD. All designated recipients of one ciphertext recover the same session key/plaintext; Eve fails. Record actual lengths for all nine configurations without assuming fixed ciphertext sizes.

## Checkpoint Questions

1. How do file data and session-key transport each change when a recipient is added?
2. What results do you expect when comparing session keys among recipients of one ciphertext versus across separate ciphertexts?
3. How did file size and recipient count each affect your measured message sizes?
4. How would interpreting lecture labels K1/K2 as different AES session keys conflict with your observations?

## Cleanup and reset

Rerunning the same Part check uses a fresh observation path. Distinguish current
artifacts from old runs; do not apply ad hoc revocation/ownertrust changes to
base participants' keyrings. Do not reuse manually modified trust state for
automated checks. After key expiry or container recreation, follow the
[shared guide](../README.md) to prepare a fresh workspace. Never submit private
keys, passphrases, or raw session keys.

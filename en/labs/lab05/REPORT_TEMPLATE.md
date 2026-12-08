# Lab05 Submission Report

[한국어](../../../labs/lab05/REPORT_TEMPLATE.md) | **English**

Submit your completed source files and this report. Include **answers to every
checkpoint question in each Part README**, using your actual observations.
You may refer to the tables and evidence below without repeating the same explanation.
Never submit private keys, passphrases, raw session keys, or private keyrings.

## Basic information

- Name / student ID:
- Submitted source files (attach together; list once):
- GnuPG version / execution mode (course or role containers):
- Algorithm and trust options (state whether you kept the lab settings; describe any changes):
- Execution evidence: attach the commands and main outputs for Parts01–08 in one log,
  or reference them under the relevant Part. Do not submit only PASS labels.

Fill the tables with actual measurements. You may paste or convert the generated
CSV into a table; you do not need to submit the same values again as a separate CSV.

## Part01: Key Generation and Exchange

Key creation and public-key exchange results: full primary fingerprints, primary/subkey purposes and sizes, and how the recipient fingerprint was verified:

- Results interpretation and answers to every checkpoint question in the [Part01 README](part01/README.md):

## Part02: Hybrid Encryption and Packet Analysis

Main results: original-byte recovery, non-recipient/tamper rejection, Binary/Armor sizes and packet formats, and session-key-only decryption (omit key values):

- Results interpretation and answers to every checkpoint question in the [Part02 README](part02/README.md):

## Part03: Multiple Recipients

Use `measurements.csv` to fill the nine cases below. Record whether all designated recipients recovered the original and the same session key:

| File size | Recipients | PKESK count | SEIPD count | Ciphertext size |
|---|---|---|---|---|
| 1 KiB | Bob | | | |
| 1 KiB | Bob, Charlie | | | |
| 1 KiB | Alice, Bob, Charlie | | | |
| 1 MiB | Bob | | | |
| 1 MiB | Bob, Charlie | | | |
| 1 MiB | Alice, Bob, Charlie | | | |
| 10 MiB | Bob | | | |
| 10 MiB | Bob, Charlie | | | |
| 10 MiB | Alice, Bob, Charlie | | | |

- Results interpretation and answers to every checkpoint question in the [Part03 README](part03/README.md):

## Part04: Digital Signature

Compare valid signatures, modified messages/signatures, Eve’s signature, and missing public keys. Distinguish signature validity from acceptance as Alice:

- Results interpretation and answers to every checkpoint question in the [Part04 README](part04/README.md):

## Part05: Sign and Encrypt

Use `decisions.csv` to compare the six cases below. The expected sender is Alice; use N/A where a check does not apply.

| Sender | Mode | Decryption | MDC | Signature valid | Accepted as Alice |
|---|---|---|---|---|---|
| Alice | Encryption Only | | | | |
| Alice | Signature Only | N/A | N/A | | |
| Alice | Sign and Encrypt | | | | |
| Eve | Encryption Only | | | | |
| Eve | Signature Only | N/A | N/A | | |
| Eve | Sign and Encrypt | | | | |

- Results interpretation and answers to every checkpoint question in the [Part05 README](part05/README.md):

## Part06: Public Key Substitution Attack

Main results: Eve’s interception and re-encryption, verification of unchanged versus modified relays, and blocking substitution with Bob’s independently verified fingerprint:

- Results interpretation and answers to every checkpoint question in the [Part06 README](part06/README.md):

## Part07: Web of Trust

Use the experiment CSVs or `trust-results.csv` to fill the 13 cases below. Record raw Validity codes and their meanings.

### Experiment A — Direct Certification

| Bob Ownertrust | Observed ownertrust value | Bob Validity code / meaning |
|---|---|---|
| Unknown | | |
| Never | | |
| Marginal | | |
| Full | | |

### Experiment B — Indirect Key Validation

| Bob Ownertrust | Observed ownertrust value | Bob Validity | Charlie Validity code / meaning |
|---|---|---|---|
| Unknown | | | |
| Never | | | |
| Marginal | | | |
| Full | | | |

### Experiment C — Three Marginal Introducers

| Valid marginal introducers | Target key / UID | Validity code / meaning |
|---|---|---|
| 1 | | |
| 2 | | |
| 3 | | |

### Experiment D — Multi-depth Certification Chain

| Bob Ownertrust | Charlie Ownertrust | Charlie Validity | Dave Validity code / meaning |
|---|---|---|---|
| Full | Unknown | | |
| Full | Full | | |

- Results interpretation and answers to every checkpoint question in the [Part07 README](part07/README.md):

## Part08: Key Revocation and Forward Secrecy

Compare decryption of old messages before compromise, after encryption-subkey compromise, and after revocation; also compare new encryption with and without updated revocation information. Include the failed attempt to sign with Bob’s primary key:

- Results interpretation and answers to every checkpoint question in the [Part08 README](part08/README.md):

## Problems encountered (if any)

- Part / failed or unverified item:
- Cause and changes made, or remaining issue:

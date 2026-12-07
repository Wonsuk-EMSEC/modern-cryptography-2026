# Lab05 Submission Report

[한국어](../../../labs/lab05/REPORT_TEMPLATE.md) | **English**

Submit implementation source and execution evidence for all eight Parts,
together with **answers to every checkpoint question in each Part README**. Fill tables with actual observations and record failures
and unverified items. Never submit raw session keys, private keys, passphrases,
or complete private keyrings.

- Name / student ID:
- Submitted source paths and version:
- Docker image and Python/GnuPG versions:
- Algorithm, compression, packet interoperability, and trust-model options with actual format checks:
- Related actual lecture PDF pages/titles and supplementary theory:
- Execution path used: course automated check / four role containers / both:
- Setup commands and public artifact paths:

## Part01: Key Generation and Exchange

- Answers to every checkpoint question in the [Part01 README](part01/README.md):
- Modified [student code](../../../labs/lab05/part01/starter/keys.py) and version:
- Public UIDs/full primary fingerprints for Alice, Bob, Charlie, and Eve; primary/subkey purposes and sizes:
- Public-key export/import and `primary_fingerprints` check results:
- Comparison of public metadata in Public Keyring and Secret Keyring listings:
- Independent trusted fingerprint reference, verification, and normal-recipient local certification:
- Subkey binding signature, SHA-1 v4 fingerprint/Long Key ID, and actual storage observations:
- How you checked private-key passphrase protection/file permissions and revocation-certificate preparation:
- Check commands and actual results:

## Part02: Hybrid Encryption and Packet Analysis

- Answers to every checkpoint question in the [Part02 README](part02/README.md):
- Modified [student code](../../../labs/lab05/part02/starter/encryption.py) and version:
- Alice-to-Bob encryption, Bob's decryption, and comparison with the original:
- Evidence of Alice's/Eve's decryption failures:
- Comparison of two ciphertexts of the same file and interpretation:
- Binary/ASCII Armor sizes and `--dearmor` observations:
- Packet records confirming Tags 1/18/11, PKESK v3/SEIPD v1, and disabled compression:
- AES-256 identifier/session-key length checks (no key value), SHA-1 MDC versus SHA-256 message signatures:
- Session-key extraction success and session-key-only decryption in a keyring without private keys:
- Description of the modified encrypted-data location and integrity-rejection result:
- Check commands and actual results:

## Part03: Multiple Recipients

- Answers to every checkpoint question in the [Part03 README](part03/README.md):
- [Part03 connection code](../../../labs/lab05/part03/starter/recipients.py) used and modified [Part02 encryption code](../../../labs/lab05/part02/starter/encryption.py):
- Charlie key preparation and public-key exchange results:
- Original-byte comparisons for every designated recipient in each configuration:
- Session-key equality among recipients of one ciphertext and comparison across separate ciphertexts:
- `measurements.csv` and actual measurements for the following nine configurations:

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

- Binary/disabled-compression confirmation and analysis of recipient overhead versus file size:
- Link between lecture K1/K2 labels and recipient-specific protection of the same session key:
- Check commands and actual results:

## Part04: Digital Signature

- Answers to every checkpoint question in the [Part04 README](part04/README.md):
- Modified [student code](../../../labs/lab05/part04/starter/signatures.py) and version:
- Decisions for Alice's valid signature, modified message, and modified signature:
- Mathematical validity of Eve's signature and the actual signer's full primary fingerprint:
- Comparison of missing-public-key and unestablished-identity-trust results:
- Process return codes and machine-readable statuses used for decisions:
- Full-fingerprint pinning and how signing subkeys were linked to primary keys:
- Distinguish Lab03 RSA-PSS from OpenPGP RSASSA-PKCS1-v1_5:
- Check commands and actual results:

## Part05: Sign and Encrypt

- Answers to every checkpoint question in the [Part05 README](part05/README.md):
- Modified [student code](../../../labs/lab05/part05/starter/messages.py) and version:
- Decryption results for Alice's and Eve's encryption-only messages to Bob:
- Creation and verification of an actual inline signed/encrypted message:
- Observations of outer Tags 1/18 and internal Tags 4/11/2 after decryption:
- Separate decryption, signature-validity, and sender-acceptance results for Eve's message presented as Alice's:
- Handling of plaintext when verification fails:
- `decisions.csv` and four decisions for three modes:

| Mode | Decryption success | Ciphertext integrity/MDC | Signature validity | Expected sender identity |
|---|---|---|---|---|
| Encryption Only | | | | |
| Signature Only | N/A | N/A | | |
| Sign and Encrypt | | | | |

- Check commands and actual results:

## Part06: Public Key Substitution Attack

- Answers to every checkpoint question in the [Part06 README](part06/README.md):
- Modified [student code](../../../labs/lab05/part06/starter/substitution.py) and version:
- Full-fingerprint comparison for Bob's and Eve's keys with the same UID:
- Substituted-key delivery to a separate Alice keyring and initial trust warning/state:
- Scope of the trust-check override and Eve's decryption result:
- Bob's decryption of a message Eve re-encrypted to Bob's genuine key:
- Verification comparison for an unchanged original/Alice signature versus a modified message:
- Distinguish Eve's reading an inline signed/encrypted message from impersonating Alice:
- How Bob's full fingerprint from an independent trusted channel blocked key substitution before encryption:
- Check commands and actual results:

## Part07: Web of Trust

- Answers to every checkpoint question in the [Part07 README](part07/README.md):
- Modified [student code](../../../labs/lab05/part07/starter/trust.py) and version:
- Alice's Ultimate starting point and actual `1/3/5` trust policy:
- Evidence distinguishing creation/distribution of Local and Exportable Certifications:
- Independent GNUPGHOMEs and exclusion of other trust paths for A–D:
- Thirteen cases in four experiment CSVs and combined `trust-results.csv`, distinguishing raw codes from meanings:

### Experiment A — Direct Certification

| Bob Ownertrust | Observed ownertrust value | Bob Validity code / meaning |
|---|---|---|
| Unknown | | |
| Never | | |
| Marginal | | |
| Full | | |

- Bob validity after direct local certification and evidence it is omitted from normal public export:

### Experiment B — Indirect Key Validation

| Bob Ownertrust | Observed ownertrust value | Bob Validity | Charlie Validity code / meaning |
|---|---|---|---|
| Unknown | | | |
| Never | | | |
| Marginal | | | |
| Full | | | |

- Bob's exportable Charlie certification, same UID, and valid-path evidence:

### Experiment C — Three Marginal Introducers

| Valid marginal introducers | Target key / UID | Validity code / meaning |
|---|---|---|
| 1 | | |
| 2 | | |
| 3 | | |

- Validity and Marginal ownertrust of three distinct introducer keys:

### Experiment D — Multi-depth Certification Chain

| Bob Ownertrust | Charlie Ownertrust | Charlie Validity | Dave Validity code / meaning |
|---|---|---|---|
| Full | Unknown | | |
| Full | Full | | |

- Distinguish ordinary certifications from Trust Signatures and automatic delegation:

- Interpretation distinguishing certification signatures, ownertrust, and key validity:
- Comparison with Lab04's CA, Trust Store, and CRL/OCSP:
- Check commands and actual results:

## Part08: Key Revocation and Forward Secrecy

- Answers to every checkpoint question in the [Part08 README](part08/README.md):
- Modified [student code](../../../labs/lab05/part08/starter/revocation.py) and version:
- Comparison showing whether session keys differ across messages:
- Assumption that Eve collected past ciphertexts and pre-compromise decryption result:
- Compromise scope: usable encryption subkey [E] and passphrase only, with a dummy primary [SC]:
- Compare Eve's successful archive decryption with failure to sign using Bob's primary:
- How compromise was reproduced only inside the temporary private area:
- Post-compromise decryption results for old messages:
- Separate execution records for Bob's revocation-certificate preparation, application, and distribution to Alice:
- New-encryption results for refreshed Alice and a participant without updated information:
- Post-revocation decryption of old ciphertext using the compromised key:
- Why session-key randomness differs from forward secrecy:
- Compare signing/encryption compromise, primary/subkey revocation, and expiration scopes:
- Check commands and actual results:

## Analysis and limitations

- Difference between this RSA/v4-key/SEIPD-v1 interoperability exercise and modern OpenPGP recommendations:
- Public fingerprint references, trust model, and attacker assumptions:
- Loss of temporary private keys upon container recreation and the reproduction procedure:
- Failed or unverified items, causes, and changes made:

# Lab05: File Encryption and Digital Signatures with OpenPGP

[한국어](../../../labs/lab05/README.md) | **English**

**Estimated time:** 6–8 hours across 2–3 sessions. **Environment:** Course Docker.
Complete all eight Parts. GnuPG performs the cryptographic algorithms; implement
tool invocation, key selection, status interpretation, and acceptance policies
in the Python 3 TODOs.

## Learning objectives and interoperability scope

Connect symmetric encryption from Lab02, RSA and signatures from Lab03, and
trust from Lab04 to actual file delivery. Explore encryption versus sender
authentication, hybrid-encryption efficiency, public-key substitution, the Web
of Trust, and the effects of private-key compromise and revocation.

This is an **interoperability exercise using RFC 4880 v4 RSA keys and packet
formats**. Use general RSA algorithm IDs and [SC]/[E] Key Flags. Select RSA
3072-bit, AES-256, SHA-256 message signatures, disabled compression, and the
`pgp` trust model explicitly. Message signatures use **RSASSA-PKCS1-v1_5**;
session-key protection uses **RSAES-PKCS1-v1_5**. Distinguish both from
Lab03's RSA-PSS format. The current
[RFC 9580](https://www.rfc-editor.org/rfc/rfc9580.html) defines modern OpenPGP and replaces RFC 4880;
[§12.4](https://www.rfc-editor.org/rfc/rfc9580.html#section-12.4) discourages
generating new RSA keys. Do not interpret this exercise's RSA and SEIPD v1
configuration as a modern recommended configuration. Elliptic-curve operations
are outside this lab's scope.

Unlike SHA-256 message signatures, v4 fingerprints and SEIPD v1 MDC use SHA-1.
Key version differs from each packet version. Confirm the following formats
through actual packet analysis rather than assuming an option generated them.

| Component | Format |
|---|---|
| Primary Key and Subkey | Version 4 |
| Public-Key Encrypted Session Key | PKESK version 3, Tag 1 |
| Encrypted Data | SEIPD version 1, Tag 18, MDC |
| Message Signature | Signature version 4, Tag 2, SHA-256 |
| One-Pass Signature | Tag 4 |
| Literal Data | Tag 11 |

Introduce SEIPD v2/AEAD only theoretically in [Part02](part02/README.md).
Check options supported by the installed version, such as `--rfc4880`; an option
such as `--force-mdc` alone does not prove the actual format. Never disable
integrity verification or globally bypass trust checks in normal experiments.

In the inspected GnuPG 2.4.4 environment, default recipient self-signature AEAD
preferences produced **draft Tag 20 AEAD** even with `--rfc4880`. This differs
from RFC 9580 SEIPD v2 (Tag 18). The shared wrapper also selects
`--default-preference-list 'AES256 SHA256 Uncompressed'` during key generation.
New keys without advertised AEAD preferences, while retaining MDC support,
produced observed PKESK v3 (Tag 1)/SEIPD v1 (Tag 18). The obsolete `--force-mdc`
has no effect in this environment and cannot establish the format.
**Existing keys' self-signature preferences do not change automatically.**
Regenerate earlier fixtures using the fresh-workspace procedure below and
inspect the packets again.

| Part | Topic | Main implementation and observations |
|---|---|---|
| [01](part01/README.md) | Key Generation and Exchange | RSA primary/encryption subkeys, public-key exchange, and full fingerprints |
| [02](part02/README.md) | Hybrid Encryption and Packet Analysis | Packets, armor, session keys, and tamper rejection |
| [03](part03/README.md) | Multiple Recipients | Compare 1, 2, and 3 recipients at three file sizes |
| [04](part04/README.md) | Digital Signature | Detached signatures, tampering, validity, and identity |
| [05](part05/README.md) | Sign and Encrypt | Actual inline signing/encryption and sender verification |
| [06](part06/README.md) | Public Key Substitution Attack | An Eve key with Bob's UID and a middle-person attack |
| [07](part07/README.md) | Web of Trust | Key certification, ownertrust, and key validity |
| [08](part08/README.md) | Key Revocation and Forward Secrecy | Private-key compromise, revocation distribution, and old-message decryption |

## Materials and experiment boundaries

- Each [Part guide](part01/README.md) and its `starter/`/`tests/`: Student code and Part checks.
- [student.py](../../../labs/lab05/student.py): Connects Part functions to shared tools; student TODOs live in each Part's code.
- [common.py](../../../labs/lab05/common.py): Shared tool for GnuPG with isolated keyrings and passphrase files.
- [setup.py](../../../labs/lab05/setup.py): Prepares runtime fixtures by calling your Part01 functions.
- [check.py](../../../labs/lab05/check.py): Checks actual encryption/decryption and rejection cases.
- [data/message.txt](../../../labs/lab05/data/message.txt), [data/notice.txt](../../../labs/lab05/data/notice.txt): Synthetic inputs.
- [Report template](REPORT_TEMPLATE.md): Record measurements and checkpoint answers.

Alice, Bob, Charlie, and Eve are fictional participants. Eve uses Bob's name
and email address in the UID but holds a different key. Use only the supplied
synthetic inputs and keys generated for this lab. Do not use personal keyrings,
real accounts, external mail servers, or public keyservers. Run all
cryptographic operations for Parts01–08 inside Docker. The optional Thunderbird
email exercise at the end is a separate exception using actual personal email.

The automated check stores private keys and each participant's passphrase file
separately inside the container under
`/tmp/course-lab05/<session>/actors/<name>/`. Passphrase files use permissions
`0600`, allowing only their owner to read and write. Keep only public exchange
materials in the repository's `labs/lab05/output/checker/exchange/`. Never put private
keys, passphrases, or raw session keys in the repository, shared directory,
execution logs, or report. Session-key extraction in Parts02, 03, and 08 and
private-key compromise in Part08 are **deliberate experiments using only
runtime-generated practice material**. Record comparisons and success/failure
only. Keep revocation certificates private until deliberately publishing them
in Part08.

## Environment preparation and execution order

Start Docker, then rebuild the shared image from the **repository root on the
host**. GnuPG is included in the Dockerfile; no separate package installation
is required.

```console
docker compose -f docker/compose.yml build course
docker compose -f docker/compose.yml up -d course
docker compose -f docker/compose.yml exec course bash
```

Run subsequent commands in **`/workspace` inside the course container**.

```console
cd /workspace
gpg --version
make -C labs/lab05 test
```

The shared image inspected on 2026-12-08 has GnuPG **2.4.4** and libgcrypt
**1.10.3**. Check your own build version and record actual packet observations.

`make test` checks materials and tools and should pass with the TODOs unfinished.
Record the actual GnuPG version and algorithm/interoperability options in your
report. Select recipients and signers by full primary-key fingerprint rather
than an email address or short key ID.
For normal encryption, compare the recipient's full fingerprint with an
independent trusted reference, then locally certify it. Before Part07, supplied
fixture preparation performs fingerprint checking/local certification in an
isolated sender keyring; Part07 implements and compares this with ownertrust.
Only explicitly designated Part06 attack calls may use
`allow_untrusted=True`. The shared wrapper and normal delivery retain the PGP
trust policy.

First implement `create_identity` and `export_public_key` in
[Part01 student code](../../../labs/lab05/part01/starter/keys.py). Setup uses these functions, so key preparation is
expected to fail while their TODOs remain. Follow the student file's and shared
tool's docstrings for the key-generation and passphrase-handling contracts.
Never print passphrases.

```console
python3 -m labs.lab05.setup --output labs/lab05/output/checker
```

Then implement the remaining Part01 functions and Parts02–08 in order and check
each Part.
Each Part directory contains `README.md`, `starter/`, and `tests/`. Follow the
Part guides linked in the table for detailed tasks and direct commands. Data
and Docker configuration remain shared; Part03 reuses Part02 functions.

```console
python3 -m labs.lab05.check --part 1
python3 -m labs.lab05.check --part 2
python3 -m labs.lab05.check --part 3
python3 -m labs.lab05.check --part 4
python3 -m labs.lab05.check --part 5
python3 -m labs.lab05.check --part 6
python3 -m labs.lab05.check --part 7
python3 -m labs.lab05.check --part 8
```

You can also select a Part with `make -C labs/lab05 grade PART=1`. Functions are
reused in later Parts, which require the earlier implementations. Check output
is local feedback; printing a fixed string cannot pass. Inspect public packet
records and measurements in the artifact path printed by the check.

The default workspace is `labs/lab05/output/checker`. Public artifacts are under
its `exchange/checks/partNN-.../`, while private observer keyrings remain inside
the container under that run's `/tmp/course-lab05/<session>/checks/`. Use the
following public files for observation.

| Part | Main public artifacts |
|---|---|
| 01 | `keys.colons`, `key-format.json`, `alice-public.asc`, `bob-public.asc` |
| 02 | `message-packets.txt`, `message-format.json`, `message.asc`, `dearmored.gpg`, `session-only.txt`, rejection-status records |
| 03 | `measurements.csv`, `*-packets.txt` for each size/recipient count |
| 04 | `valid-unknown-identity.status.txt`, `changed-document.status.txt`, `unknown-key.status.txt` |
| 05 | `signed-encrypted-packets.txt`, `signed-encrypted-format.json`, `decisions.csv`, `alice-authenticated.txt` |
| 06 | `untrusted-key-warning.status.txt`, `eve-captured.txt`, `bob-received.txt`, `bob-modified.txt` |
| 07 | `direct-certification.csv`, `indirect-validation.csv`, `marginal-introducers.csv`, `multi-depth-chain.csv`, `trust-results.csv`, raw trustdb observations |
| 08 | `old-message-*.gpg`, `after-compromise-*.txt`, `after-revocation-*.txt`, deliberately published `bob-revocation.asc` |

Setup refuses to overwrite an existing output directory. If recreating the
container removes private keys or you need a new experiment, select a fresh
output path and pass the same path to the check. Practice keys expire one day
after creation; prepare a new workspace for a later class as well.

```console
python3 -m labs.lab05.setup --output labs/lab05/output/checker-session02
python3 -m labs.lab05.check --part 1 --workspace labs/lab05/output/checker-session02
```

### Direct observation in four role containers

For role-based observation alongside the automated check, start four containers
using the same shared image. Run these commands from the **repository root on
the host**.

```console
mkdir -p labs/lab05/output/manual-exchange
docker compose -f docker/compose.yml --profile lab05 up -d lab05-alice lab05-bob lab05-charlie lab05-eve
docker compose -f docker/compose.yml --profile lab05 exec lab05-alice bash
```

Inside the **Alice container**, implement the Part01 functions before running:

```console
cd /workspace
python3 -m labs.lab05.actor init
python3 -m labs.lab05.actor gpg -- --list-keys
python3 -m labs.lab05.actor gpg -- --list-secret-keys
```

On first use, `init` prompts twice for a nonempty practice passphrase. Repeat for the other
roles by changing the service name to `lab05-bob`, `lab05-charlie`, or
`lab05-eve`. Run each role's GnuPG commands through `actor gpg --`, as above.
`GNUPGHOME=/tmp/lab05/gnupg` resides in each container's independent tmpfs;
exchange materials pass through `/exchange`. Its host path is
`labs/lab05/output/manual-exchange/`, separate from automated check fixtures.
Public keys are written to
`/exchange/public/` and public role information to `/exchange/actors/`. Do not
share private keys or passphrases. Recreating a container removes its keys;
prepare again and recheck full fingerprints afterward. The automated check and
the role containers use separate experimental keys.
This wrapper runs in batch mode. The interactive `--full-generate-key` and
`--edit-key` features listed in the Part guides are references, not literal commands to run
through it. Use `init`/the TODO functions for key generation and Part07's TODO
functions for trust changes.


## Submission and shutdown

Follow the [report template](REPORT_TEMPLATE.md) and submit your modified
student source, commands/public results/measurements from all eight Parts, and
**answers to every checkpoint question in each Part README**. Record the actual GnuPG version,
interoperability options, failures, and unverified items. Do not submit raw
session keys, private keys, passphrases, or complete private keyrings.
Instructors may assess using fresh runtime materials and source review.

Run `exit` in the container shell, then shut down from the **repository root on
the host**.

```console
docker compose -f docker/compose.yml --profile lab05 down
```

Private practice materials exist only in the container's temporary area. When
keys change for a later experiment, recheck public fingerprints and trust
relationships.

## References

- [Lecture PDF: 44 actual pages](../../../labs/lab05/%236_Crypto%20Application_Email%20Encryption.pdf)

- [RFC 4880: This lab's interoperability message format](https://www.rfc-editor.org/rfc/rfc4880.html)
- [RFC 9580: Modern OpenPGP](https://www.rfc-editor.org/rfc/rfc9580.html)
- [GnuPG command descriptions](https://www.gnupg.org/documentation/manuals/gnupg/Operational-GPG-Commands.html)
- [GnuPG key management](https://www.gnupg.org/documentation/manuals/gnupg/OpenPGP-Key-Management.html)
- [GnuPG statuses and record formats](https://github.com/gpg/gnupg/blob/master/doc/DETAILS)

## Optional: OpenPGP Email Challenge (+5 Bonus Points)

Connect to actual lecture PDF pages 41–44: **OpenPGP Key Distribution**,
**PGP/MIME and S/MIME**, **OpenPGP vs. S/MIME**, and **OpenPGP Email to Your
Instructor**. This optional assignment uses the student's own Thunderbird and
real mail account, separate from Parts01–08's Docker-only synthetic experiments.
Do not reuse disposable lab keys for an actual account or force the lab's
RSA/SEIPD v1 compatibility settings on real email.

| Item | Value |
|---|---|
| Recipient | `beb0396@korea.ac.kr` |
| Subject | `[Lab05] OpenPGP` |
| Instructor's Key ID | `0x4E1EF00A3F52719F` |
| Keyserver | [keys.openpgp.org](https://keys.openpgp.org/) |
| Bonus | +5 points |

1. Generate a personal OpenPGP key in Thunderbird or import an appropriate key.
2. Search the specified keyserver for the instructor's Key ID.
3. Verify the instructor's **full fingerprint** through a trusted independent channel such as a course announcement or in-person confirmation.
4. Import the verified public key and set Thunderbird's Key Acceptance.
5. Address the email/subject as above and enable **both encryption and digital signing**.
6. Include your name, student ID, and constructive course feedback in the body.
7. Provide your public key or an accessible method for the instructor to verify your signature.
8. Recheck the recipient, fingerprint, and protection settings, then send it yourself.

The instructor's full fingerprint is not supplied here. A Key ID is a lookup
aid rather than identity proof; do not guess the fingerprint or accept the key
before checking it. Thunderbird's **Key Acceptance is not the same trust model
as GnuPG's Web of Trust**. Email sending is not automated. Review account/key
settings afterward and never include passphrases or private keys in a report.
[Official Thunderbird OpenPGP guide](https://support.mozilla.org/en-US/kb/openpgp-thunderbird-howto-and-faq)

# Part07: Web of Trust

[한국어](../../../../labs/lab05/part07/README.md) | **English**

[Lab05 shared guide](../README.md) · [Submission report](../REPORT_TEMPLATE.md)

## Connection to the lecture

Use **actual PDF pages** of [#6_Crypto Application_Email Encryption.pdf](../../../../labs/lab05/%236_Crypto%20Application_Email%20Encryption.pdf),
not printed slide numbers. Related slide titles are:

- Page 26: **Public Key Authentication in Hierarchical PKI**
- Page 27: **Web of Trust**
- Page 28: **Web of Trust**
- Page 29: **Ownertrust vs. Key Validity**
- Page 30: **Key Validity Calculation**
- Page 31: **Web of Trust Example**

## Preparation and files to edit

Prerequisite implementations: [Part01](../part01/README.md) · [Part02](../part02/README.md). Their functions are reused in this Part.

- [Student code: starter/trust.py](../../../../labs/lab05/part07/starter/trust.py)
- [Check code: tests/check.py](../../../../labs/lab05/part07/tests/check.py)
- [Shared GnuPG tool](../../../../labs/lab05/common.py) and [synthetic inputs](../../../../labs/lab05/data/)

Run all commands in **`/workspace` inside the course container** after preparing
the environment in the shared guide. Follow its RSA 3072-bit/AES-256/SHA-256
interoperability settings and experiment boundaries. Use only the supplied
runtime-generated material; never leave private keys, passphrases, or raw
session keys in the repository, shared directory, logs, or report.

## Execution and checks

```console
cd /workspace
python3 -m labs.lab05.part07.tests.check
```

`python3 -m labs.lab05.check --part 7` or
`make -C labs/lab05 grade PART=7` checks the same Part. If you prepared a
different workspace, pass its path through `--workspace` to the check. Failure
is expected while TODOs remain. Inspect public artifacts and rejection cases
in the printed output path, and answer every checkpoint question below.

## Background

Key Validity concerns the basis for accepting a key/UID binding. Ownertrust
is a local judgment about the owner **as a certifier of other keys**. Unknown
means unset/uncertain; Never explicitly declines introducer trust. Exported
ownertrust values distinguish Unknown `2`, Never `3`, Marginal `4`, and Full
`5`; these differ from Key Validity codes in `--with-colons` output.

Use Alice's own key as the Ultimate starting point. Generate **Local
Certification** for a directly checked peer with
`certify_key(..., local=True)`, and use the default `local=False` for Bob's
**Exportable Certification** of Charlie. Displaying a fingerprint, making a
certification, and assigning ownertrust are separate actions.
[GnuPG local/exportable certification](https://www.gnupg.org/documentation/manuals/gnupg/OpenPGP-Key-Management.html)

Explicitly select `completes-needed=1`, `marginals-needed=3`, and
`max-cert-depth=5`. Depth limits certification paths; it is not a count of
automatic trust delegation. Ordinary certifications do not propagate a
certifier's ownertrust to other keys. **Delegation through OpenPGP Trust
Signatures is outside this lab's scope**.
[GnuPG trust thresholds](https://www.gnupg.org/documentation/manuals/gnupg/GPG-Configuration-Options.html)

```mermaid
flowchart LR
    subgraph view["Evaluation in Alice's keyring · Experiment B"]
        alice["Alice<br/>Own key: Ultimate"] -->|Locally certifies Bob's key| bob["Bob<br/>Validity: Full"]
        bob -->|Exportably certifies Charlie's key| charlie["Charlie<br/>Validity depends on Bob's ownertrust"]
        trust["Alice assigns Bob's ownertrust<br/>Unknown · Never · Marginal · Full"] -.->|Trust as a certifier| bob
    end
```

Solid arrows show certifications; the dotted arrow shows Alice’s local ownertrust
setting. Alice evaluates Charlie after importing his key with Bob’s certification;
ownertrust does not propagate to Charlie.

## Experiments

**Goal:** Distinguish key certification, ownertrust, and key validity in an
actual trust database. Implement `certify_key`, `set_ownertrust`, and
`key_validity`. Evaluate certification relationships with `--trust-model pgp`;
printing fixed trust labels is not a substitute.

| Step | Experiment |
|---|---|
| 07-1 | Alice imports Bob's and Charlie's public keys |
| 07-2 | Record initial key validity and ownertrust |
| 07-3 | Alice verifies Bob's fingerprint and locally certifies the UID on Bob's public key |
| 07-4 | Bob verifies Charlie's fingerprint and creates an exportable UID certification |
| 07-5 | Deliver Charlie's public key, including Bob's certification, to Alice |
| 07-6 | Alice changes Bob's ownertrust to Unknown, Never, Marginal, and Full in turn |
| 07-7 | Refresh the trust database and record Charlie's key-validity changes |
| 07-8 | Compare with Lab04's CA-based trust model |

Ownertrust is a local setting for how much to trust a key's owner to certify
other keys, separate from a key-certification signature. Record the complete
and marginal trust-path thresholds used in the experiment. Do not assume that
one introducer set to `Marginal` makes a key fully valid. Features to consult:
`--sign-key`, `--list-sigs`, `--check-sigs`, `--edit-key`, `--check-trustdb`, and
`--export-ownertrust`.

| Comparison | CA-based PKI | Web of Trust |
|---|---|---|
| Structure | Hierarchical | User-specific distributed certification relationships |
| Trust reference | Trusted Root CA | Self and trusted introducers |
| Key certification | CA certificate | Individual users' key-certification signatures |
| Decision | Certification path and validation policy | Certification path, ownertrust, and thresholds |
| Management | CA and Trust Store | Per-user keyring and trust settings |
| Revocation | Distribution via CRLs, OCSP, and related methods | Distribution of Revocation Signatures |

### Experiment A — Direct Certification

In an independent Alice keyring, verify Bob's full fingerprint and directly
certify his UID with `local=True`. Change only Bob's ownertrust through Unknown,
Never, Marginal, and Full; observe Bob remaining fully valid. Export the public
key normally and import it into a fresh observer to confirm that the local
certification is not distributed.

### Experiment B — Indirect Key Validation

Build `Alice -> Bob -> Charlie` in a separate keyring without other paths.
Arrows are ordinary certification signatures. Alice's certification of Bob is
local; Bob's certification of Charlie is exportable with `local=False`. Alice
does not directly certify Charlie. Import Charlie's public key with Bob's
certification into Alice's keyring, then change only Bob's ownertrust.

| Bob Ownertrust | Bob Validity | Expected meaning for Charlie |
|---|---|---|
| Unknown | Full | Insufficient validation |
| Never | Full | Insufficient validation |
| Marginal | Full | Marginal |
| Full | Full | Full |

### Experiment C — Three Marginal Introducers

Generate additional introducer keys only for this experiment. Three distinct
introducers directly checked/certified by Alice must each certify the **same
Charlie key and UID**. Assign Marginal ownertrust to all three and compare
isolated cases with one, two, and three certifications. Observe actual trustdb
validity reaching Full at the third valid certification under
`marginals-needed=3`. Do not count invalid introducers/signatures or
certifications over a different UID.

### Experiment D — Multi-depth Certification Chain

Generate Dave only for this experiment and construct
`Alice -> Bob -> Charlie -> Dave` in a separate keyring. Keep Bob's ownertrust
Full and compare these cases. Do not add an Alice certification directly over
Charlie or Dave.

| Case | Bob Ownertrust | Charlie Validity | Charlie Ownertrust | Expected meaning for Dave |
|---|---|---|---|---|
| 1 | Full | Full | Unknown | Insufficient validation |
| 2 | Full | Full | Full | Full |

Explain why Charlie's Full Validity does not automatically assign Full
ownertrust as an introducer. These cases assume valid keys/certifications and
no other trust paths. A–D run in independent GNUPGHOMEs; do not reuse
ownertrust/certifications from previous experiments.

Record **raw ownertrust/validity codes, meanings, and decisions** from
`direct-certification.csv`, `indirect-validation.csv`,
`marginal-introducers.csv`, `multi-depth-chain.csv`, and combined
`trust-results.csv`. A has four cases, B four, C three, and D two: 13 total.
In the inspected GnuPG 2.4.4 environment, Charlie's B codes are `q,q,m,f`, C
codes are `m,m,f`, and Dave's D codes are `q,f`. Here `q` denotes insufficient
validation; it is not the ownertrust value `3` for Never. Compare actual records
using `--list-sigs`, `--check-sigs`, `--export-ownertrust`, `--import-ownertrust`,
`--check-trustdb`, and `--with-colons --list-keys`.

## Expected observations

In A, Bob remains fully valid under all four ownertrust settings after direct certification. Compare B/C/D paths and thresholds above against actual trustdb output. Distinguish raw labels such as unknown/undefined from their meanings; record validity codes rather than substituting fixed strings or simulated results.

## Checkpoint Questions

1. How does Alice directly certifying Bob differ from setting Bob's ownertrust to Full?
2. Explain Charlie's observed validity under Unknown, Never, Marginal, and Full in relation to the thresholds.
3. Who sets and updates the trust references in Lab04 and in this lab?
4. Distinguish Unknown from Never and explain why directly certified Bob can remain fully valid under both.
5. Explain actual raw codes with one, two, and three marginal introducers, including the requirement to certify the same UID.
6. Explain why Charlie's validity and ownertrust can differ, and distinguish depth limits from trust delegation on the Dave path.

## Cleanup and reset

Rerunning the same Part check uses a fresh observation path. Distinguish current
artifacts from old runs; do not apply ad hoc revocation/ownertrust changes to
base participants' keyrings. Do not reuse manually modified trust state for
automated checks. After key expiry or container recreation, follow the
[shared guide](../README.md) to prepare a fresh workspace. Never submit private
keys, passphrases, or raw session keys.

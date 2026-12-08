# Lab05 Scenarios

[한국어](../../../labs/lab05/SCENARIO.md) | **English**

Each column shows one role's actions. Automated checks run all roles in a single `course` container with independent keyrings.

<a id="part01"></a>

## Part01 — Does this public key really belong to Bob?

**Public keys can be shared, but the name on a public key is not proof of identity.**
`setup` generates keys for all four participants. The diagram shows only Alice and Bob.
The checker tests exchange in a public-key-only observer keyring and local certification in a separate Alice keyring.

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice console
    participant B as Bob console
    participant V as Public-key observer console
    Note over A,B: Each participant keeps private keys in their own private keyring
    A->>A: create_identity() — generate RSA primary SC and encryption subkey E
    B->>B: create_identity() — generate RSA primary SC and encryption subkey E
    A->>A: export_public_key() — export Alice public key
    B->>B: export_public_key() — export Bob public key
    A->>V: Deliver Alice public key
    B->>V: Deliver Bob public key
    V->>V: import_key() — import both public keys
    V->>V: primary_fingerprints() — identify only the two primary fingerprints
    V->>V: Check no private keys, RSA3072, primary SC and subkey E
    B->>A: Deliver Bob public key
    Note over A,B: Compare Bob full fingerprint through an independent trusted channel, not just the supplied file
    A->>A: Locally certify the matching Bob key
    A->>A: Check that Bob key Validity is Full
```

<a id="part02"></a>

## Part02 — What do we encrypt, and with which keys, so that only Bob can read it?

Prerequisite: Alice has verified Bob's full fingerprint and locally certified his public key.
**Even though Alice encrypts the file, her private key cannot decrypt it unless Alice is included as a recipient.**

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice console
    participant B as Bob console
    participant E as Eve console
    participant X as Empty-keyring console
    A->>A: encrypt_file() — AES-encrypt plaintext with random session key K
    A->>A: Protect K with Bob public key — one PKESK and one SEIPD
    A->>B: Deliver ciphertext
    B->>B: decrypt_file() — recover K with Bob private encryption subkey
    B->>B: Decrypt with K and check MDC — matches the original
    A->>A: Try decrypting the same ciphertext with Alice private key — failure
    A->>E: Provide the same ciphertext
    E->>E: Decrypt with Eve private key — failure
    A->>A: Encrypt the same plaintext again — different ciphertext and K
    A->>A: Generate Armor then dearmor — preserve that Armor's packet bytes
    A->>X: Provide ciphertext only
    X->>X: Inspect outer packets only — inner Literal Data is not visible
    B->>B: extract_session_key() — recover K for the first message
    Note over B,X: Pass K within checker memory, never through shared files or logs
    B-->>X: Experimental session key K
    X->>X: decrypt_with_session_key() — recover plaintext without a private key
    Note over A,B: Separate tampering experiment — checker changes an encrypted-data byte
    B->>B: Decrypt tampered ciphertext — reject on integrity failure
```

<a id="part03"></a>

## Part03 — Do we encrypt the file multiple times when there are more recipients?

The diagram shows three recipients: Alice, Bob, and Charlie.
The checker runs nine conditions: three file sizes × three recipient counts.

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice console
    participant B as Bob console
    participant C as Charlie console
    participant E as Eve console
    Note over A,C: Recipient public keys and trust are already prepared
    A->>A: Encrypt the file once with one K — one SEIPD
    A->>A: Protect the same K with Alice, Bob, and Charlie public keys — three PKESKs
    A->>B: Deliver one multi-recipient ciphertext
    A->>C: Deliver the identical ciphertext
    A->>A: Unlock Alice PKESK with her private key, recover K and plaintext
    B->>B: Unlock Bob PKESK with his private key, recover K and plaintext
    C->>C: Unlock Charlie PKESK with his private key, recover K and plaintext
    Note over A,C: Checker compares K and plaintext equality without printing K
    A->>E: Provide the identical ciphertext
    E->>E: No PKESK for Eve — decryption fails
    A->>A: Repeat for 1, 2, 3 recipients and 1 KiB, 1 MiB, 10 MiB files
    A->>A: Record PKESK count, SEIPD count, and ciphertext size in CSV
```

<a id="part04"></a>

## Part04 — Does a valid signature alone prove that Alice sent the message?

The Bob column represents the checker's public-key-only verifier keyring.
It contains Alice's and Eve's public keys, but importing keys alone does not authenticate their identities.

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice console
    participant B as Bob verification console
    participant E as Eve console
    A->>A: sign_detached() — sign the file with Alice private primary key
    A->>B: Deliver plaintext and detached signature — contents are not hidden
    B->>B: verified_signer() — valid signature, return Alice primary fingerprint
    Note over B: Signature computation can be valid even without established identity trust
    B->>B: Change only the plaintext and verify — failure
    B->>B: Keep the plaintext, change only the signature and verify — failure
    E->>E: Sign the same plaintext with Eve private primary key
    E->>B: Deliver plaintext and Eve signature
    B->>B: verified_signer() — valid signature, return Eve primary fingerprint
    B->>B: verify_pinned() — reject because it differs from the expected Alice fingerprint
    Note over B: Compare in a separate keyring without Alice public key
    B->>B: Verify Alice signature — cannot verify without the public key
```

<a id="part05"></a>

## Part05 — What must we check separately when combining encryption and signatures?

Prerequisite: Senders have verified Bob's key, and Bob uses Alice's independently verified full fingerprint as his acceptance criterion.

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice console
    participant B as Bob console
    participant E as Eve console
    A->>B: Message encrypted with Bob public key, without a signature
    E->>B: Eve also encrypts a message with Bob public key
    B->>B: Both decrypt and pass MDC — neither proves Alice sent it
    Note over A,E: Also compare detached signatures only — decryption and MDC are N/A
    A->>B: Plaintext and Alice detached signature
    E->>B: Plaintext and Eve detached signature
    B->>B: Both signatures are valid — only Alice signature matches Alice fingerprint
    A->>A: sign_encrypt() — sign with Alice private key, then encrypt for Bob
    A->>B: Ciphertext containing an inline signature
    B->>B: decrypt_verify() — check decryption and MDC
    B->>B: Verify the inner signature and compare Alice full fingerprint
    B->>B: All checks pass — save authenticated plaintext
    E->>E: Sign with Eve private key, then encrypt for Bob
    E->>B: Present the message as if Alice sent it
    B->>B: Decryption, MDC, and signature computation pass, but Alice fingerprint does not match
    B->>B: Reject as an Alice message — preserve existing output
```

<a id="part06"></a>

## Part06 — What happens if Alice receives Eve's key instead of Bob's?

**Eve's key has Bob's name and email, but a different full fingerprint.**
This diagram groups comparisons in explanatory order. The checker tests fingerprint-based rejection first.

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice console
    participant E as Eve console
    participant B as Bob console
    E->>A: Provide Eve public key bearing Bob UID
    A->>A: Try encryption under default trust policy — reject the unvalidated key
    Note over A,E: Bypass the warning with allow_untrusted=True only for this attack experiment
    A->>E: Encrypt to Eve key, mistakenly accepted as Bob key
    E->>E: Decrypt with Eve private key — read plaintext successfully
    Note over A,B: The real Bob private key cannot read this initial ciphertext
    E->>E: Re-encrypt with the verified and locally certified real Bob public key
    E->>B: Deliver the re-encrypted message
    B->>B: Decryption succeeds — this alone does not reveal that Eve read it
    Note over A,B: Compare relaying plaintext covered by Alice detached signature
    A->>B: Provide Alice detached signature over the original plaintext
    B->>B: Alice signature remains valid if the relayed plaintext is unchanged
    E->>B: Deliver modified plaintext re-encrypted for Bob
    B->>B: Decryption succeeds, but original Alice signature verification fails
    Note over A,E: Even signed-and-encrypted contents are visible to a substituted recipient
    A->>E: Message signed by Alice and encrypted to Eve key
    E->>E: Decryption and Alice signature verification succeed — confidentiality is already lost
    E->>B: Sign modified plaintext with Eve key and encrypt for Bob
    B->>B: Eve signature is valid, but reject because Alice fingerprint does not match
    Note over A: Apply the defense before the initial encryption
    A->>A: recipient_matches() — check the independently verified full Bob fingerprint
    A->>A: Reject a candidate keyring containing only Eve key, accept the real Bob key
```

<a id="part07"></a>

## Part07 — When should we trust someone else's key certifications?

All decisions are made **in Alice's keyring**. `Validity` describes the grounds for accepting a key–UID binding;
`Ownertrust` describes how much its owner is trusted to certify other keys.
Each experiment and comparison condition uses a separate keyring.
Validity codes: `q` = insufficient validation, `m` = marginal validity, `f` = full validity.

### A. Alice verified Bob directly

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice console
    participant B as Bob console
    participant V as New verifier console
    B->>A: Bob public key
    A->>A: Verify the fingerprint independently, then certify_key(local=True)
    loop Set Bob Ownertrust to Unknown, Never, Marginal, and Full in turn
        A->>A: set_ownertrust(), then check key_validity()
        Note over A: Bob Validity stays Full in all cases because Alice certified him directly
    end
    A->>V: Deliver Bob public key through a normal export
    V->>V: Import and inspect — Alice local certification is not transferred
```

### B. Bob, whom Alice verified, certified Charlie

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice console
    participant B as Bob console
    participant C as Charlie console
    B->>A: Bob public key
    A->>A: Verify Bob full fingerprint and certify locally — Bob Validity Full
    C->>B: Charlie public key
    B->>B: Verify Charlie fingerprint, then certify_key(local=False)
    B->>A: Charlie public key carrying Bob exportable certification
    A->>A: Import the public key with its certification
    Note over A: Alice does not certify Charlie directly
    loop Set Bob Ownertrust to Unknown, Never, Marginal, and Full in turn
        A->>A: Update trust database, then inspect Charlie Validity
        Note over A: Results in order are q, q, m, f
    end
```

When Bob's Ownertrust is Full, his certification of Charlie supplies sufficient evidence.
One marginally trusted introducer does not meet `marginals-needed=3`.

### C. What happens with three marginally trusted introducers?

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice console
    participant I1 as Introducer 1 console
    participant I2 as Introducer 2 console
    participant I3 as Introducer 3 console
    Note over A,I3: Checker generates extra keys, all introducers certify the same Charlie key and UID
    A->>A: Directly certify all three introducer keys and set each Ownertrust to Marginal
    I1->>I1: Make an exportable certification of Charlie key
    I2->>I2: Make an exportable certification of Charlie key
    I3->>I3: Make an exportable certification of Charlie key
    I1->>A: First certification of Charlie
    A->>A: Independent condition with one certification — Charlie Validity m
    I2->>A: Second certification of Charlie
    A->>A: Independent condition with two certifications — Charlie Validity m
    I3->>A: Third certification of Charlie
    A->>A: Independent condition with three certifications — Charlie Validity f
```

### D. Does a valid Charlie key automatically make Charlie's certifications trusted?

```mermaid
sequenceDiagram
    autonumber
    participant A as Alice console
    participant B as Bob console
    participant C as Charlie console
    participant D as Dave console
    A->>A: Locally certify Bob key, set Bob Ownertrust to Full
    C->>B: Charlie public key
    B->>A: Charlie public key certified by Bob
    A->>A: Charlie Validity Full
    D->>C: Dave public key
    C->>A: Dave public key certified by Charlie
    A->>A: Condition 1 — Charlie Ownertrust Unknown
    Note over A: Charlie Validity f, but Dave Validity q
    A->>A: Condition 2 — Charlie Ownertrust Full
    Note over A: Charlie Validity f and Dave Validity f
```

<a id="part08"></a>

## Part08 — Does revoking a key also protect messages that have already been exposed?

Alice's keyring is cloned to compare **receiving and not receiving revocation information**.
The compromised material is Bob's private encryption subkey and the passphrase needed to use it.
The private signing primary key is not exposed.

```mermaid
sequenceDiagram
    autonumber
    participant A as Updated Alice console
    participant S as Stale Alice console
    participant B as Bob console
    participant E as Eve experiment console
    Note over A,S: Initially independent keyrings with the same Bob public key and local certification
    loop Three different past messages
        A->>B: Encrypt and deliver each message with a new K
        A->>E: Assume Eve collects the same ciphertext
        E->>E: No Bob private key — decryption fails
    end
    Note over B,E: Simulate compromise — checker copies material only within container-private temporary storage
    B-->>E: export_secret_key() — private encryption subkey and passphrase are exposed
    E->>E: Try signing with Bob primary key — fail because its private material is absent
    E->>E: Decrypt all three collected past ciphertexts — success
    B->>A: Distribute the previously generated Bob primary-key revocation certificate
    A->>A: apply_revocation() — apply revocation information to the local keyring
    A->>A: Try new encryption to Bob — reject the revoked key
    Note over S: Keyring without revocation information stays unchanged
    S->>S: Try new encryption to Bob — success
    B->>E: Distribute the same revocation certificate
    E->>E: apply_revocation(), then decrypt the past ciphertexts again
    Note over E: All still succeed — the compromised decryption key has not disappeared
```

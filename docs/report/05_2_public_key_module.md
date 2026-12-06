## Public Key Cryptosystem Module

<!--
OWNER: Mariam Tarek
PHASE QUESTION ANSWERED: Phase 2 Q2: What is the role of the public key cryptosystem module?
SOURCE: backend/app/crypto/rsa_module.py, hybrid_crypto.py, tests/test_rsa.py, tests/test_hybrid.py
TODO before submission: once aes_module, hashing_module and integrity_module are merged,
re-run test_hybrid.py and update the "Testing" subsection (stand-ins no longer used).
-->

### Overview and Role

The public key cryptosystem module solves the problem that symmetric encryption alone
cannot: two users who have never met must agree on a secret key, and the receiver must be
able to confirm who sent a message. The module implements RSA [3] and fulfils two roles
in the suite:

1. **Key transport (confidentiality).** Every message is encrypted with a fresh AES
   session key. RSA-OAEP encrypts that session key with the recipient's public key, so
   only the holder of the matching private key can recover it.
2. **Digital signatures (authenticity, integrity and non-repudiation).** RSA-PSS signs
   every message with the sender's private key. Anyone holding the sender's public key can
   verify that the message was produced by the sender and has not been modified, and the
   sender cannot later deny having sent it.

RSA is not used to encrypt message content directly. With a 2048-bit key, RSA-OAEP can
encrypt at most 190 bytes per operation, and RSA operations are orders of magnitude slower
than AES (measured in Chapter 6). The module therefore combines RSA with AES in a
**hybrid encryption** scheme: AES-256-GCM [1], [2] encrypts the data of any length, and
RSA delivers only the 32-byte AES key. The module consists of two files: `rsa_module.py`,
which provides the RSA primitives, and `hybrid_crypto.py`, which combines them with the
block cipher and hashing modules into a complete send and receive pipeline.

### RSA Key Pair Generation

Each user receives an RSA key pair when registering. Table 5.2.1 lists the parameters.

| Parameter | Value | Justification |
|---|---|---|
| Modulus size | 2048 bits (minimum enforced) | Provides 112-bit security strength, acceptable under NIST guidance [11] |
| Public exponent | 65537 | Standard value; efficient and avoids the weaknesses of very small exponents |
| Private key format | PKCS#8 PEM | Standard, library-independent format |
| Public key format | SubjectPublicKeyInfo PEM | Standard format; used to compute key fingerprints |
| Random source | PyCryptodome's cryptographically secure generator | Unpredictable primes |

: Table 5.2.1: RSA key generation parameters

The function `generate_rsa_keypair()` rejects any request for a key shorter than 2048 bits,
so a weaker key cannot be created by mistake. It returns the private key **unencrypted**:
protecting the key at rest is the responsibility of the key management module
(Section 5.4), which encrypts it with a key derived from the user's password. This
separation keeps each module focused on a single concern. Keys pass between modules only
as PEM-encoded bytes, never as library objects, which keeps the module interfaces
independent of any particular cryptographic library.

### RSA-OAEP Encryption of the Session Key

"Textbook" RSA, computing $c = m^e \bmod n$ directly, is unsuitable in practice. It is
deterministic, so identical messages produce identical ciphertexts and an attacker can
confirm guesses, and it is malleable, so ciphertexts can be manipulated in predictable
ways. Optimal Asymmetric Encryption Padding (OAEP) [3] addresses both weaknesses by
combining the message with random data through a mask generation function before
encryption. The module uses OAEP with SHA-256 as both the hash function and the basis of
the mask generation function (MGF1-SHA-256).

The padding consumes part of the key's capacity. For a $k$-byte modulus and a hash of
$h$ bytes, OAEP can encrypt at most $k - 2h - 2$ bytes, which is $256 - 64 - 2 = 190$
bytes for RSA-2048 with SHA-256. The 32-byte session key fits comfortably.
`rsa_encrypt()` checks the limit explicitly and rejects longer input with an error
directing the developer to hybrid encryption.

Decryption failures are reported with a single generic `DecryptionError`, whatever their
cause: a wrong key, a modified ciphertext or a truncated ciphertext. This design decision
is deliberate. Bleichenbacher [9] and Manger [10] showed that an attacker who can
distinguish *why* RSA decryption failed can decrypt ciphertexts by submitting many
modified versions and observing the responses. Exposing no such distinction removes this
"oracle".

### RSA-PSS Digital Signatures

Signing follows the hash-then-sign approach: the data is hashed with SHA-256 [4], and the
digest is signed with the private key using the Probabilistic Signature Scheme (PSS) [3].
PSS adds a random salt to every signature, so signing the same data twice produces two
different signatures, both valid. Unlike the older PKCS#1 v1.5 signature scheme, PSS has
a formal security proof, which is why it is recommended for new applications.

The salt length was fixed at 32 bytes, equal to the SHA-256 digest size, as recommended in
RFC 8017 [3] and required by TLS 1.3 [8]. The initial design specified the maximum salt
length. However, the signer and verifier must agree on the salt length, so it was pinned
to the standard value to avoid valid signatures failing verification.

`rsa_verify()` returns `True` or `False` and never raises an exception for an invalid
signature, whether the signature is wrong, malformed, or made with a different key or for
different data. It raises an error only when the public key itself is invalid, which
indicates a programming or data error rather than an attack.

### Hybrid Encryption Pipeline

`hybrid_crypto.py` implements no algorithm itself. It calls the other modules in a fixed
order, and that order provides the security. Its two functions, `encrypt_message()` and
`decrypt_message()`, produce and consume the shared message format defined in
`schemas.py` (Section 3).

**Sending.** Table 5.2.2 shows the steps performed when Alice sends a message to Bob.

| Step | Operation | Module | Result |
|---|---|---|---|
| 1 | Generate a random 256-bit session key | Block cipher | One-time key, never reused |
| 2 | Encrypt the plaintext with AES-256-GCM | Block cipher | Nonce, ciphertext, authentication tag |
| 3 | Encrypt the session key with Bob's public key (RSA-OAEP) | Public key | Encrypted key |
| 4 | Assemble the message header and encrypted content | Hybrid | Unsigned message |
| 5 | Compute SHA-256 over the signing payload | Hashing | Content hash |
| 6 | Sign the signing payload with Alice's private key (RSA-PSS) | Public key | Signature |

: Table 5.2.2: Send pipeline

The **signing payload** is a canonical encoding of every message field except the content
hash and the signature themselves: version, message identifier, sender, recipient,
timestamp, algorithm names, encrypted key, nonce, ciphertext and tag. Fields are
serialized as JSON with sorted keys and no whitespace, so the sender and receiver always
produce byte-for-byte identical input. Because every field is signed, no part of the
message, including the sender's name or the timestamp, can be altered without detection.

**Receiving.** Table 5.2.3 shows the checks performed when Bob receives a message. Every
verification step runs *before* any decryption, cheapest first, and the first failure
stops processing.

| Step | Check | Error raised on failure |
|---|---|---|
| 0 | Protocol version and algorithms are supported | `CryptoError` |
| 1 | Recomputed SHA-256 hash equals the content hash | `IntegrityError` |
| 2 | RSA-PSS signature is valid for Alice's public key | `InvalidSignatureError` |
| 3 | Message identifier is new and timestamp is within the allowed window | `ReplayError`, `ExpiredMessageError` |
| 4 | Session key decrypts with Bob's private key (RSA-OAEP) | `DecryptionError` |
| 5 | Ciphertext decrypts and the GCM tag verifies | `DecryptionError` |

: Table 5.2.3: Receive pipeline

A decrypted message is returned only when all six steps succeed. It includes the
fingerprint of the sender's public key, which the user interface displays so that users
can confirm they hold the correct key for their contact.

### Design Decisions

Table 5.2.4 summarizes the main design decisions, the alternatives considered and the
reasons for each choice.

| Decision | Alternative rejected | Rationale |
|---|---|---|
| Fresh session key and nonce for every message | One key reused for all messages (as in the project's skeleton code) | Reusing an AES-GCM key and nonce pair breaks both confidentiality and integrity |
| Sign every field of the message | Sign only the ciphertext | Otherwise the sender, recipient or timestamp could be changed without detection |
| Verify before decrypting | Decrypt first, then check | Forged messages are rejected before any private-key operation |
| Replay check *after* the signature check | Replay check first | Otherwise a forged message reusing a genuine message's identifier would cause the genuine message to be rejected later |
| Reject unsupported versions and algorithms | Accept any algorithm named in the message | Prevents downgrade attacks if more algorithm options are added |
| Digital signatures for messages | HMAC with a shared key | With HMAC the recipient could forge messages "from" the sender; signatures provide non-repudiation |
| One generic error for every RSA decryption failure | Detailed error messages | Prevents padding-oracle attacks [9], [10] |
| Keys exchanged as PEM bytes | Library key objects | Library-independent interfaces between modules |

: Table 5.2.4: Design decisions

The hybrid module was also designed for **parallel development**. It imports the other
cryptographic modules as modules (for example `aes_module.aes_encrypt`) rather than
importing individual functions. As a result, it loads and can be tested before
teammates' modules are complete, as described in the next subsection.

### Testing

The module is covered by 85 automated tests written with pytest: 41 for `rsa_module.py`
and 44 for `hybrid_crypto.py`. All tests pass. Table 5.2.5 groups them by purpose.

| Group | Tests | What is verified |
|---|---|---|
| Key generation | 8 | Key size, exponent, formats, key pair consistency, rejection of keys below 2048 bits |
| RSA-OAEP | 14 | Round trip, randomized output, 190-byte boundary, rejection of wrong keys and modified or truncated ciphertexts, identical error messages, SHA-256 parameter |
| RSA-PSS | 12 | Valid signatures, randomized salt, rejection of modified data, wrong keys and malformed signatures, 32-byte salt parameter |
| Invalid keys | 7 | Clear errors for corrupted keys or a public key used in place of a private key |
| Hybrid sending | 8 | Field sizes, plaintext hidden, correct hash and signature, fresh key and nonce per message |
| Hybrid receiving | 9 | Round trip for empty, Unicode and 100 KB messages; survives JSON transport |
| Attack simulations | 27 | Tampering with each of 8 fields (with and without recomputing the hash), impersonation, interception, replay, expired and future timestamps, downgrade |

: Table 5.2.5: Public key and hybrid module tests

Three testing techniques strengthen these results:

- **Exact error checking.** Each attack test asserts not only that the message is
  rejected, but that it is rejected by the *intended* step. For example, a field changed
  without recomputing the hash must raise `IntegrityError`, and the same change with a
  recomputed hash must raise `InvalidSignatureError`. This verifies the pipeline order
  itself.
- **A spy on decryption.** One test replaces the decryption functions with versions that
  fail if called, then submits a forged message. The message is rejected and decryption
  never runs, which confirms that verification happens before decryption.
- **Test doubles.** While the block cipher, hashing and integrity modules were still in
  development, the tests supplied small stand-in implementations that follow the
  interface contract. Each stand-in is used only when the real function does not exist
  yet, so the same tests automatically run against the real modules once they are merged.

### Limitations

- **No forward secrecy.** Session keys are protected by the recipient's long-term RSA
  key. If that private key were compromised, every past message encrypted for it could
  be decrypted. Protocols such as TLS 1.3 [8] avoid this with ephemeral key exchange.
- **Server-side private keys.** Private keys are stored on the server (encrypted) and
  unlocked in memory during a session, as discussed in Section 3. A production messenger
  would keep them on the user's device.
- **Key size and performance.** RSA-2048 keys and signatures are 256 bytes each. Elliptic
  curve cryptography offers equivalent security with much smaller keys and faster
  operations.
- **Key material in memory.** Python offers no reliable way to erase secret values from
  memory after use, so session keys remain in memory until the garbage collector reclaims
  them.
- **One recipient per message.** Group messages would require one encrypted session key
  per recipient.
- **Quantum computing.** A large-scale quantum computer running Shor's algorithm would
  break RSA. Migrating to post-quantum algorithms is outside the scope of this project.

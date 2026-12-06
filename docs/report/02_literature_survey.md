# Literature Survey

<!--
OWNER: Lujy
MARKING: "Literature survey" (25%). Top grade requires CRITICAL EVALUATION AND
SYNTHESIS, not just description: compare options, state weaknesses, and justify why
the project chose what it chose. End with the gap or need this project addresses.
TARGET: 4 to 6 pages, 10+ references (standards, RFCs, papers, textbooks).
-->

## Symmetric Encryption and Block Cipher Modes

<!-- DES → 3DES → AES; modes ECB, CBC, CTR, GCM; why ECB leaks patterns; why
     authenticated encryption (GCM) is preferred; nonce reuse risks. -->

## Public Key Cryptosystems

<!-- RSA vs ECC (key sizes, speed, security level); textbook RSA weaknesses;
     PKCS#1 v1.5 vs OAEP (Bleichenbacher attack) and v1.5 signatures vs PSS. -->

## Hash Functions and Message Authentication

<!-- MD5 and SHA-1 collisions (why they are broken), SHA-2 family; HMAC vs plain hash;
     hash vs MAC vs digital signature. -->

## Key Management and Key Derivation

<!-- Key distribution problem; PKI and certificates; KDFs: PBKDF2, scrypt, Argon2, HKDF;
     storing keys at rest. -->

## Authentication Mechanisms

<!-- Password-based (hashing, salting, bcrypt), certificate-based, tokens;
     common attacks (brute force, enumeration). -->

## Secure Communication Protocols and Existing Systems

<!-- TLS 1.3, PGP, Signal Protocol: what they do, how our design compares
     (e.g. Signal has forward secrecy and client-side keys; ours does not). -->

## Summary and Research Gap

<!-- A comparison table of the options above and which were chosen and why,
     then the gap this project fills (e.g. an educational, fully tested,
     modular suite that integrates all primitives end to end). -->

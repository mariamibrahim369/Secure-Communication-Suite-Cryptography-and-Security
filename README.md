# Secure Communication Suite

CSE461 Cryptography and Security project (Ain Shams University, Fall 2026).
A Python application that combines AES, RSA and SHA-256 to secure communication:
hybrid encryption, digital signatures, key management and authentication.

## Structure

- `backend/app/crypto/`: AES, RSA, hashing, integrity and the hybrid encryption pipeline
- `backend/app/key_management/`: key generation, distribution and storage
- `backend/app/authentication/`: user authentication
- `backend/app/communication/`: secure messaging and WebSockets
- `backend/app/api/`: FastAPI routes
- `backend/app/database/`: database models and session
- `backend/tests/`: unit and end-to-end tests
- `frontend/`: React UI
- `docs/`: interface contract, SRS, architecture, test results and report

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows  (source .venv/bin/activate on Linux/macOS)
pip install -r requirements.txt
cp .env.example .env          # then edit the values
```

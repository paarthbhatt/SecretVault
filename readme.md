# SecretVault Enterprise 🏰🔐

**The Ultimate Secure API Key Management System**

A professional-grade, enterprise-oriented API key storage and management solution featuring robust AES encryption, multi-backend support, and zero-knowledge architecture. Designed for developers and organizations demanding uncompromising security and usability.

---

## 🚀 Features

- **🛡️ Strong Encryption**: AES-128 encryption via Fernet, key derived with PBKDF2-HMAC-SHA256 and 100,000 iterations
- **🔑 Zero-Knowledge Security**: Master password is never stored, only used for key derivation
- **💾 Multi-Backend Storage**: Choose from in-memory, encrypted JSON file, or SQLite database
- **🎯 Intuitive Enterprise UX**: Beautiful ASCII branding, emoji-rich interface, and clear prompts
- **🔒 Platform Security**: Secure password entry, optional restrictive file permissions (Unix)
- **📊 Audit-Ready Database**: SQLite backend includes timestamps for all records

---

## 🎨 Brand Identity

**SecretVault** combines enterprise security standards with developer-centric design.  
Our distinctive ASCII logo and expressive interface reflect a commitment to both safety and user experience.

```text
╔════════════════════════════════════════════════════════════════════╗
║                                                                  ║
║   🏰✨ WELCOME TO THE LEGENDARY SECRET VAULT ✨🏰                ║
║                                                                  ║
║      ┌────────────────────────────────────────────────────┐      ║
║      │   ____                                             │      ║
║      │  |    |  _____  _____   ___   ___   ___            │      ║
║      │  | [] | |     ||  _  | |   | |   | |   |           │      ║
║      │  |____| |_____| \___/  |___| |___| |___|           │      ║
║      │       🗝️  Guarding Your Digital Treasures! 🗝️      │      ║
║      └────────────────────────────────────────────────────┘      ║
║                                                                  ║
║   🧙‍♂️ Only the worthy may unlock its mysteries...               ║
╚════════════════════════════════════════════════════════════════════╝
```

---

## Installation

### Dependencies

Install Python 3.6+ and the required library:

```bash
pip install cryptography
```

### Quickstart

Run the main script:

```bash
python secretvault.py
```

---

## Usage

### Interactive Workflow

1. **Authenticate**: Enter your master password (minimum 8 characters, never stored)
2. **Choose Storage Backend**:
   - 1️⃣ In-Memory Potion (temporary)
   - 2️⃣ File Scroll (persistent encrypted JSON)
   - 3️⃣ Database Crystal (SQLite with audit logs)
3. **Main Menu**:
   - Store, retrieve, list, or delete API keys

All keys are encrypted using your master password and only accessible during authenticated sessions.

### Typical Session

```bash
$ python secretvault.py

╔════════════════════════════════════════════════════════════════════╗
║   🏰✨ WELCOME TO THE LEGENDARY SECRET VAULT ✨🏰                ║
... (art continues)
🌟 Vault Authentication - Prove your worth, Guardian!
Enter your master password: [hidden]
🟢 Authentication successful! The vault doors creak open... 🏰

📦 Choose Your Storage Artifact:
  1️⃣  In-Memory Potion (temporary magic)
  2️⃣  File Scroll (JSON parchment)
  3️⃣  Database Crystal (SQLite relic)
🪄 Enter your choice (1-3): 2
📜 Using File Scroll! 📰

🏰 SECRET VAULT MAIN MENU - Choose your quest! 🏰
  1️⃣  Store a new API Key 🗝️
  2️⃣  Retrieve an API Key 🔍
  3️⃣  List all Services 🗂️
  4️⃣  Delete a Service 🗑️
  5️⃣  Exit the Vault 🚪
🪄 Pick your quest (1-5): 1

🗝️  Store New API Key - Add a treasure to the vault!
🐉 Service Name: GitHub
🧙‍♂️ API Key (hidden): [hidden]
🎉 The 'GitHub' key is now guarded by dragons! 🐲
```

---

## Storage Options

### 1. In-Memory Potion
- **Use Case**: Session-only, ephemeral secrets
- **Persistence**: Lost on exit
- **Security**: Encrypted in RAM

### 2. File Scroll (encrypted_secrets.json)
- **Use Case**: Persistent, local, encrypted storage
- **Security**: Encrypted JSON file, optionally with restrictive (0o600) permissions on Unix

### 3. Database Crystal (secrets.db)
- **Use Case**: Persistent, queryable storage with audit logs
- **Security**: Parameterized queries, encrypted fields, timestamps

---

## Security Features

### Encryption Details

- **Algorithm**: AES-128 (Fernet authenticated encryption)
- **Key Derivation**: PBKDF2-HMAC-SHA256, 100,000 iterations
- **Salt**: Static salt (demo), replace with random salt in production
- **Password Input**: Hidden using `getpass`

### Password Security

- **Zero-Knowledge**: Password is never stored, only used for key derivation
- **WARNING**: Forgotten master password means data is unrecoverable

### File Security

- **Permissions**: On Unix, set to 0o600 (owner read/write only)
- **Corruption Detection**: Handles JSON parsing/decryption errors gracefully

### Wrong Password Detection

- Detects wrong password by attempting decryption and reporting errors clearly

---

## Storage Formats

### File Storage Format (`secrets.json`)

```json
{
  "service_name": "encrypted_api_key_base64"
}
```

### Database Schema (`secrets.db`)

```sql
CREATE TABLE api_keys (
    service_name TEXT PRIMARY KEY,
    encrypted_key TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## Error Handling & UX

- **Wrong Password**: "Authentication failed: Incorrect password"
- **Empty Input**: "Service name cannot be empty"
- **Decryption Failure**: "Decryption failed! Data may be corrupted or password is incorrect"
- **File Corruption**: "Corrupted secrets file! Cannot parse JSON data"
- **Database Errors**: "Error saving to database: [error]"

---

## Security Recommendations

1. **Use a Strong Master Password**: At least 12 characters, unique
2. **Backup Your Data**: Save copies of `secrets.json` or `secrets.db`
3. **Check File Permissions**: Ensure only you can read/write vault files
4. **Do Not Share Password**: No recovery if forgotten
5. **Run on Trusted Systems**: Avoid public/shared computers

---

## Technical Implementation Notes

- **Cryptography**: Fernet (AES+HMAC), PBKDF2-HMAC-SHA256
- **Storage**: Python dict, JSON, SQLite3
- **Zero-Knowledge**: No master password storage
- **Cross-Platform**: Works on Linux, macOS, Windows

---

## License

MIT License

---

**SecretVault Enterprise:** Where your secrets are guarded by dragons and protected by cryptography. 🏰🐲✨
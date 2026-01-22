# Password Manager - Technical Guide

## Table of Contents
1. [Overview](#overview)
2. [How Keys Are Generated](#how-keys-are-generated)
3. [How Keys Are Stored](#how-keys-are-stored)
4. [How Keys Are Used](#how-keys-are-used)
5. [Complete Security Architecture](#complete-security-architecture)
6. [File Format & Data Structure](#file-format--data-structure)
7. [Common Questions & Answers](#common-questions--answers)

---

## Overview

This password manager uses **symmetric encryption** - meaning the same key (derived from your master password) is used to both encrypt and decrypt your data. The key is **never stored** - it's generated on-the-fly every time you enter your master password.

**Key Concept**: Your master password is like a recipe. The encryption key is like the final dish. We only store the encrypted data - never the recipe or the dish itself.

---

## How Keys Are Generated

### Step-by-Step Process

1. **User enters master password** (e.g., "MySecurePass123!")
   - This is just plain text at this point

2. **Salt is retrieved or generated**
   - **New file**: A random 16-byte salt is generated using `os.urandom(16)`
   - **Existing file**: The salt is read from the first 16 bytes of the `.pwm` file
   - **Why salt?** Prevents rainbow table attacks and ensures identical passwords produce different keys

3. **PBKDF2 Key Derivation**
   - **Algorithm**: PBKDF2-HMAC-SHA256
   - **Iterations**: 100,000 (configurable in `config.py`)
   - **Output length**: 32 bytes (256 bits)
   - **Process**: 
     ```
     Master Password + Salt → PBKDF2 (100,000 iterations) → 32-byte key
     ```

4. **Key encoding**
   - The 32-byte key is base64-encoded to create a Fernet-compatible key
   - Fernet requires a URL-safe base64-encoded 32-byte key

### Code Reference

```python
# From crypto.py - derive_key_from_password()

def derive_key_from_password(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),      # Hash algorithm
        length=32,                       # Output: 32 bytes = 256 bits
        salt=salt,                       # Unique salt per file
        iterations=100000,               # Slow down brute force attacks
        backend=default_backend()
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return key
```

### Why PBKDF2?

- **Slow by design**: 100,000 iterations means it takes ~0.1-0.5 seconds to derive a key
- **Prevents brute force**: Attackers can't quickly test millions of passwords
- **Industry standard**: Used by major password managers (1Password, LastPass, etc.)
- **Configurable**: Can increase iterations as computers get faster

---

## How Keys Are Stored

### **Short Answer: Keys Are NEVER Stored**

The encryption key is **never written to disk** or stored anywhere. Here's what actually gets stored:

### What Gets Stored

1. **Salt** (16 bytes)
   - Stored in plaintext at the beginning of the `.pwm` file
   - **Why safe?** Salt doesn't reveal anything about your password
   - Used to derive the key, but useless without the master password

2. **Encrypted Data**
   - All your passwords, usernames, and metadata
   - Encrypted using AES-256 (via Fernet)
   - Looks like random bytes - completely unreadable

### What Does NOT Get Stored

- ❌ Master password (never stored)
- ❌ Encryption key (never stored)
- ❌ Plaintext passwords (never stored)
- ❌ Any decryption information

### Memory Security

- The key exists **only in RAM** while the app is running
- When you close the app, the key is garbage collected
- The master password is only held in memory during key derivation
- No key material persists after app closure

---

## How Keys Are Used

### Encryption Flow (Saving Data)

```
1. User enters master password
   ↓
2. Read salt from file (or generate new)
   ↓
3. Derive encryption key using PBKDF2
   ↓
4. Create Fernet cipher suite with key
   ↓
5. Convert data to JSON string
   ↓
6. Encrypt JSON with Fernet (AES-256)
   ↓
7. Prepend salt to encrypted data
   ↓
8. Write to .pwm file: [16-byte salt][encrypted data]
```

### Decryption Flow (Loading Data)

```
1. User enters master password
   ↓
2. Read .pwm file
   ↓
3. Extract salt (first 16 bytes)
   ↓
4. Extract encrypted payload (rest of file)
   ↓
5. Derive encryption key using PBKDF2 (password + salt)
   ↓
6. Create Fernet cipher suite with key
   ↓
7. Decrypt payload with Fernet
   ↓
8. Parse JSON to get passwords
   ↓
9. Display in UI
```

### Code Reference

```python
# Encryption
def encrypt_data(data: dict, master_password: str, salt: bytes = None):
    cipher_suite, salt = create_cipher_suite(master_password, salt)
    data_json = json.dumps(data)
    encrypted_payload = cipher_suite.encrypt(data_json.encode())
    encrypted_data = salt + encrypted_payload  # Salt prepended
    return encrypted_data

# Decryption
def decrypt_data(encrypted_data: bytes, master_password: str):
    salt = encrypted_data[:16]  # First 16 bytes
    encrypted_payload = encrypted_data[16:]  # Rest is encrypted
    cipher_suite, _ = create_cipher_suite(master_password, salt)
    decrypted_data = cipher_suite.decrypt(encrypted_payload)
    data = json.loads(decrypted_data.decode())
    return data
```

---

## Complete Security Architecture

### Encryption Stack

```
┌─────────────────────────────────────────┐
│         User Data (Plaintext)            │
│  {username, passwords: [...]}            │
└─────────────────┬───────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│         JSON Serialization              │
│  Convert dict → JSON string             │
└─────────────────┬───────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│         Fernet Encryption                │
│  - AES-128 in CBC mode                  │
│  - HMAC-SHA256 for authentication       │
│  - Includes timestamp (replay protection)│
└─────────────────┬───────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│         Encrypted Payload                │
│  (Looks like random bytes)               │
└─────────────────┬───────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│         Salt Prepended                   │
│  [16-byte salt][encrypted payload]       │
└─────────────────┬───────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│         .pwm File (Binary)               │
│  Stored on disk                          │
└─────────────────────────────────────────┘
```

### Key Derivation Stack

```
┌─────────────────────────────────────────┐
│         Master Password                  │
│  User input (plaintext)                  │
└─────────────────┬───────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│         Salt (from file or new)          │
│  16 random bytes                         │
└─────────────────┬───────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│         PBKDF2-HMAC-SHA256               │
│  - 100,000 iterations                    │
│  - Output: 32 bytes                      │
└─────────────────┬───────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│         Base64 Encoding                  │
│  URL-safe base64                        │
└─────────────────┬───────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│         Fernet Key (32 bytes)            │
│  Used for encryption/decryption          │
└─────────────────────────────────────────┘
```

### Security Layers

1. **PBKDF2 Key Derivation**
   - Makes brute force attacks slow
   - 100,000 iterations = ~0.1-0.5 seconds per attempt
   - Even with powerful hardware, testing 1 million passwords takes days

2. **Unique Salt Per File**
   - Prevents rainbow table attacks
   - Same password with different salts = different keys
   - Salt stored in plaintext (safe - doesn't reveal password)

3. **AES-256 Encryption (via Fernet)**
   - Industry-standard symmetric encryption
   - 256-bit keys = 2^256 possible keys (practically unbreakable)
   - Authenticated encryption (prevents tampering)

4. **HMAC Authentication**
   - Fernet includes HMAC-SHA256
   - Detects if encrypted data has been modified
   - Prevents tampering attacks

5. **Offline Operation**
   - No network communication
   - No data transmission
   - No cloud storage
   - Complete local control

---

## File Format & Data Structure

### .pwm File Structure

```
┌─────────────────────────────────────────────────┐
│  File: passwords.pwm                              │
├─────────────────────────────────────────────────┤
│  Bytes 0-15:   Salt (16 bytes, plaintext)        │
│  Bytes 16+:    Encrypted JSON data (binary)      │
└─────────────────────────────────────────────────┘
```

### Encrypted Data Structure (Decrypted)

```json
{
  "username": "John Doe",
  "passwords": [
    {
      "service": "Gmail",
      "username": "john.doe@gmail.com",
      "password": "MySecurePassword123!"
    },
    {
      "service": "GitHub",
      "username": "johndoe",
      "password": "GitHubSecure2024!"
    }
  ]
}
```

### File Size

- **Empty file**: ~200-300 bytes (salt + minimal encrypted JSON)
- **With 25 passwords**: ~2-4 KB (depends on password lengths)
- **Salt**: Always exactly 16 bytes
- **Encrypted data**: Variable size (JSON + Fernet overhead)

---

## Common Questions & Answers

### Q1: "Where is my master password stored?"

**A:** Nowhere. The master password is never stored. It only exists:
- In your memory (you type it)
- Temporarily in RAM during key derivation
- Never on disk, never in files, never transmitted

### Q2: "What if I forget my master password?"

**A:** Your data is unrecoverable. This is by design - if we could recover it, attackers could too. The encryption is one-way: without the password, the key cannot be derived, and the data cannot be decrypted.

**Solution**: Use a password manager for your password manager, or write it down in a secure physical location.

### Q3: "Is the salt a security risk if it's stored in plaintext?"

**A:** No. The salt is not secret. Its purpose is:
- To ensure identical passwords produce different keys
- To prevent rainbow table attacks
- It's useless without the master password

Think of salt like a recipe variation - it changes the output, but doesn't reveal the original ingredients.

### Q4: "Why 100,000 iterations? Is that enough?"

**A:** 100,000 is a good balance:
- **Too low** (1,000): Fast brute force attacks
- **100,000**: Takes ~0.1-0.5 seconds per attempt (good for 2024)
- **Too high** (1,000,000): Slow for legitimate users

As computers get faster, this can be increased. Many password managers use 100,000-600,000 iterations.

### Q5: "Can someone decrypt my file if they steal it?"

**A:** Only if they:
1. Have your `.pwm` file (the encrypted data)
2. Have your master password
3. Know the encryption algorithm (which is public anyway)

Without the master password, even with the file, decryption is computationally infeasible.

### Q6: "What encryption algorithm is used?"

**A:** 
- **Key derivation**: PBKDF2-HMAC-SHA256
- **Encryption**: AES-128 in CBC mode (via Fernet)
- **Authentication**: HMAC-SHA256 (via Fernet)
- **Key size**: 256 bits (32 bytes)

Fernet is a high-level library that combines AES encryption with HMAC authentication.

### Q7: "How is this different from cloud password managers?"

**A:** 

| Feature | This App | Cloud Managers (LastPass, 1Password) |
|---------|----------|--------------------------------------|
| **Storage** | Local file | Cloud servers |
| **Network** | None required | Requires internet |
| **Key Derivation** | Same (PBKDF2) | Same (PBKDF2/Argon2) |
| **Encryption** | Same (AES) | Same (AES) |
| **Data Access** | You control | Company controls |
| **Backup** | You manage | Automatic |
| **Sync** | Manual | Automatic |

**Security**: Both are equally secure if implemented correctly. The difference is trust - do you trust yourself or a company?

### Q8: "What happens if the file gets corrupted?"

**A:** 
- **Partial corruption**: HMAC will detect it, decryption will fail
- **Salt corruption**: File becomes unreadable (first 16 bytes)
- **Data corruption**: Decryption will fail with an error

**Solution**: Regular backups of your `.pwm` file.

### Q9: "Can I change my master password?"

**A:** Not directly, but you can:
1. Export all passwords (copy them)
2. Create a new file with new master password
3. Re-import all passwords

The encryption key is tied to the master password + salt, so changing the password requires re-encrypting everything.

### Q10: "Why is the salt stored with the encrypted data?"

**A:** Because you need it to derive the key. The process is:
1. Read salt from file
2. User enters master password
3. Derive key = PBKDF2(master_password + salt)
4. Use key to decrypt

If salt wasn't stored, you couldn't derive the same key twice. The salt is not secret - it's a public parameter.

### Q11: "Is this quantum-computer proof?"

**A:** No. Current encryption (AES-256) is secure against classical computers but vulnerable to quantum computers with sufficient qubits. However:
- Quantum computers that can break AES-256 don't exist yet
- When they do, new algorithms (post-quantum cryptography) will be needed
- This is a problem for ALL current encryption, not just this app

### Q12: "What if someone watches me type my master password?"

**A:** This is a physical security issue, not a software issue. Solutions:
- Use a privacy screen
- Type in private
- Use biometric authentication (not implemented in this app)
- Use a hardware security key (not implemented)

### Q13: "How do I know the code is secure?"

**A:** 
- Uses industry-standard libraries (`cryptography` by pyca)
- Open source - you can audit the code
- No network calls - can't leak data
- Standard algorithms (PBKDF2, AES, HMAC)

However, always review code yourself or have it audited by security experts before trusting it with critical data.

### Q14: "Can I use this for enterprise/business?"

**A:** This is designed for personal use. For enterprise:
- Consider multi-user support
- Consider audit logs
- Consider centralized management
- Consider compliance requirements (GDPR, HIPAA, etc.)

This app is a personal password manager, not an enterprise solution.

### Q15: "What's the difference between this and just using a text file?"

**A:**

| Feature | Text File | This App |
|---------|-----------|----------|
| **Encryption** | None | AES-256 |
| **Security** | Anyone can read | Encrypted |
| **Key Derivation** | None | PBKDF2 |
| **Brute Force Protection** | None | 100,000 iterations |
| **Tamper Detection** | None | HMAC |

A text file with passwords is like writing your passwords on paper - anyone who finds it can read them. This app encrypts them so even if someone steals the file, they can't read it without your master password.

---

## Technical Specifications Summary

- **Key Derivation**: PBKDF2-HMAC-SHA256
- **Iterations**: 100,000
- **Salt Size**: 16 bytes (128 bits)
- **Key Size**: 32 bytes (256 bits)
- **Encryption**: AES-128-CBC (via Fernet)
- **Authentication**: HMAC-SHA256 (via Fernet)
- **File Format**: Binary (salt + encrypted JSON)
- **Storage**: Local file system only
- **Network**: None (100% offline)

---

## Quick Reference for Interviews/Questions

**"How are keys generated?"**
- PBKDF2-HMAC-SHA256 with 100,000 iterations
- Master password + 16-byte salt → 32-byte encryption key
- Takes ~0.1-0.5 seconds to prevent brute force

**"How are keys stored?"**
- Keys are NEVER stored
- Only salt (plaintext) and encrypted data are stored
- Key exists only in RAM during encryption/decryption

**"How does encryption work?"**
- Data → JSON → Fernet encryption (AES-128 + HMAC) → Binary file
- Salt prepended to encrypted payload
- File format: [16-byte salt][encrypted data]

**"What if password is forgotten?"**
- Data is unrecoverable (by design)
- Encryption is one-way without the master password

**"Is it secure?"**
- Yes, uses industry-standard algorithms
- PBKDF2, AES-256, HMAC-SHA256
- 100% offline (no network attacks)
- Same security as major password managers

---

## Additional Resources

- **PBKDF2**: [NIST SP 800-132](https://csrc.nist.gov/publications/detail/sp/800-132/final)
- **AES Encryption**: [NIST FIPS 197](https://csrc.nist.gov/publications/detail/fips/197/final)
- **Fernet Specification**: [Cryptography.io Fernet](https://github.com/fernet/spec)
- **Password Security Best Practices**: [OWASP Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)

---

*Last Updated: 2024*
*Version: 1.0*


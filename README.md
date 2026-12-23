<div align="center">

# 🔐 SecureVault

**Secure file encryption and decryption with AES-256-GCM, in a web dashboard**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web%20App-000000?logo=flask&logoColor=white)
![Encryption](https://img.shields.io/badge/Encryption-AES--256--GCM-2E7D32)
![KDF](https://img.shields.io/badge/KDF-PBKDF2--HMAC--SHA256-1565C0)
![Purpose](https://img.shields.io/badge/Purpose-Educational-F57C00)

</div>

SecureVault is a Python-based file security application that protects confidential files using AES-256-GCM authenticated encryption. From a web dashboard you can encrypt files, decrypt them again, download the results and review your activity history.

> [!WARNING]
> SecureVault is intended for **local development and demonstration**. Do not expose it to the public internet without additional security controls.

---

## 📑 Table of Contents

- [Features](#-features)
- [Tech Stack](#️-tech-stack)
- [How It Works](#-how-it-works)
- [Getting Started](#️-getting-started)
- [Usage](#-usage)
- [Testing](#-testing)
- [Project Structure](#-project-structure)
- [Security Considerations](#️-security-considerations)
- [Troubleshooting](#-troubleshooting)
- [Roadmap](#-roadmap)
- [License](#-license)
- [Author](#-author)

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔒 **AES-256-GCM encryption** | Authenticated symmetric encryption of file contents |
| 🔑 **Password-based keys** | Keys derived with PBKDF2-HMAC-SHA256 |
| 🔓 **Secure decryption** | Restores the original file with the correct password |
| 🧾 **Integrity verification** | Detects modified or corrupted encrypted files |
| 📊 **Password strength indicator** | Live guidance while you type |
| 📤 **File upload** | Supports files up to 50 MB |
| 🕘 **Activity history** | Records encryption and decryption operations |
| 📥 **Downloads** | Download processed files directly |
| 🌙 **Modern dashboard** | Responsive dark-themed interface |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python, Flask |
| **Database** | SQLite with Flask-SQLAlchemy (activity history) |
| **Cryptography** | `cryptography` library: AES-256-GCM, PBKDF2-HMAC-SHA256 |
| **Frontend** | HTML5, CSS3, JavaScript, Bootstrap 5 |

---

## 🔒 How It Works

### Encryption

```mermaid
flowchart LR
    F[File] --> E[AES-256-GCM encrypt]
    P[Password] --> K[PBKDF2-HMAC-SHA256]
    S[Random 16-byte salt] --> K
    K -->|32-byte key| E
    N[Random 12-byte nonce] --> E
    E --> O[.svault file]
```

### Decryption

```mermaid
flowchart LR
    V[.svault file] --> X[Extract salt and nonce]
    P[Password] --> K[Derive key again]
    X --> K
    K --> A{Authentication tag valid?}
    X --> A
    A -->|Yes| R[Original file restored]
    A -->|No| F[Decryption fails]
```

Decryption fails if the password is wrong **or** the encrypted file has been altered.

### Cryptographic Configuration

| Parameter | Value |
|---|---|
| Encryption algorithm | AES-256-GCM |
| Key size | 256 bits |
| Salt size | 16 bytes |
| Nonce size | 12 bytes |
| Key derivation | PBKDF2-HMAC-SHA256 |
| PBKDF2 iterations | 600,000 |
| Authentication | GCM authentication tag |
| Output extension | `.svault` |

---

## ⚙️ Getting Started

### Prerequisites

- Python 3.10 or newer
- Git
- A code editor such as Visual Studio Code (optional)

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd SecureVault
```

### 2. Create and activate a virtual environment

**Windows (PowerShell)**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the tests

```bash
python test_encryption.py
python test_api.py
```

### 5. Start the application

```bash
python -m backend.app
```

Then open:

| Page | URL |
|---|---|
| Dashboard | http://127.0.0.1:5000/ |
| Activity history | http://127.0.0.1:5000/history |

---

## 🚀 Usage

**Encrypt a file**

1. Open the dashboard and select a file (up to 50 MB).
2. Enter a strong password.
3. Encrypt, then download the `.svault` file.

**Decrypt a file**

1. Upload the `.svault` file.
2. Enter the password used to encrypt it.
3. Decrypt, then download the restored file.

> [!IMPORTANT]
> Keep your password safe. The key is derived from it and is not stored in the database, so a forgotten password cannot be recovered from the application.

---

## 🧪 Testing

| Suite | File | Covers |
|---|---|---|
| Encryption engine | `test_encryption.py` | Encryption, decryption, wrong password rejection, tampered file detection |
| Flask API | `test_api.py` | Health check, encrypt, download, decrypt, restored file verification, wrong password rejection, history recording |

---

## 📁 Project Structure

```text
SecureVault/
├── backend/
│   ├── __init__.py
│   ├── app.py
│   ├── encryption.py
│   ├── database.py
│   └── models.py
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   └── history.html
├── static/
│   ├── css/
│   │   ├── style.css
│   │   └── password-strength.css
│   └── js/
│       ├── script.js
│       └── password-strength.js
├── uploads/
├── outputs/
├── instance/
├── test_encryption.py
├── test_api.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🛡️ Security Considerations

- Encryption keys are derived from passwords and are not stored in the database.
- Random salts and nonces are generated for encryption operations.
- AES-GCM authentication detects unauthorized modifications.
- Uploaded files are processed using temporary storage.
- Never share passwords or commit them to a repository.
- The application is meant for local use and demonstration, not unrestricted public deployment.

---

## 🧩 Troubleshooting

| Problem | Fix |
|---|---|
| PowerShell blocks `Activate.ps1` | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`, then activate again |
| `ModuleNotFoundError` | Activate the virtual environment, reinstall dependencies and run commands from the project root |
| Port 5000 already in use | Stop the other program using it (on macOS this is often AirPlay Receiver) |

---

## 🗺️ Roadmap

- [ ] User authentication and authorization
- [ ] Multi-user file management
- [ ] Secure cloud storage integration
- [ ] Improved file lifecycle management
- [ ] Advanced password security checks
- [ ] Production deployment with additional security controls

---

## 📜 License

This project is developed for educational and academic purposes.

---

## 👩‍💻 Author

**Shreya Patil**

If you found this project useful, consider giving it a ⭐
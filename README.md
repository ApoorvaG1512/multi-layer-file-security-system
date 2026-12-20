# Secure File Integrity Verification and Tamper Detection System

Windows desktop app (Python, Tkinter, SQLite) for hashing, integrity monitoring,
tamper detection, HMAC, AES-256-GCM, RSA signatures, version history, a network
transfer simulation, audit logging and PDF reports.

## Run (Windows)
1. Extract the ZIP, open the folder in VS Code.
2. Double-click `run.bat` (or run it in the VS Code terminal).
   First start creates `.venv`, installs `requirements.txt` (internet needed) and
   creates the database automatically.
Requires Python 3.9+ from python.org (with "Add to PATH" and Tcl/Tk).

Manual: `python -m pip install -r requirements.txt` then `python main.py`.

## Quick tour
- **Dashboard**: counts, chart, activity, "Run tamper demo".
- **Tamper demo**: registers a copy of a sample file, modifies it; Scan, Show changes, Restore.
- **Hash / Integrity**: SHA-256, compare with expected, register baselines, verify.
- **HMAC**: tag with the app key or a shared passphrase; verify a file against a `.hmac` tag.
- **AES encryption**: AES-256-GCM, key from password (PBKDF2, 600k iterations). Lost password = lost data.
- **Digital signatures**: RSA-3072 PSS; keys saved in `keys/`. Keep the private key secret.
- **Version history**: snapshots, diff, restore (files up to 50 MB).
- **Network transfer**: local TCP socket, optional AES, HMAC + SHA-256 checks; the
  attacker option flips a byte and the receiver rejects the file.
- **Audit logs**: hash-chained (HMAC) entries, chain verification, CSV export.
- **Reports**: PDF with charts in `reports/`.

## Layout
`main.py` entry, `modules/` logic, `gui/` screens, `database/` schema and init,
`sample_files/`, `keys/` (secret keys: do not share), `reports/`, `temp/`, `tests/`.

## Tests
`python -m unittest discover -s tests`

## Notes
The audit chain and baseline records use keys stored in `keys/`; someone with
access to both the database and `keys/` could forge them. The network transfer is
a simulation on 127.0.0.1 with a per-transfer session key.

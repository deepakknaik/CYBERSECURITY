# CyberGuard – System Security & Hardware Monitoring Tool

A modular Python & Streamlit dashboard for hardware monitoring, OS inspection, disk encryption checks, and safe educational security labs.

## Project Structure
- `app.py` — Streamlit interactive dashboard
- `modules/` — CPU, Memory, Storage, OS, Encryption, Ransomware Lab, Secure Deletion, and Report Generator
- `database/db.py` — SQLite persistence (`cyberguard.db`)
- `sandbox/` — Isolated directory for safe ransomware & secure deletion demos
- `reports/` — Generated system security reports

## Setup & Run
```powershell
cd CyberGuard
pip install -r requirements.txt
streamlit run app.py
```

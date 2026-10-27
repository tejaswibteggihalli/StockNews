# OSINTX GUI
PySide6 desktop starter for passive, public-source OSINT checks.

## Fedora setup
```bash
sudo dnf install -y python3 python3-pip git
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```
Tests: `python -m unittest discover -s tests -v`

The starter includes username URL checks, email syntax/domain DNS, domain DNS/reverse DNS, IP parsing/reverse DNS, SQLite history, and JSON/HTML reports. It does not perform login attempts, private-record lookups, exploitation, or port scanning. Results may be inaccurate; use lawfully and verify findings.

See TEAM_PLAN.md for responsibilities and commits.

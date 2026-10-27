# Four-person split

Use separate feature branches and pull requests. Avoid concurrent edits to the same files.

## Person 1 — GUI
Own `osintx/main_window.py`. Improve layout, result filtering, progress/status, accessibility.
Branch `feature/gui`
Commits: `feat(gui): add dashboard`; `feat(gui): improve result and history views`; `style(gui): refine dark theme`.

## Person 2 — OSINT modules
Own `osintx/modules/`. Add passive modules behind `BaseModule.run(target)`, input validation, timeouts, source references, and caveats. No login attempts, evasion, private-data access, or unauthorized active scans.
Branch `feature/modules`
Commits: `feat(modules): add registry and interface`; `feat(modules): add username and email checks`; `feat(modules): add domain and IP checks`.

## Person 3 — storage/reports
Own `osintx/core/database.py` and `osintx/core/reports.py`. Maintain SQLite and safe JSON/HTML exports; add tests.
Branch `feature/storage-reports`
Commits: `feat(storage): persist investigations`; `feat(reports): export JSON and HTML`; `test(reports): cover escaping`.

## Person 4 — integration/QA
Own `main.py`, `osintx/worker.py`, `tests/`, `README.md`, `requirements.txt`, `.gitignore`. Review PRs, handle errors, run tests, keep setup docs current.
Branch `feature/integration-qa`
Commits: `chore: bootstrap app and dependencies`; `test: add module tests`; `docs: document setup and limitations`.

## Shared contract
Each module returns a dict with `module`, `status`, `summary`, `data`, `timestamp`. GUI calls worker/registry, not individual modules.

## Team lead: initialize GitHub repo
```bash
git init
git add .
git commit -m "chore: bootstrap OSINTX GUI project"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```
Teammates clone, then create their own branch, e.g. `git switch -c feature/gui`. Before each PR run `python -m unittest discover -s tests -v`. Never commit `.venv`, API keys, credentials, or actual investigation data.

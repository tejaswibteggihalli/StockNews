# Four-person work split

Use separate branches and pull requests.

## Person 1 — GUI and chart
Own `stockscope/main_window.py`, `stockscope/chart_widget.py`.
Improve layout, filters, date range, table and chart.
Branch: `feature/gui`
Commits: `feat(gui): improve dashboard`; `feat(gui): add table filters`; `style(gui): refine chart layout`.

## Person 2 — Market data
Own `stockscope/data_provider.py`.
Improve symbol validation, provider error handling, intervals and normalized fields.
Branch: `feature/data-provider`
Commits: `feat(data): add market data provider`; `fix(data): handle empty histories`; `test(data): cover normalization`.

## Person 3 — Watchlist and export
Own `stockscope/storage.py`, `stockscope/exporter.py`.
Improve watchlist management, CSV export and tests.
Branch: `feature/storage-export`
Commits: `feat(storage): persist watchlist`; `feat(export): export price history`; `test(export): cover CSV`.

## Person 4 — Integration, QA and docs
Own `main.py`, `stockscope/worker.py`, `tests/`, README, requirements, `.gitignore`.
Run tests, review PRs, verify Fedora setup.
Branch: `feature/integration-qa`
Commits: `chore: bootstrap StockScope`; `test: add unit tests`; `docs: document setup`.

## Team lead Git setup
```bash
git init
git add .
git commit -m "chore: bootstrap StockScope GUI"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```
Each teammate clones and creates their own branch. Before PR: `python -m unittest discover -s tests -v`. Never commit credentials, cookies, or private brokerage data.

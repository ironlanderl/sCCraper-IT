# sCCraper-IT — Agent Guidance

## Quickstart Commands

| Action | Command |
|--------|---------|
| Install dependencies | `pip install -r requirements.txt` |
| Run the scraper (download all) | `python -m src.main` |
| Run the selective-download TUI | `.venv/bin/python -m src.tui` |
| Debug (VS Code) | Use the `.vscode/launch.json` "Run Main" config (debugpy) |

## Architecture Overview

- **`src/main.py`** — Entry point: creates a `Session`, then calls `fetch_and_save_challenges()` and `scrape_all()`.
- **`src/config.py`** — Loads `.env` variables: `BASE_URL`, `EMAIL`, `PASSWORD`. Uses `python-dotenv` with `override=True`.
- **`src/core/session.py`** — `Session` class: authenticates via POST `/api/login`, stores auth tokens, provides `api_get()` for authenticated GET requests, and `download_file()` for challenge attachments.
- **`src/core/scraper.py`** — Orchestrates fetching and processing: `fetch_and_save_challenges()` saves `challenges.json`; `scrape_all()` iterates events → sections → challenges calling `process_challenge()`.
- **`src/core/utils.py`** — Utilities: `clean_filename()`, `get_data_dir()`, `get_challenge_dir()`, `ensure_dir()`, `save_json()`.

## Selective-download TUI (`src/tui.py`)

Instead of downloading every challenge at once, the TUI lets you pick which ones to download:

- Run: `.venv/bin/python -m src.tui` (needs a populated `.env`).
- Challenges are grouped by event → section, each with a checkbox.
- Challenges already on disk are shown in green with a `✓` prefix and are **skipped** on download (their metadata JSON already exists under `data/challenges/<event>/<section>/<title>/`).
- A search bar filters challenges (fuzzy subsequence match on "event section title"); matching headers are shown/hid automatically. Focus it with `/`.
- Select/deselect all with `a` / `n`, download checked items with `d` or the button, quit with `q`.
- A progress bar shows download progress; new downloads refresh the "already downloaded" indicators when finished.

Depends on `textual` (added to `requirements.txt`).

## Configuration

- Create a `.env` file in the root (based on `.env.example`):
  ```
  BASE_URL=https://ctf.cyberchallenge.it
  # BASE_URL=https://training.olicyber.it
  EMAIL=your@email.com
  PASSWORD=your-password
  ```
- `BASE_URL` switches between CyberChallenge.IT and Olicyber.IT.
- Credentials are required for API authentication.

## Output Structure

After a run, a `data/` folder is generated in the project root:

```
data/
├── challenges.json                # Metadata of all challenges
└── challenges/
    ├── event/
    │   ├── section/
    │   │   ├── challenge/
    │   │   │   ├── {clean_filename(title)}.json   # Challenge description
    │   │   │   └── files/
    │   │   │       ├── file         # Attached file
    │   │   │       └── …
    │   │   └── …
    │   └── …
    └── …
```

## Known TODOs (from README)

- [ ] CLI support (e.g. `--email`, `--save-to`)
- [ ] Caching to avoid re-downloading
- [ ] Logging (instead of `print()`)

## Constraints & Gotchas

- The `.env` file **must** exist and contain valid credentials; the script will fail with a `KeyError` if env vars are missing.
- `requirements.txt` is UTF-16 LE with CRLF — do not modify line endings if editing via Windows editors that convert to native encoding.
- The `data/` folder is gitignored (see `.gitignore` line 179: `data/`).
- `Session._login()` raises on HTTP error (non-2xx) — invalid credentials will crash the script.
- Challenge titles are cleaned via `clean_filename()` (replaces non-alphanumeric chars except `_` and `-` with nothing, spaces → `_`).
- Only `SUPERVISOR` group users receive hints (checked in `process_challenge()` at `src/core/scraper.py:49`).
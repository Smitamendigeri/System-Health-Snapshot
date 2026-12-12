# System Health Snapshot

A Python tool that checks the health of your computer and reports each result as OK, WARN or FAIL. It uses only the standard library, so there is nothing to install.

## Week 1: Health report script

```
python monitor.py
```

Prints disk space, folder size, the 5 largest files and file counts by type, then appends a one-line summary to `health_log.txt`.

## Week 2: Configurable checks

Run all checks:

```
python main.py
```

Show how many times each check has failed in the last 50 runs:

```
python main.py --summary
```

Edit `config.json` to change thresholds. No code changes are needed.

| Setting | Meaning |
|---|---|
| `min_free_percent` / `warn_free_percent` | FAIL / WARN when free disk is below this |
| `max_folder_mb` / `warn_folder_mb` | FAIL / WARN when a folder is bigger than this |
| `max_file_mb` / `warn_file_mb` | FAIL / WARN when the largest file is bigger than this |
| `folders` | List of folders to watch |

Results: **OK** (green), **WARN** (yellow), **FAIL** (red). Each run is saved to `history.json`, keeping the last 50 runs.

## Project structure

| File | Purpose |
|---|---|
| `monitor.py` | Week 1 helper functions and report |
| `checks.py` | `Check` base class and the three check classes |
| `config.py` | Loads `config.json` |
| `config.json` | Thresholds and folders to watch |
| `main.py` | Runs the checks, saves history, prints the summary |

## What I learned

Classes and inheritance, JSON config files, ANSI colours, `argparse`, and file handling.
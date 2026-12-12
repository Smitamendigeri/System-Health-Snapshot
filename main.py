import argparse
import json
import os
from datetime import datetime

from config import load_config
from checks import DiskSpaceCheck, FolderSizeCheck, LargeFileCheck

HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history.json")
MAX_RUNS = 50

os.system("")  # switches on ANSI colours in older Windows terminals

COLOURS = {
    "OK": "\033[32m",    # green
    "WARN": "\033[33m",  # yellow
    "FAIL": "\033[31m",  # red
}
RESET = "\033[0m"


def build_checks(config):
    """Create the list of check objects from the config settings."""
    disk_path = os.path.expanduser(config["disk_path"])
    checks = [
        DiskSpaceCheck(disk_path, config["min_free_percent"], config["warn_free_percent"])
    ]
    for folder in config["folders"]:
        folder = os.path.normpath(os.path.expanduser(folder))
        checks.append(FolderSizeCheck(folder, config["max_folder_mb"], config["warn_folder_mb"]))
        checks.append(LargeFileCheck(folder, config["max_file_mb"], config["warn_file_mb"]))
    return checks


def print_result(result):
    colour = COLOURS.get(result["status"], "")
    print(f"{colour}[{result['status']:<4}]{RESET} {result['name']}: {result['detail']}")


def load_history():
    try:
        with open(HISTORY_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_run(results):
    """Add this run to history.json and keep only the last 50 runs."""
    history = load_history()
    history.append({
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "results": results,
    })
    history = history[-MAX_RUNS:]  # slice: keep only the newest 50
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


def print_summary():
    """Count how many times each check has failed across saved runs."""
    history = load_history()
    if not history:
        print("No history yet. Run 'python main.py' first.")
        return

    fail_counts = {}
    for run in history:
        for result in run["results"]:
            name = result["name"]
            fail_counts.setdefault(name, 0)
            if result["status"] == "FAIL":
                fail_counts[name] += 1

    print(f"FAILURE SUMMARY (last {len(history)} runs)")
    print("-" * 50)
    for name, count in fail_counts.items():
        colour = COLOURS["FAIL"] if count > 0 else COLOURS["OK"]
        print(f"{colour}{count:>3}{RESET} failures  {name}")


def main():
    parser = argparse.ArgumentParser(description="Configurable system health checks")
    parser.add_argument("--summary", action="store_true",
                        help="show how many times each check has failed")
    args = parser.parse_args()

    if args.summary:
        print_summary()
        return

    config = load_config()
    checks = build_checks(config)

    print(f"HEALTH CHECK  -  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 50)

    results = []
    for check in checks:
        try:
            result = check.run()
        except Exception as error:  # one broken check should not stop the rest
            result = {"name": check.name, "status": "FAIL", "detail": f"Check crashed: {error}"}
        results.append(result)
        print_result(result)

    save_run(results)


if __name__ == "__main__":
    main()


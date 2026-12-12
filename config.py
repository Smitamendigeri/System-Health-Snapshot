import json
import os
import sys

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

# Used if config.json is missing or has a key left out
DEFAULTS = {
    "disk_path": ".",
    "min_free_percent": 15,
    "warn_free_percent": 25,
    "folders": ["."],
    "max_folder_mb": 500,
    "warn_folder_mb": 300,
    "max_file_mb": 100,
    "warn_file_mb": 50,
}


def load_config(path=CONFIG_PATH):
    """Load settings from config.json, filling any gaps with defaults."""
    try:
        with open(path, encoding="utf-8") as f:
            user_settings = json.load(f)
    except FileNotFoundError:
        print("config.json not found, using default settings.")
        return dict(DEFAULTS)
    except json.JSONDecodeError as error:
        print(f"config.json is not valid JSON: {error}")
        sys.exit(1)

    return {**DEFAULTS, **user_settings}  # user values win over defaults


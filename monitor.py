import os
import shutil
from datetime import datetime

LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "health_log.txt")


def disk_usage(path):
    """Return total, used and free space in GB."""
    total, used, free = shutil.disk_usage(path)
    gb = 1024 ** 3
    return total / gb, used / gb, free / gb


def folder_size(path):
    """Return the total size of all files in a folder, in bytes."""
    total = 0
    for root, dirs, files in os.walk(path):
        for name in files:
            full_path = os.path.join(root, name)
            try:
                total += os.path.getsize(full_path)
            except OSError:
                pass  # skip files we can't read
    return total


def largest_files(path, n):
    """Return the n biggest files as (size, filepath) tuples, largest first."""
    files_found = []
    for root, dirs, files in os.walk(path):
        for name in files:
            full_path = os.path.join(root, name)
            try:
                files_found.append((os.path.getsize(full_path), full_path))
            except OSError:
                pass
    files_found.sort(reverse=True)
    return files_found[:n]


def count_by_extension(path):
    """Return a dict of {extension: number of files}."""
    counts = {}
    for root, dirs, files in os.walk(path):
        for name in files:
            ext = os.path.splitext(name)[1].lower() or "(no extension)"
            counts[ext] = counts.get(ext, 0) + 1
    return counts


def human_size(num_bytes):
    """Turn a byte count into text like '5.0 MB'."""
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(num_bytes)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.1f} {unit}"
        size /= 1024


def write_log(free_pct, size_bytes):
    """Append a one-line summary to health_log.txt."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"{now} | free disk: {free_pct:.1f}% | folder size: {human_size(size_bytes)}\n"
    with open(LOG_FILE, "a") as f:
        f.write(line)


def print_report(path):
    """Print the health report and log a one-line summary."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total, used, free = disk_usage(path)
    free_pct = free / total * 100
    size = folder_size(path)

    print("=" * 40)
    print(f" SYSTEM HEALTH REPORT  -  {now}")
    print("=" * 40)
    print(f"Scanning: {os.path.abspath(path)}\n")

    print("DISK SPACE")
    print(f"  Total: {total:.1f} GB")
    print(f"  Used:  {used:.1f} GB")
    print(f"  Free:  {free:.1f} GB ({free_pct:.1f}%)")
    if free_pct < 10:
        print("  WARNING: Less than 10% disk space free!")

    print("\nFOLDER SIZE")
    print(f"  {human_size(size)}")

    print("\nTOP 5 LARGEST FILES")
    for fsize, fpath in largest_files(path, 5):
        print(f"  {human_size(fsize):>10}  {fpath}")

    print("\nFILES BY TYPE")
    counts = count_by_extension(path)
    ranked = sorted(counts.items(), key=lambda item: item[1], reverse=True)
    for ext, count in ranked[:10]:
        print(f"  {ext:<16} {count}")
    print(f"  {'TOTAL':<16} {sum(counts.values())}")

    write_log(free_pct, size)


def main():
    answer = input("Folder to scan (press Enter for current folder): ").strip()
    path = os.path.expanduser(answer or ".")

    if not os.path.isdir(path):
        print(f"'{path}' is not a valid folder.")
        return

    print_report(path)


if __name__ == "__main__":
    main()
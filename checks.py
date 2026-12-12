import os

from monitor import disk_usage, folder_size, largest_files, human_size


class Check:
    """Base class. Every check has a name and a run() method."""

    def __init__(self, name):
        self.name = name

    def run(self):
        raise NotImplementedError("Each check must implement run()")

    def result(self, status, detail):
        """Build the one dictionary shape every check returns."""
        return {"name": self.name, "status": status, "detail": detail}


class DiskSpaceCheck(Check):
    def __init__(self, path, min_free_percent, warn_free_percent):
        super().__init__(f"Disk space ({path})")
        self.path = path
        self.min_free_percent = min_free_percent
        self.warn_free_percent = warn_free_percent

    def run(self):
        try:
            total, used, free = disk_usage(self.path)
        except OSError as error:
            return self.result("FAIL", f"Cannot read disk: {error}")

        free_pct = free / total * 100
        detail = f"{free_pct:.1f}% free ({free:.1f} GB of {total:.1f} GB)"

        if free_pct < self.min_free_percent:
            return self.result("FAIL", f"{detail}, below {self.min_free_percent}%")
        if free_pct < self.warn_free_percent:
            return self.result("WARN", f"{detail}, below {self.warn_free_percent}%")
        return self.result("OK", detail)


class FolderSizeCheck(Check):
    def __init__(self, path, max_folder_mb, warn_folder_mb):
        super().__init__(f"Folder size ({path})")
        self.path = path
        self.max_folder_mb = max_folder_mb
        self.warn_folder_mb = warn_folder_mb

    def run(self):
        if not os.path.isdir(self.path):
            return self.result("FAIL", "Folder not found")

        size_bytes = folder_size(self.path)
        size_mb = size_bytes / (1024 ** 2)
        detail = human_size(size_bytes)

        if size_mb > self.max_folder_mb:
            return self.result("FAIL", f"{detail}, over {self.max_folder_mb} MB")
        if size_mb > self.warn_folder_mb:
            return self.result("WARN", f"{detail}, over {self.warn_folder_mb} MB")
        return self.result("OK", detail)


class LargeFileCheck(Check):
    def __init__(self, path, max_file_mb, warn_file_mb):
        super().__init__(f"Largest file ({path})")
        self.path = path
        self.max_file_mb = max_file_mb
        self.warn_file_mb = warn_file_mb

    def run(self):
        if not os.path.isdir(self.path):
            return self.result("FAIL", "Folder not found")

        biggest = largest_files(self.path, 1)
        if not biggest:
            return self.result("OK", "No files found")

        size_bytes, filepath = biggest[0]
        size_mb = size_bytes / (1024 ** 2)
        detail = f"{human_size(size_bytes)} - {os.path.basename(filepath)}"

        if size_mb > self.max_file_mb:
            return self.result("FAIL", f"{detail}, over {self.max_file_mb} MB")
        if size_mb > self.warn_file_mb:
            return self.result("WARN", f"{detail}, over {self.warn_file_mb} MB")
        return self.result("OK", detail)

    
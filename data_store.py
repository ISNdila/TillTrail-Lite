# data_store.py
# ---------------------------------------------------------------------------
# The ONLY module that touches the disk. It loads/saves one JSON file safely
# and can keep a copy of a damaged file. Everything above it (manager, views)
# deals in dicts and objects, never in file paths.
# ---------------------------------------------------------------------------

import json          # read/write the data file
import os            # paths, folder creation, atomic replace
import shutil        # copy the damaged file
import tempfile      # create the temporary file used for safe saving
from datetime import datetime  # timestamp for extra 'bad file' copies


class DataFileError(Exception):
    """The data file exists but cannot be read or has the wrong shape (UC-09)."""


class DataStore:
    """Reads and writes the app's JSON data file."""

    def __init__(self, path: str):
        self.path: str = path   # full path of data.json

    def load(self) -> dict | None:
        """Return the saved data as a dict, or None when there is no file yet (first run)."""
        if not os.path.exists(self.path):          # first launch: nothing saved
            return None
        try:
            with open(self.path, "r", encoding="utf-8") as file:   # open for reading as UTF-8 text
                data = json.load(file)                              # parse JSON
        except (OSError, ValueError) as e:         # unreadable file OR invalid JSON (JSONDecodeError is a ValueError)
            raise DataFileError(str(e)) from e
        if not isinstance(data, dict):             # valid JSON but not an object, e.g. a list
            raise DataFileError("Data file has wrong shape")
        return data

    def save(self, data: dict) -> None:
        """Write atomically: write a temp file, flush it to disk, then swap it in.

        A crash or power cut mid-write can therefore never leave a half-written
        data.json. Raises OSError if the write fails (callers roll back).
        """
        folder = os.path.dirname(self.path) or "."       # folder that holds data.json
        os.makedirs(folder, exist_ok=True)               # create it if missing
        fd, tmp = tempfile.mkstemp(dir=folder, suffix=".tmp")   # temp file in the SAME folder (needed for atomic replace)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as file:  # wrap the raw descriptor as a text file
                json.dump(data, file, indent=2)                 # write readable JSON
                file.flush()                                    # push Python's buffer to the OS
                os.fsync(file.fileno())                         # force the OS to write it to the disk
            os.replace(tmp, self.path)                          # atomic swap: old file is replaced in one step
        except Exception:                                       # any failure (disk full, bad data...): tidy up
            try:
                if os.path.exists(tmp):
                    os.remove(tmp)                              # never leave temp files behind
            except OSError:
                pass                                            # cleanup is best-effort
            raise                                               # still report the original problem

    def preserve_bad_file(self) -> str:
        """Copy the damaged file next to itself; never overwrite an earlier copy. Returns the copy's path."""
        folder = os.path.dirname(self.path) or "."
        target = os.path.join(folder, "data.bad.json")
        if os.path.exists(target):                              # an older bad copy exists: keep it too
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            target = os.path.join(folder, f"data.bad.{stamp}.json")
        shutil.copy2(self.path, target)                         # copy2 also keeps the file timestamps
        return target
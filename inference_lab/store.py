"""Private lab directory, single-writer lock and transactional state journal."""

from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import sqlite3
import stat
import sys

from . import Refused, encode, require

FILE = "work.sqlite3"
APP_ID = 0x444C4142  # DLAB


@contextmanager
def private_lab(directory, *, create=False):
    require(sys.platform == "linux" and os.getuid() != 0 and os.geteuid() == os.getuid(),
            "requires non-root Linux without a uid transition")
    require(sqlite3.sqlite_version_info >= (3, 33, 0), "requires SQLite 3.33+")
    root = Path(directory).absolute()
    require(root.resolve(strict=True) == root, "use a canonical directory without symlinks")
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    old_mask = os.umask(0o077)
    try:
        info = os.fstat(fd)
        require(info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) == 0o700,
                "lab must be owned by this user with mode 0700")
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Refused("lab is busy") from exc
        entries = set(os.listdir(fd))
        if create:
            require(not entries, "init requires a new empty directory")
        else:
            require(FILE in entries and entries <= {FILE, FILE + "-journal"},
                    "expected a dedicated Inference Lab directory")
            for entry in entries:
                item = os.stat(entry, dir_fd=fd, follow_symlinks=False)
                require(stat.S_ISREG(item.st_mode) and item.st_nlink == 1
                        and item.st_uid == os.getuid() and stat.S_IMODE(item.st_mode) == 0o600,
                        "refusing linked, nonprivate or unexpected database file")
        yield root / FILE
    finally:
        os.umask(old_mask)
        os.close(fd)


def reserve(path):
    """Only create a file after the entire import has been validated."""
    fd = os.open(path, os.O_CREAT | os.O_WRONLY | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    os.close(fd)


@contextmanager
def connect(path, *, new=False, reader=False):
    # No shared cache: a reader must never see the writer's uncommitted index.
    mode = "ro" if reader else "rw"
    db = sqlite3.connect(path.as_uri() + f"?mode={mode}&cache=private", uri=True,
                         timeout=0, isolation_level=None, cached_statements=0)
    try:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA temp_store=MEMORY")
        db.execute("PRAGMA cache_size=-65536")
        db.execute("PRAGMA cache_spill=OFF")
        db.execute("PRAGMA synchronous=FULL")
        require(db.execute("PRAGMA journal_mode").fetchone()[0] == "delete",
                "requires rollback-journal mode")
        if not new:
            require(db.execute("PRAGMA application_id").fetchone()[0] == APP_ID
                    and db.execute("PRAGMA user_version").fetchone()[0] == 1,
                    "not a supported Inference Lab database")
        yield db
    finally:
        db.close()  # rolls back any remaining open transaction


def create_tables(db, spec):
    db.execute(f"PRAGMA application_id={APP_ID}")
    db.execute("PRAGMA user_version=1")
    db.execute("CREATE TABLE definition (spec TEXT NOT NULL)")
    db.execute("INSERT INTO definition VALUES (?)", (encode(spec),))
    db.execute("CREATE TABLE journal (seq INTEGER PRIMARY KEY, snapshot TEXT NOT NULL)")


def definition(db):
    return json.loads(db.execute("SELECT spec FROM definition").fetchone()[0])


def latest(db):
    row = db.execute("SELECT snapshot FROM journal ORDER BY seq DESC LIMIT 1").fetchone()
    require(row, "missing journal")
    return json.loads(row[0])


def record(db, state, event):
    state["event"] = event
    db.execute("INSERT INTO journal (snapshot) VALUES (?)", (encode(state),))
    return state


def history(db):
    return [{"seq": n, "state": json.loads(text)} for n, text in
            db.execute("SELECT seq, snapshot FROM journal ORDER BY seq")]

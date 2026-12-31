"""Constrain input to regular files. Errors shown by the CLI are deliberately generic."""
import os
import stat
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def regular(path):
    p = Path(path)
    info = p.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("regular file required")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(p, flags), "rb") as stream:
        opened = os.fstat(stream.fileno())
        if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(info, opened):
            raise ValueError("file changed")
        yield stream, opened
        after = os.fstat(stream.fileno())
        if (after.st_size, after.st_mtime_ns) != (opened.st_size, opened.st_mtime_ns):
            raise ValueError("file modified during read")


def read(path, limit=16 * 1024 * 1024):
    with regular(path) as (stream, info):
        if not 0 < info.st_size <= limit:
            raise ValueError("input size outside limit")
        data = stream.read(limit + 1)
        if len(data) != info.st_size:
            raise ValueError("inconsistent size")
        return data

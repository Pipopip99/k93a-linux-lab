"""Independent file-format checks for a stopped K93ACOW1 overlay.

See NOTICE.md for the external format reference. No server or launcher is used.
"""
import hashlib
import os
import re
import struct

from .local import regular

BLOCK = 4096
MAX_BLOCKS = 1 << 28
HEADER = struct.Struct(">8sIIQQQQQ")


def check_overlay(stream, length, size):
    header = stream.read(BLOCK)
    count = (size + BLOCK - 1) // BLOCK
    start = ((BLOCK + count * 4 + BLOCK - 1) // BLOCK) * BLOCK
    expected = (b"K93ACOW1", 1, BLOCK, size, count, BLOCK, start, 0)
    if len(header) != BLOCK or HEADER.unpack_from(header) != expected or any(header[HEADER.size:]):
        raise ValueError("unexpected COW header")
    slots, remainder = divmod(length - start, BLOCK)
    if remainder or not 0 <= slots <= count:
        raise ValueError("invalid payload length")
    # Local validation policy rejects aliases and orphaned slots.
    seen = bytearray((slots + 7) // 8)
    used = 0
    remaining = count * 4
    while remaining:
        n = min(remaining, 256 * 1024)
        data = stream.read(n)
        if len(data) != n:
            raise ValueError("truncated index")
        for (slot,) in struct.iter_unpack(">I", data):
            if not slot:
                continue
            if slot > slots:
                raise ValueError("slot past EOF")
            byte, bit = divmod(slot - 1, 8)
            if seen[byte] & (1 << bit):
                raise ValueError("aliased slot")
            seen[byte] |= 1 << bit
            used += 1
        remaining -= n
    if used != slots:
        raise ValueError("unreferenced data")
    return {"format": "K93ACOW1", "blocks": count, "modified": used,
            "payload_bytes": slots * BLOCK, "base_bytes": size}


def inspect(base, overlay, expected):
    if not re.fullmatch("[0-9a-fA-F]{64}", expected):
        raise ValueError("expected SHA-256 required")
    with regular(base) as (image, a), regular(overlay) as (cow, b):
        if os.path.samestat(a, b) or not 0 < a.st_size <= MAX_BLOCKS * BLOCK:
            raise ValueError("invalid base")
        result = check_overlay(cow, b.st_size, a.st_size)
        digest = hashlib.sha256()
        for chunk in iter(lambda: image.read(1024 * 1024), b""):
            digest.update(chunk)
        if digest.hexdigest() != expected.lower():
            raise ValueError("base digest mismatch")
        result.update(base_digest_matches=True, overlay_origin="unverified",
                      payload_integrity="not_checked", install="blocked")
        return result

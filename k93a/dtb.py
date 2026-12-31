"""Inspect one Linux DTB v17. A structural screen, never approval to boot."""
import re
import struct

ROOT = b"apple,k93aap\0apple,s5l8942x\0apple,s5l8940x\0apple,arm\0"
FLASH = re.compile(rb"flash-controller|nand|h2fmi|[-,]fmi|ppn|sftl|yaftl|vsvfl", re.I)


def screen(data):
    if not 56 <= len(data) <= 16 * 1024 * 1024:
        raise ValueError("invalid FDT size")
    data = bytes(data)
    magic, total, start, strings, rsv, ver, compat, _, ns, size = struct.unpack_from(">10I", data)
    if (magic, total, ver, compat) != (0xd00dfeed, len(data), 17, 16):
        raise ValueError("expected v17 Linux FDT")
    if not (40 <= rsv < start < start + size <= strings < strings + ns <= total):
        raise ValueError("FDT bounds")
    if rsv % 8 or start % 4 or size % 4:
        raise ValueError("misaligned FDT")
    if not any(data[i:i+16] == bytes(16) for i in range(rsv, start - 15, 16)):
        raise ValueError("missing reservation terminator")
    names = data[strings:strings + ns]
    pos, end = start, start + size
    stack, hits = [], 0
    nodes = 0
    root_id = None

    def take(n):
        nonlocal pos
        if pos + n > end:
            raise ValueError("truncated structure")
        pos += n
        return data[pos-n:pos]

    def word():
        return struct.unpack(">I", take(4))[0]

    for _ in range(100000):
        token = word()
        if token == 1:  # FDT_BEGIN_NODE
            stop = data.index(b"\0", pos, min(pos + 1024, end))
            name = take(stop - pos)
            take(1)
            take(-pos % 4)
            if (not stack and (nodes or name)) or (stack and not name) or len(stack) >= 64:
                raise ValueError("unexpected tree shape")
            if name.startswith((b"fragment@", b"__overlay__", b"__fixups__")):
                raise ValueError("overlay unsupported")
            if stack:
                stack[-1]["children"] = True
            stack.append({"props": set(), "children": False})
            nodes += 1
            hits += bool(FLASH.search(name))
        elif token == 2 and stack:  # FDT_END_NODE
            stack.pop()
        elif token == 3 and stack:  # FDT_PROP
            length, offset = word(), word()
            last = names.index(b"\0", offset, offset + 1024)
            key = names[offset:last]
            if not key or key in stack[-1]["props"] or stack[-1]["children"]:
                raise ValueError("invalid property")
            stack[-1]["props"].add(key)
            value = take(length)
            take(-pos % 4)
            if key == b"compatible":
                if len(stack) == 1:
                    root_id = value
                hits += bool(FLASH.search(value))
        elif token == 4:  # FDT_NOP
            continue
        elif token == 9 and not stack and pos == end:  # FDT_END
            if root_id != ROOT or nodes < 2:
                raise ValueError("unexpected root compatible or empty tree")
            return {"input": "linux_dtb_v17", "target": "iPad2,4",
                    "nodes": nodes, "storage_markers": hits,
                    "screen": "review_required" if hits else "no_known_markers",
                    "unit_nand": "unverified", "install": "blocked"}
        else:
            raise ValueError("invalid token")
    raise ValueError("token limit")

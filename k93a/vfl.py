"""Compare two VFL pointer interpretations using invented metadata, never page data.

Scoped to the four-table, 64-SLC-page hypothesis in Cascadia #138.
No controller commands, mounting, bank recovery or sequence wrap handling.
"""
import json
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Row:
    block: str
    page: int
    seq: int
    section: int
    pointers: tuple = ()


def compare(rows):
    physical = {(row.block, row.page): row for row in rows}
    chronological = {row.seq: row for row in rows}
    if len(physical) != len(rows) or len(chronological) != len(rows):
        raise ValueError("ambiguous trace")
    if any(r.block not in ("A", "B") or not 0 <= r.page < 64 or
           not 0 <= r.seq <= 0xffffffff for r in rows):
        raise ValueError("out of profile")
    header = max((r for r in rows if r.section == 0xffff), key=lambda r: r.seq)
    if len(header.pointers) != 4:
        raise ValueError("expected four tables")
    # Comparison of pointer lookup only. Assume all pages up to the last
    # observed page were readable and the duplicated block counts agreed.
    old = max(chronological) < 256
    encoded = True
    for section, pointer in enumerate(header.pointers):
        by_seq = chronological.get(pointer)
        if by_seq is None or by_seq.section != section:
            old = False
        block = "A" if pointer & 0x8000 else "B"
        row = physical.get((block, pointer & 0x7fff))
        if not (0 <= pointer <= 0xffff and row and row.section == section and row.seq < header.seq):
            encoded = False
    return {"sequence_index": old, "encoded_address": encoded}


def experiment():
    # A sparse synthetic trace. Page and sequence coincide only before rollover.
    first_pages = (2, 15, 22, 50)
    next_pages = (2, 6, 9, 15)
    ordinary = [Row("B", page, page, i) for i, page in enumerate(first_pages)]
    ordinary.append(Row("B", 60, 60, 0xffff, first_pages))
    new = [Row("A", page, 64 + page, i) for i, page in enumerate(next_pages)]
    pointers = tuple(0x8000 | page for page in next_pages)
    header = Row("A", 19, 83, 0xffff, pointers)
    both = ordinary + new
    scenarios = {
        "ordinary_B": ordinary,
        "rollover_to_A": both + [header],
        "wrong_section": ordinary + new[:3] + [replace(new[3], section=9), header],
        "missing_target": both[:-1] + [header],
        "table_newer_than_header": both + [replace(header, seq=77)],
        "invalid_high_bit": both + [replace(header, pointers=(0x18002,) + header.pointers[1:])],
        "page_out_of_bounds": both + [replace(header, pointers=(0x8040,) + header.pointers[1:])],
    }
    return {"source": "synthetic", "scope": "pointer lookup only", "hardware_test": False,
            "unit_nand": "unverified", "install": "blocked",
            "cases": {name: compare(rows) for name, rows in scenarios.items()}}


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2, sort_keys=True))

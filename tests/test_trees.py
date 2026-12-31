import io
import json
import plistlib
import random
import struct
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

from k93a import dtb, indicators
from k93a.__main__ import main
from k93a.local import read


def aligned(data):
    return data + b"\0" * (-len(data) % 4)


def apple_node(properties, children=()):
    header = struct.pack("<II", len(properties), len(children))
    pieces = [struct.pack("<32sI", k, len(v)) + aligned(v) for k, v in properties]
    return header + b"".join(pieces) + b"".join(children)


def apple(ppn=b"\0"*4, identity=b"K93aAP\0iPad2,4\0AppleARM\0", duplicate=False):
    props = [(b"name", b"disk"), (b"ppn-device", ppn), (b"bfn-max-major-version", bytes(4))]
    if duplicate:
        props.append(props[1])
    disk = apple_node(props)
    controller = apple_node([(b"name", b"flash-controller0")], [disk])
    bus = apple_node([(b"name", b"arm-io")], [controller])
    return apple_node([(b"compatible", identity), (b"serial-number", b"PRIVATE-123")], [bus])


def linux(name=b"panel@12", driver=b"test,screen", root=dtb.ROOT):
    def begin(value):
        return struct.pack(">I", 1) + aligned(value + b"\0")

    def prop(value):
        return struct.pack(">III", 3, len(value), 0) + aligned(value)

    body = begin(b"") + prop(root) + begin(name) + prop(driver + b"\0") + struct.pack(">III", 2, 2, 9)
    names = b"compatible\0"
    total = 56 + len(body) + len(names)
    head = struct.pack(">10I", 0xd00dfeed, total, 56, 56 + len(body), 40, 17,
                       16, 0, len(names), len(body))
    return head + bytes(16) + body + names


class AppleTreeTests(unittest.TestCase):
    def test_zero_is_not_proof(self):
        for origin in ["static", "runtime", "synthetic"]:
            report = indicators.adt(apple(), origin)
            self.assertEqual(report["signal"], "inconclusive")
            self.assertEqual(report["disk"]["bfn-enable-pool-format"], "absent")
            self.assertNotIn("PRIVATE", json.dumps(report))

    def test_hint_only_for_declared_runtime(self):
        data = apple(struct.pack("<I", 1))
        self.assertEqual(indicators.adt(data, "static")["signal"], "inconclusive")
        result = indicators.adt(data, "runtime")
        self.assertTrue(result["signal"].startswith("possible_ppn"))
        self.assertEqual(result["unit_nand"], "unverified")
        self.assertEqual(result["install"], "blocked")

    def test_wrong_size(self):
        self.assertEqual(indicators.adt(apple(b"\1"), "runtime")["signal"], "inconclusive")

    def test_another_board(self):
        for identity in (b"K93AP\0iPad2,1\0AppleARM\0", b"p105ap\0iPad2,5\0AppleARM\0",
                         b"K93aAP\0iPad2,1\0AppleARM\0"):
            with self.assertRaises(ValueError):
                indicators.adt(apple(identity=identity), "static")

    def test_truncated_duplicate_and_trailing(self):
        data = apple()
        for blob in (data[:-1], data+b"x", bytes([255])*100, apple(duplicate=True)):
            with self.assertRaises(ValueError):
                indicators.adt(blob, "runtime")

    def test_ioreg_filtered(self):
        obj = {"IORegistry": [{"IOObjectClass": "AppleSwissPPNFTL",
                               "private": "ApplePPNFTL", "serial": "PRIVATE-321"}]}
        for fmt in [plistlib.FMT_BINARY, plistlib.FMT_XML]:
            result = indicators.ioreg(plistlib.dumps(obj, fmt=fmt))
            self.assertEqual(result["matched_labels"], ["AppleSwissPPNFTL"])
            self.assertEqual(result["board"], "not_bound_to_plist")
            self.assertNotIn("PRIVATE", json.dumps(result))

    def test_ioreg_ambiguity(self):
        obj = [{"IOClass": label} for label in ("AppleSwissPPNFTL", "ApplePPNFTL")]
        result = indicators.ioreg(plistlib.dumps(obj))
        self.assertEqual(result["signal"], "ambiguous")

    def test_ioreg_empty(self):
        self.assertEqual(indicators.ioreg(plistlib.dumps({}))["signal"], "inconclusive")
        with self.assertRaises(ValueError):
            indicators.ioreg(b"PRIVATE invalid")


class LinuxTreeTests(unittest.TestCase):
    def test_ordinary(self):
        self.assertEqual(dtb.screen(linux())["screen"], "no_known_markers")

    def test_flash(self):
        self.assertGreater(dtb.screen(linux(name=b"flash-controller@0"))["storage_markers"], 0)
        self.assertGreater(dtb.screen(linux(driver=b"apple,s5l8940x-fmi"))["storage_markers"], 0)

    def test_mismatch(self):
        for blob in [linux(root=b"apple,k93ap\0"), linux(root=b"apple,p105ap\0"),
                     linux(name=b"fragment@0"), linux()[:-4], apple()]:
            with self.assertRaises(ValueError):
                dtb.screen(blob)

    def test_bad_token_and_offsets(self):
        for i in (8, 12, 16, 56, 68):
            data = bytearray(linux())
            data[i:i+4] = bytes([255])*4
            with self.assertRaises(ValueError):
                dtb.screen(data)

    def test_cli_codes_and_privacy(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "PRIVATE-123"
            for blob, code in [(linux(), 0), (linux(name=b"nand"), 3), (b"PRIVATE-345", 2)]:
                path.write_bytes(blob)
                out = io.StringIO()
                with redirect_stdout(out), redirect_stderr(out):
                    self.assertEqual(main(["dtb", str(path)]), code)
                self.assertNotIn("PRIVATE", out.getvalue())
                self.assertEqual(json.loads(out.getvalue())["install"], "blocked")

    def test_reject_symlink_directory_and_oversized(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "data"
            source.write_bytes(b"abc")
            link = source.with_name("link")
            link.symlink_to(source)
            for path in (directory, link):
                with self.assertRaises(ValueError):
                    read(path)
            with self.assertRaises(ValueError):
                read(source, 2)

class DamagedTreeTests(unittest.TestCase):
    def test_truncated_prefixes(self):
        for data, parse in [(linux(), dtb.screen), (apple(), lambda b: indicators.adt(b, "synthetic"))]:
            for n in range(len(data)):
                with self.assertRaises(ValueError):
                    parse(data[:n])

    def test_seeded_mutations(self):
        rng = random.Random(24506)
        for data, parse in [(linux(), dtb.screen), (apple(), lambda b: indicators.adt(b, "synthetic"))]:
            for _ in range(2500):
                buf = bytearray(data)
                for _ in range(rng.randint(1, 4)):
                    buf[rng.randrange(len(data))] ^= rng.randint(1, 255)
                try:
                    result = parse(bytes(buf))
                except ValueError:
                    continue
                self.assertEqual(result["install"], "blocked")
                self.assertEqual(result["unit_nand"], "unverified")
                self.assertNotIn("PRIVATE", json.dumps(result))

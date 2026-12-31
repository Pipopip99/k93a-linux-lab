import hashlib
import json
import struct
import tempfile
import unittest
from pathlib import Path

from k93a import cow, vfl


class OverlayTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name) / "base"
        self.layer = Path(directory.name) / "layer"
        self.data = b"*" * 10000
        self.base.write_bytes(self.data)
        self.digest = hashlib.sha256(self.data).hexdigest()

    def configure(self, index=(0, 2, 1), payload=2):
        header = struct.pack(">8sII5Q", b"K93ACOW1", 1, 4096, 10000, 3, 4096, 8192, 0)
        table = struct.pack(">3I", *index)
        content = header.ljust(4096, b"\0") + table.ljust(4096, b"\0") + b"a" * (4096 * payload)
        self.layer.write_bytes(content)
        return content

    def test_sparse_read_only(self):
        before = self.configure()
        result = cow.inspect(self.base, self.layer, self.digest)
        self.assertEqual(result["modified"], 2)
        self.assertEqual(result["payload_bytes"], 8192)
        self.assertEqual(self.layer.read_bytes(), before)
        self.assertEqual(self.base.read_bytes(), self.data)

    def test_empty_overlay(self):
        self.configure((0, 0, 0), 0)
        self.assertEqual(cow.inspect(self.base, self.layer, self.digest)["modified"], 0)

    def test_aliased_missing_or_unreachable(self):
        for index in [(1, 1, 0), (0, 1, 3), (0, 2, 0)]:
            self.configure(index)
            with self.assertRaises(ValueError):
                cow.inspect(self.base, self.layer, self.digest)

    def test_header_bounds_and_truncation(self):
        data = self.configure()
        for index in (0, 8, 12, 16, 24, 32, 40, 48, 256):
            buf = bytearray(data)
            buf[index] ^= 1
            self.layer.write_bytes(buf)
            with self.assertRaises(ValueError):
                cow.inspect(self.base, self.layer, self.digest)
        self.layer.write_bytes(data[:-1])
        with self.assertRaises(ValueError):
            cow.inspect(self.base, self.layer, self.digest)

    def test_different_image_same_length(self):
        self.configure()
        self.base.write_bytes(b"?" * len(self.data))
        with self.assertRaises(ValueError):
            cow.inspect(self.base, self.layer, self.digest)

    def test_same_file(self):
        self.configure()
        with self.assertRaises(ValueError):
            cow.inspect(self.base, self.base, self.digest)


class VflTests(unittest.TestCase):
    def test_trace_results(self):
        cases = vfl.experiment()["cases"]
        self.assertEqual([k for k, v in cases.items() if v["sequence_index"]], ["ordinary_B"])
        self.assertEqual([k for k, v in cases.items() if v["encoded_address"]],
                         ["ordinary_B", "rollover_to_A"])

    def test_ambiguous_and_invalid(self):
        row = vfl.Row("A", 1, 2, 0)
        for rows in ([row, row], [vfl.Row("B", 64, 2, 0)], [row], []):
            with self.assertRaises(ValueError):
                vfl.compare(rows)

    def test_recorded_experiment(self):
        path = Path(__file__).resolve().parents[1] / "evidence/vfl-synthetic.json"
        self.assertEqual(json.loads(path.read_text()), vfl.experiment())

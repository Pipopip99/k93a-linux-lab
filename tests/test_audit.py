import json
import tempfile
import unittest
from pathlib import Path

from k93a import audit


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.tree = {
            audit.DTS: '#include "s5l8942x.dtsi"\n/* nand */\n'
                       'compatible = "apple,k93aap", "apple,s5l8942x";',
            audit.SOC: '#include "apple-d1946-rtc.dtsi"',
            audit.RTC: "// nand: flash-controller@0",
            audit.MINI: '#include "s5l8942x.dtsi"\n nand: flash-controller@0 {};',
            "Makefile": "s5l8942x-k93a.dtb"
        }

    def test_ignore_comments(self):
        audit.tree_check(self.tree)

    def test_flash_in_any_include(self):
        for file in (audit.DTS, audit.SOC, audit.RTC):
            changed = dict(self.tree)
            changed[file] += '\ncompatible = "apple,s5l8940x-fmi";'
            with self.assertRaises(ValueError):
                audit.tree_check(changed)

    def test_extra_dependency(self):
        self.tree[audit.SOC] += '\n#include "other.dtsi"'
        with self.assertRaises(ValueError):
            audit.tree_check(self.tree)

    def test_mini_control_required(self):
        self.tree[audit.MINI] = '#include "s5l8942x.dtsi"'
        with self.assertRaises(ValueError):
            audit.tree_check(self.tree)

    def test_unreviewed_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "orchard/devices/k93a/device.toml"
            p.parent.mkdir(parents=True)
            p.write_bytes(b"[features]\nstorage_write = 'working'\n")
            with self.assertRaises(ValueError):
                audit.audit(directory)

    def test_evidence_matches_pins(self):
        lock = json.loads(audit.LOCK.read_text())
        for selection in ("release", "main", "pin"):
            record = json.loads((audit.LOCK.parent / (selection + ".json")).read_text())
            self.assertFalse(record["hardware_test"])
            self.assertEqual(record["install"], "blocked")
            self.assertEqual(record["unit_nand"], "unverified")
            self.assertEqual(record["verified_git_blobs"], sum(len(v["files"]) for v in lock.values()))
            for project, commit in record["commits"].items():
                item = lock[project.split("_")[0]]
                self.assertIn(commit, [item["revision"]] + [s["revision"] for s in item.get("comparisons", [])])

    def test_changed_policy_needs_review(self):
        with self.assertRaises(ValueError):
            audit.reviewed_policy(audit.RULES_REVISION, {"rules.rs": "unreviewed"})

    def test_changed_revision_needs_review(self):
        with self.assertRaises(ValueError):
            audit.reviewed_policy("0" * 40, {"rules.rs": ""})

    def test_policy_evidence_and_notice(self):
        lock = json.loads(audit.LOCK.read_text())["tools"]
        notice = (audit.LOCK.parents[1] / "NOTICE.md").read_text()
        self.assertEqual(lock["revision"], audit.RULES_REVISION)
        for name in ("release", "pin", "main"):
            result = json.loads((audit.LOCK.parent / (name + ".json")).read_text())
            review = result["installer_review"]
            self.assertFalse(result["whole_ipad_arm32"])
            self.assertEqual(review["sha256"], audit.RULES_SHA256)
            self.assertIn(review["source"], lock["files"])
            start, end = review["lines"]
            url = f"https://github.com/{lock['github']}/blob/{lock['revision']}/{review['source']}"
            self.assertIn(f"{url}#L{start}-L{end}", notice)
        self.assertIn("GPL-2.0-or-later", notice)

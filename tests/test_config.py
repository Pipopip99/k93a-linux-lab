import unittest
from pathlib import Path

from k93a import config

FRAGMENT = (Path(__file__).resolve().parents[1] / "configs/k93a-usb-nbd.config").read_bytes()


class ConfigTests(unittest.TestCase):
    def test_fragment_needs_resolved_arch(self):
        result = config.screen(FRAGMENT)
        self.assertEqual(result["screen"], "review_required")
        self.assertEqual(result["early_builtin_missing"], ["ARM"])

    def test_synthetic_resolved(self):
        fake = b"CONFIG_ARM=y\n" + FRAGMENT
        self.assertEqual(config.screen(fake)["screen"], "listed_options_match")
        for option in (b"CONFIG_MTD_APPLE_H2FMI_RAW=m", b"CONFIG_MTD_EXAMPLE=y",
                       b"CONFIG_VENDOR_H2FMI=y"):
            self.assertEqual(config.screen(fake+option)["screen"], "review_required")

    def test_no_nbd_module(self):
        fake = b"CONFIG_ARM=y\n" + FRAGMENT.replace(b"BLK_DEV_NBD=y", b"BLK_DEV_NBD=m")
        self.assertIn("BLK_DEV_NBD", config.screen(fake)["early_builtin_missing"])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            config.screen(FRAGMENT + b"CONFIG_MTD=y\n")

"""Exact-source regression check, intentionally limited to evidence/lock.json."""
import hashlib
import json
import re
from pathlib import Path

from .local import read

LOCK = Path(__file__).resolve().parents[1] / "evidence" / "lock.json"
DTS = "s5l8942x-k93a.dts"
SOC = "s5l8942x.dtsi"
RTC = "apple-d1946-rtc.dtsi"
MINI = "s5l8942x-p105.dts"
CONFIG = "orchard_applearmv7_defconfig"
FLAGS = ("BLK_DEV_INITRD", "BLK_DEV_NBD", "USB_DWC2", "USB_DWC2_PERIPHERAL",
         "USB_CONFIGFS_ACM", "USB_CONFIGFS_NCM", "EXT4_FS", "OVERLAY_FS",
         "MTD_APPLE_H2FMI", "MTD_APPLE_SFTL", "LWVM_PARTITION")


# Manual assessment of the ARM32 whole-disk policy, documented in NOTICE.md.
# Pin the complete upstream file separately from the snapshot inventory.
RULES_REVISION = "483d8562fbc8d4ed88f15bc8f47257e708bd3952"
RULES_SHA256 = "6e9963ad75513816a39b02e1c7df818a68b998741844e1f69f053918442eed9d"


def reviewed_policy(revision, files):
    """Report a reviewed result only for the exact source and revision examined."""
    policy = files.get("rules.rs", "").encode("utf-8")
    if revision != RULES_REVISION or hashlib.sha256(policy).hexdigest() != RULES_SHA256:
        raise ValueError("new installer source needs manual review")
    return {
        "whole_ipad_arm32": False,
        "installer_review": {
            "method": "manual_assessment_bound_to_exact_file",
            "source": "crates/flow/src/rules.rs",
            "lines": [279, 288],
            "sha256": RULES_SHA256,
        },
    }


def git_blob(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def source_set(root, selection, project):
    spec = json.loads(read(LOCK))[project]
    if selection != "main" and not (project == "tools" or
                                    project == "orchard" and selection == "pin"):
        spec = spec["comparisons"][0 if selection == "release" else 1]
    files = {}
    for rel, expected in spec["files"].items():
        data = read(Path(root) / project / rel)
        if git_blob(data) != expected:
            raise ValueError("unreviewed input")
        files[Path(rel).name] = data.decode("utf-8")
    return spec["revision"], files


def strip_comments(text):
    return re.sub(r"/\*.*?\*/|//[^\n]*", " ", text, flags=re.S)


def tree_check(files):
    # Fixed graph, with all inputs hash-checked before this function runs.
    for name, deps in [(DTS, [SOC]), (SOC, [RTC]), (RTC, []), (MINI, [SOC])]:
        code = strip_comments(files[name])
        if re.findall(r'^\s*#include\s+"([^"]+)"', code, re.M) != deps:
            raise ValueError("changed include graph")
    code = strip_comments("\n".join(files[k] for k in (DTS, SOC, RTC)))
    flash = re.compile(r"flash-controller@|\bnand\b|apple,[^\"\s]*(?:fmi|ppn|sftl)", re.I)
    if flash.search(code) or not flash.search(strip_comments(files[MINI])):
        raise ValueError("unexpected flash signature")
    if not re.search(r'compatible\s*=\s*"apple,k93aap",\s*"apple,s5l8942x"', code):
        raise ValueError("wrong board")
    if "s5l8942x-k93a.dtb" not in files["Makefile"]:
        raise ValueError("missing build target")


def catalog_check(files):
    # Check literal fields only in the reviewed descriptor. This is not a TOML parser.
    fields = {}
    section = ""
    for line in files["device.toml"].splitlines():
        text = line.split("#", 1)[0].strip()
        if text.startswith("["):
            section = text.strip("[]")
        elif "=" in text:
            name, value = text.split("=", 1)
            fields[section + "." + name.strip()] = value.strip()
    expected = {
        "device.profile": '"k93a"', "device.apple_products": '["iPad2,4"]',
        "device.dt_compatible": '["apple,k93aap"]', "match.dfu.chip": "0x8942",
        "match.dfu.board": "0x06", "kernel.platform": '"apple-armv7"',
        "kernel.dtb": '"s5l8942x-k93a"', "features.storage_read": '"missing"',
        "features.storage_write": '"missing"', "support.status": '"supported"'
    }
    if any(fields.get(k) != value for k, value in expected.items()):
        raise ValueError("unexpected descriptor")
    if "features.install" in fields or "**Installs:** not yet" not in files["k93a.md"]:
        raise ValueError("catalog verdict changed")


def audit(root, selection="main"):
    if selection not in ("release", "pin", "main"):
        raise ValueError("unsupported source set")
    orchard, meta = source_set(root, selection, "orchard")
    linux, kernel = source_set(root, selection, "linux")
    tools, rules = source_set(root, selection, "tools")
    catalog_check(meta)
    tree_check(kernel)
    config = set(kernel[CONFIG].splitlines())
    if any("CONFIG_" + flag + "=y" not in config for flag in FLAGS):
        raise ValueError("changed defconfig")
    return {
        "check": "matches_reviewed_sources", "selection": selection,
        "commits": {"orchard": orchard, "linux": linux, "tools_main": tools},
        "verified_git_blobs": len(meta) + len(kernel) + len(rules),
        "target": "iPad2,4 / K93aAP / 0x8942 / 0x06",
        "catalog": {"supported": True, "storage_read": "missing", "storage_write": "missing",
                    "installs": "not yet"},
        "linux_dts_flash_signature": {"k93a_with_includes": False, "p105_control": True},
        "defconfig_builtin": list(FLAGS),
        **reviewed_policy(tools, rules),
        "hardware_test": False, "unit_nand": "unverified", "install": "blocked"
    }

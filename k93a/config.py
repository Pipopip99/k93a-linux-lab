"""Check a resolved kernel .config against a narrow RAM / USB-NBD policy."""
import re

EARLY = {
    "ARM", "ARCH_APPLE_S5L", "BLK_DEV_INITRD", "NET", "INET", "BLK_DEV_NBD",
    "USB_GADGET", "USB_DWC2", "USB_DWC2_PERIPHERAL", "USB_CONFIGFS",
    "USB_CONFIGFS_ACM", "USB_CONFIGFS_NCM", "EXT4_FS", "TMPFS", "OVERLAY_FS"
}
FORBID = {"MTD", "APPLE_PPN", "APPLE_SFTL", "APPLE_SFTL_WRITE", "APPLE_H2FMI_RO",
          "LWVM_PARTITION", "MTD_APPLE_H2FMI", "MTD_APPLE_H2FMI_P105_CAPTURE",
          "MTD_APPLE_H2FMI_RAW", "MTD_APPLE_SFTL", "MTD_UBI"}


def screen(blob):
    flags = {}
    for line in blob.decode("utf-8").splitlines():
        line = line.strip()
        on = re.fullmatch(r"CONFIG_([A-Za-z0-9_]+)=(.*)", line)
        off = re.fullmatch(r"# CONFIG_([A-Za-z0-9_]+) is not set", line)
        if not (on or off):
            if line and (not line.startswith("#") or line.startswith("# CONFIG_")):
                raise ValueError("not a .config")
            continue
        name = (on or off)[1]
        if name in flags:
            raise ValueError("redefined option")
        flags[name] = on[2] if on else "n"
    if not flags:
        raise ValueError("empty config")
    missing = sorted(k for k in EARLY if flags.get(k) != "y")
    unexpected = sorted(k for k in FORBID if flags.get(k, "n") != "n")
    other = sum(1 for k, v in flags.items() if k not in FORBID and v != "n" and
                (k.startswith("MTD_") or re.search("H2FMI|APPLE_.*(?:PPN|SFTL|NAND)|LWVM", k)))
    mtd_off = flags.get("MTD") == "n"
    review = missing or unexpected or other or not mtd_off
    return {"input": "kernel_config", "early_builtin_missing": missing,
            "known_storage_enabled": unexpected, "other_storage_flags": other,
            "explicit_mtd_off": mtd_off, "install": "blocked",
            "screen": "review_required" if review else "listed_options_match"}

"""Extract only predefined indicators from offline Apple DeviceTree / IORegistry inputs."""
import plistlib
import struct

LIMIT = 16 * 1024 * 1024
DISK = (b"arm-io", b"flash-controller0", b"disk")
FTL = ("AppleSwissPPNFTL", "ApplePPNFTL", "AppleNANDFTL", "AppleYAFTL",
       "AppleVSVFL", "ApplePPNVFL", "IOFlashTranslationLayer")
CLASS_FIELDS = ("IOClass", "IOObjectClass", "IORegistryEntryName", "IOName", "IOProviderClass")


def _field(data):
    if data is None:
        return "absent"
    if len(data) != 4:
        return "unexpected_size"
    number = int.from_bytes(data, "little")
    return {0: "zero", 1: "one"}.get(number, "other")


def adt(data, origin):
    """Unwrapped ADT only. 'runtime' is a user-supplied label, never attestation."""
    if origin not in ("static", "runtime", "synthetic") or not 0 < len(data) <= LIMIT:
        raise ValueError("unsupported input")
    data = bytes(data)
    pos = 0
    disks = []
    budget = 100000

    def take(n):
        nonlocal pos
        if n > len(data) - pos:
            raise ValueError("truncated ADT")
        pos += n
        return data[pos - n:pos]

    def node(parent, depth):
        nonlocal budget
        nprops, nchildren = struct.unpack("<II", take(8))
        budget -= 1 + nprops
        if depth > 48 or budget < 0 or max(nprops, nchildren) > 4096:
            raise ValueError("ADT bounds")
        props = {}
        for _ in range(nprops):
            key, length = struct.unpack("<32sI", take(36))
            if b"\0" not in key or length & 0x7f000000:
                raise ValueError("bad ADT property")
            key = key.split(b"\0", 1)[0]
            if not key or key in props:
                raise ValueError("duplicate ADT property")
            length &= 0xffffff
            props[key] = take(length)
            take((-length) % 4)
        if depth == 0:
            ids = props.get(b"compatible", b"").rstrip(b"\0").lower().split(b"\0")
            if ids != [b"k93aap", b"ipad2,4", b"applearm"]:
                raise ValueError("not the reviewed K93a ADT identity")
            path = ()
        else:
            name = props.get(b"name", b"").rstrip(b"\0")
            if b"\0" in name or b"/" in name:
                raise ValueError("bad node name")
            path = parent + (name,)
        if path == DISK:
            disks.append({k: _field(props.get(k.encode("ascii"))) for k in
                          ("ppn-device", "bfn-max-major-version", "bfn-enable-pool-format")})
        for _ in range(nchildren):
            node(path, depth + 1)

    node((), 0)
    if pos != len(data) or len(disks) > 1:
        raise ValueError("unexpected ADT layout")
    disk = disks[0] if disks else None
    signal = "inconclusive"
    if origin == "runtime" and disk and disk["ppn-device"] == "one":
        signal = "possible_ppn_requires_independent_evidence"
    return {"input": "apple_adt", "declared_origin": origin, "target": "iPad2,4",
            "disk": disk, "signal": signal, "unit_nand": "unverified", "install": "blocked"}


def ioreg(data):
    """No raw input, free text, paths, serial numbers, or properties in the output."""
    if not 0 < len(data) <= LIMIT:
        raise ValueError("invalid size")
    try:
        root = plistlib.loads(data)
    except Exception:
        raise ValueError("invalid plist") from None
    if not isinstance(root, (dict, list)):
        raise ValueError("expected registry container")
    pending, seen, found = [(root, 0)], set(), set()
    budget = 150000
    while pending:
        item, depth = pending.pop()
        budget -= 1
        if budget < 0 or depth > 64:
            raise ValueError("plist bounds")
        if not isinstance(item, (list, dict)) or id(item) in seen:
            continue
        seen.add(id(item))
        if isinstance(item, dict):
            for key in CLASS_FIELDS:
                if item.get(key) in FTL:
                    found.add(item[key])
            children = item.values()
        else:
            children = item
        if len(children) + len(pending) > budget:
            raise ValueError("plist too large")
        pending.extend((entry, depth + 1) for entry in children)
    swiss, legacy = "AppleSwissPPNFTL" in found, "ApplePPNFTL" in found
    signal = ("ambiguous" if swiss and legacy else
              "swiss_ppn_class_hint" if swiss else "ppn_class_hint" if legacy else "inconclusive")
    return {"input": "ioreg_plist", "matched_labels": sorted(found), "signal": signal,
            "board": "not_bound_to_plist", "unit_nand": "unverified", "install": "blocked"}

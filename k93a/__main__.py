"""Read-only CLI. No input path or raw property is included in the result."""
import argparse
import json
import sys

from . import audit, config, cow, dtb, indicators
from .local import read


def main(argv=None):
    cli = argparse.ArgumentParser(prog="python3 -m k93a", description=__doc__)
    sub = cli.add_subparsers(dest="op", required=True)
    check = sub.add_parser("audit", help="verify a pinned set of three source trees")
    check.add_argument("root", help="parent of orchard/, linux/ and tools/")
    check.add_argument("--selection", choices=("main", "pin", "release"), default="main")
    for name, desc in [("adt", "inspect an unwrapped Apple tree"),
                       ("ioreg", "filter class hints from a saved IORegistry plist"),
                       ("config", "check resolved options for a RAM-only build"),
                       ("dtb", "screen a Linux DTB for known flash markers")]:
        cmd = sub.add_parser(name, help=desc)
        cmd.add_argument("file")
        if name == "adt":
            cmd.add_argument("--origin", required=True, choices=("static", "runtime", "synthetic"))
    overlay = sub.add_parser("cow", help="verify a stopped K93ACOW1 overlay index and base hash")
    overlay.add_argument("image")
    overlay.add_argument("overlay")
    overlay.add_argument("--base-sha256", required=True)
    args = cli.parse_args(argv)
    try:
        if args.op == "audit":
            result = audit.audit(args.root, args.selection)
        elif args.op == "cow":
            result = cow.inspect(args.image, args.overlay, args.base_sha256)
        elif args.op == "config":
            result = config.screen(read(args.file))
        elif args.op == "dtb":
            result = dtb.screen(read(args.file))
        elif args.op == "adt":
            result = indicators.adt(read(args.file), args.origin)
        else:
            result = indicators.ioreg(read(args.file))
    except (OSError, ValueError, OverflowError, RecursionError):
        print(json.dumps({"check": args.op, "error": "unreadable, changed or unsupported input",
                          "install": "blocked"}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 3 if result.get("screen") == "review_required" else 0


if __name__ == "__main__":
    sys.exit(main())

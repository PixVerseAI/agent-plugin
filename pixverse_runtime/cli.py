"""Portable entry point for existing creation receipts and production workflows."""

import sys

from .core import cli as basic
from .studio import cli as production


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args in (["--version"], ["skills"], ["skills", "list"], ["skills", "validate"], ["doctor"]):
        return basic.main(args)
    if args[:1] in (["create"], ["status"], ["recover"], ["download"]):
        return basic.main(args)
    if args[:1] == ["preferences"] and args[1:2] in ([], ["require"], ["skip"], ["show"]):
        return basic.main(args)
    if args == ["setup"] or args == ["setup", "--install"]:
        return basic.main(args)
    return production.main(args)


if __name__ == "__main__":
    raise SystemExit(main())

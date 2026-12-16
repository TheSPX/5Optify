#!/usr/bin/env python3
"""Install the fivem-optimization skill into an agent skills directory."""
import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "fivem-optimization"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dest", required=True, help="skills directory; a '%s' folder is created inside" % NAME)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="overwrite an existing install")
    a = ap.parse_args()

    target = Path(a.dest).expanduser() / NAME
    if target.exists() and not a.force:
        print("exists: %s (use --force to overwrite)" % target)
        return 1
    items = [("SKILL.md", "SKILL.md"), ("references", "references")]
    for src, dst in items:
        print("%s -> %s" % (ROOT / src, target / dst))
    if a.dry_run:
        return 0
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    shutil.copy2(ROOT / "SKILL.md", target / "SKILL.md")
    shutil.copytree(ROOT / "references", target / "references")
    print("installed to", target)
    return 0


if __name__ == "__main__":
    sys.exit(main())

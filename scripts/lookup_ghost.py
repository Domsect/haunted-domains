#!/usr/bin/env python3
"""Print one local ghost record by exact domain name, ignoring case."""

import argparse
import json
import sys
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parents[1] / "data" / "ghosts.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("domain")
    parser.add_argument("dataset", nargs="?", type=Path, default=DEFAULT_PATH)
    args = parser.parse_args()
    domain = args.domain.lower()

    try:
        with args.dataset.open(encoding="utf-8") as source:
            ghosts = json.load(source)["ghosts"]
        if not isinstance(ghosts, list):
            raise ValueError("expected a ghosts array")
        for ghost in ghosts:
            name = ghost["domain"]
            if not isinstance(name, str):
                raise ValueError("expected a domain string")
            if name.lower() == domain:
                print(json.dumps(ghost))
                return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(f"cannot read {args.dataset}: {exc}")

    print(f"No record for {args.domain}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())

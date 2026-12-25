#!/usr/bin/env python3
"""Print TLD frequencies from the local ghost list without network access."""

import json
from collections import Counter
from pathlib import Path


def tld_counts(ghosts):
    counts = Counter(ghost["tld"].lower() for ghost in ghosts)
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "data" / "ghosts.json"
    ghosts = json.loads(path.read_text(encoding="utf-8"))["ghosts"]
    print("tld\tcount")
    for tld, count in tld_counts(ghosts):
        print(f"{tld}\t{count}")

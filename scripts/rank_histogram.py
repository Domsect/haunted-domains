"""Print aggregate last_rank counts from a local ghost dataset."""

import json
import sys
from pathlib import Path


DEFAULT_PATH = Path(__file__).resolve().parents[1] / "data" / "ghosts.json"
BINS = ("1-10", "11-20", "21-30", "31-40", "41-50", "51-60", "61+")


def histogram(ghosts):
    if not isinstance(ghosts, list):
        raise ValueError
    counts = dict.fromkeys(BINS, 0)
    for ghost in ghosts:
        rank = ghost["last_rank"]
        if type(rank) is not int or rank < 1:
            raise ValueError
        index = min((rank - 1) // 10, len(BINS) - 1)
        counts[BINS[index]] += 1
    return counts


def main(args):
    if len(args) > 1:
        sys.exit("usage: python3 scripts/rank_histogram.py [path/to/ghosts.json]")
    path = Path(args[0]) if args else DEFAULT_PATH
    try:
        with path.open(encoding="utf-8") as source:
            counts = histogram(json.load(source)["ghosts"])
    except (OSError, ValueError, KeyError, TypeError):
        sys.exit("Cannot read dataset or invalid last_rank data.")
    print(json.dumps(counts))


if __name__ == "__main__":
    main(sys.argv[1:])

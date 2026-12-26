"""Run python3 scripts/snapshot_counts.py for a fictional offline comparison."""


def snapshot_counts(before, after):
    """Count distinct entries by membership only, not registration status."""
    previous = set(before)
    current = set(after)
    return {
        "added": len(current - previous),
        "retained": len(previous & current),
        "removed": len(previous - current),
    }


if __name__ == "__main__":
    before = {"birch.example", "cedar.example"}
    after = {"cedar.example", "elm.example", "pine.example"}
    for label, count in snapshot_counts(before, after).items():
        print(f"{label}: {count}")

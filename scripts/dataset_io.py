"""Publish a complete dataset without truncating the previous version."""

import json
import shutil
import tempfile
from pathlib import Path


def write_dataset(path, data):
    target = Path(path)
    with tempfile.TemporaryDirectory(dir=target.parent) as directory:
        staged = Path(directory) / target.name
        with staged.open("w", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, ensure_ascii=False)
        if target.exists():
            shutil.copymode(target, staged)
        staged.replace(target)

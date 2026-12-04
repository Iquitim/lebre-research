"""Read a fresh JSONL output or its checked-in deterministic gzip copy."""
import gzip
from pathlib import Path


def linhas(path):
    path = Path(path)
    if path.is_file():
        return path.read_text(encoding="utf-8").splitlines()
    with gzip.open(str(path) + ".gz", "rt", encoding="utf-8") as handle:
        return handle.read().splitlines()

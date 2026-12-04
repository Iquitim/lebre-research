#!/usr/bin/env python3
"""Verify inputs or compare the summary of a historical v0.55 replay; never run the model."""
import argparse
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGE = "experiments/LEBRE-V0.55-FINAL-01"
MANIFESTS = (
    ("data/external_v052/SHA256SUMS.txt", ("data/external_v052/camels_br/", "data/external_v052/bdg2/")),
    ("experiments/LEBRE-V0.53-DATA-01/SNAPSHOT_SHA256SUMS.txt", ("data/external_v053/ons_fator/",)),
    ("experiments/LEBRE-V0.54-DATA-01/SNAPSHOT_SHA256SUMS.txt", ("data/external_v054/ons_fator_2026/",)),
    ("experiments/LEBRE-V0.55-DATA-02/SNAPSHOT_SHA256SUMS.txt",
     ("data/external_v055/ecb/", "data/external_v055/open_meteo/")),
)
# The historical ONS loader consumes every directory entry, not just manifest entries.
STRICT_DIRS = ("data/external_v053/ons_fator/", "data/external_v054/ons_fator_2026/")
RELTOL, ABSTOL = 1e-8, 1e-10


def manifest_entries(root):
    entries = {}
    for manifest, prefixes in MANIFESTS:
        records = {}
        for line in (root / manifest).read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            digest, name = line.split(maxsplit=1)
            name = name.lstrip("*")
            if name.startswith(prefixes):
                if name in records or len(digest) != 64 or not all(ch in "0123456789abcdef" for ch in digest):
                    raise ValueError(f"invalid manifest entry: {manifest}: {name}")
                records[name] = digest
        for prefix in prefixes:
            if not any(name.startswith(prefix) for name in records):
                raise ValueError(f"no manifest entries for {prefix}")
        if set(entries) & set(records):
            raise ValueError(f"duplicate paths in {manifest}")
        entries.update(records)
    return entries


def check_inputs(reference, replay):
    entries = manifest_entries(reference)
    errors = []
    for name, expected in entries.items():
        path = replay / name
        if not path.is_file():
            errors.append(f"MISSING {name}")
        else:
            with path.open("rb") as stream:
                actual = hashlib.file_digest(stream, "sha256").hexdigest()
            if actual != expected:
                errors.append(f"MISMATCH {name}")
    for prefix in STRICT_DIRS:
        directory = replay / prefix
        if directory.is_dir():
            errors.extend(f"UNLISTED {entry.relative_to(replay).as_posix()}" for entry in sorted(directory.iterdir())
                          if entry.relative_to(replay).as_posix() not in entries)
    return len(entries), errors


def strict_json(path):
    def invalid_constant(value):
        raise ValueError(f"nonstandard JSON constant {value} in {path}")

    return json.loads(path.read_text(encoding="utf-8"), parse_constant=invalid_constant)


def differences(expected, actual, path="$"):
    if type(expected) is not type(actual):
        yield f"{path}: expected {type(expected).__name__}, got {type(actual).__name__}"
    elif isinstance(expected, dict):
        for key in sorted(expected.keys() - actual.keys()):
            yield f"{path}.{key}: missing"
        for key in sorted(actual.keys() - expected.keys()):
            yield f"{path}.{key}: unexpected"
        for key in sorted(expected.keys() & actual.keys()):
            yield from differences(expected[key], actual[key], f"{path}.{key}")
    elif isinstance(expected, list):
        if len(expected) != len(actual):
            yield f"{path}: expected {len(expected)} elements, got {len(actual)}"
        for i, (left, right) in enumerate(zip(expected, actual)):
            yield from differences(left, right, f"{path}[{i}]")
    elif isinstance(expected, float):
        if not (math.isfinite(expected) and math.isfinite(actual)
                and math.isclose(expected, actual, rel_tol=RELTOL, abs_tol=ABSTOL)):
            yield f"{path}: expected {expected!r}, got {actual!r}"
    elif expected != actual:
        yield f"{path}: expected {expected!r}, got {actual!r}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("inputs", "summary"))
    parser.add_argument("replay", type=Path, help="path to the separate replay checkout")
    args = parser.parse_args()
    replay = args.replay.resolve()
    if replay == ROOT:
        parser.error("use a separate replay checkout, not the source checkout")
    if args.mode == "inputs":
        count, errors = check_inputs(ROOT, replay)
        label = f"{count} v0.55 snapshot files"
    else:
        path = Path(STAGE) / "FINAL_RESULTADO.json"
        expected = strict_json(ROOT / path)
        actual = strict_json(replay / path)
        if len(expected["series"]) != 84:
            raise ValueError("unexpected number of series in the frozen summary")
        errors = list(differences(expected, actual))
        label = "v0.55 summary (84 series; not raw prediction equivalence)"
    for error in errors:
        print(error)
    print(f"{'FAIL' if errors else 'PASS'}: {label}")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())

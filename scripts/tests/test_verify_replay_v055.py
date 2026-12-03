"""Small no-data checks for the historical replay verifier."""
import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "verify_replay_v055", Path(__file__).resolve().parents[1] / "verify_replay_v055.py"
)
replay = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(replay)


class VerifyReplay(unittest.TestCase):
    def test_missing_wrong_or_unlisted_inputs_fail(self):
        with tempfile.TemporaryDirectory() as work:
            reference, destination = Path(work) / "reference", Path(work) / "replay"
            content = b"snapshot"
            digest = hashlib.sha256(content).hexdigest()
            rel_paths = []
            for manifest, prefixes in replay.MANIFESTS:
                target = reference / manifest
                target.parent.mkdir(parents=True, exist_ok=True)
                paths = [prefix + "example.txt" for prefix in prefixes]
                target.write_text("".join(f"{digest} *{path}\n" for path in paths), encoding="utf-8")
                rel_paths.extend(paths)
            self.assertTrue(all(e.startswith("MISSING ") for e in replay.check_inputs(reference, destination)[1]))
            for rel in rel_paths:
                path = destination / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
            self.assertEqual(replay.check_inputs(reference, destination), (len(rel_paths), []))
            (destination / rel_paths[0]).write_bytes(b"wrong")
            extra = replay.STRICT_DIRS[0] + "extra.txt"
            (destination / extra).touch()
            self.assertEqual(replay.check_inputs(reference, destination)[1],
                             [f"MISMATCH {rel_paths[0]}", f"UNLISTED {extra}"])

    def test_numeric_tolerance_does_not_weaken_discrete_guards(self):
        self.assertFalse(list(replay.differences({"ratio": 1.0}, {"ratio": 1.000000001})))
        self.assertTrue(list(replay.differences({"ratio": 1.0}, {"ratio": 1.001})))
        self.assertTrue(list(replay.differences({"pass": True}, {"pass": 1})))
        self.assertTrue(list(replay.differences({"series": [1, 2]}, {"series": [1]})))

    def test_nonstandard_json_is_rejected(self):
        with tempfile.TemporaryDirectory() as work:
            file = Path(work) / "result.json"
            file.write_text('{"ratio": NaN}', encoding="utf-8")
            with self.assertRaises(ValueError):
                replay.strict_json(file)


if __name__ == "__main__":
    unittest.main()

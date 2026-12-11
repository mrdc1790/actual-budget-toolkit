import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from backup import backup, sha256


class BackupTests(unittest.TestCase):
    def test_round_trip_and_failed_run_preserves_previous_copy(self):
        self.assertTrue(shutil.which("age") and shutil.which("age-keygen"))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            key = root / "key.txt"
            subprocess.run(["age-keygen", "-o", str(key)], check=True, capture_output=True)
            recipient = subprocess.check_output(["age-keygen", "-y", str(key)], text=True).strip()
            source = root / "example.txt"
            source.write_text("fictional budget")
            config = dict(recipient=recipient, destination=tmp, sources={"Example": str(source)}, requireClosed=False)
            archive = backup(config)
            self.assertEqual(sha256(archive), Path(str(archive) + ".sha256").read_text().split()[0])
            decoded = root / "test.tar.gz"
            subprocess.run(["age", "-d", "-i", str(key), "-o", str(decoded), str(archive)], check=True)
            with tarfile.open(decoded) as bundle:
                self.assertEqual(bundle.extractfile("Example").read(), b"fictional budget")
            with self.assertRaises(RuntimeError):
                backup(dict(config, recipient="invalid"))
            self.assertEqual(list(root.glob("*.age")), [archive])
            self.assertFalse(list(root.glob("*.partial")))


if __name__ == "__main__":
    unittest.main()

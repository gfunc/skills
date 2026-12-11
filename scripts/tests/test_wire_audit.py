import sys
sys.dont_write_bytecode = True

import subprocess
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]


class WireAuditTests(unittest.TestCase):
    def test_self_test(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "wire-audit"), "--self-test"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("self-test: OK", result.stdout)


if __name__ == "__main__":
    unittest.main()

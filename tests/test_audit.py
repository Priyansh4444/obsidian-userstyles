"""CI gate for the UI audit: every spec has a recorded, passing result taken at the style's current @version.

The audit itself runs in a real browser (`python3 audit/run.py`); CI cannot log in to Gmail or YouTube, so it
checks the recorded results instead. Bumping a style without re-running its audits fails here.
"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "audit"))
from run import parse_spec  # noqa: E402


def current_version(style: str) -> str:
    text = (ROOT / "styles" / f"{style}-oled.user.css").read_text()
    return re.search(r"@version\s+(\S+)", text).group(1)


class AuditResultsTests(unittest.TestCase):
    def test_every_spec_has_a_current_passing_result(self) -> None:
        specs = sorted((ROOT / "audit" / "specs").glob("*.js"))
        self.assertTrue(specs, "no audit specs found")
        for path in specs:
            spec = parse_spec(path)
            with self.subTest(spec=spec["name"]):
                result_path = ROOT / "audit" / "results" / f"{spec['name']}.json"
                self.assertTrue(result_path.exists(), f"run: python3 audit/run.py {spec['name']}")
                result = json.loads(result_path.read_text())
                self.assertEqual(
                    result["version"], current_version(spec["style"]),
                    f"{spec['style']} changed since this audit; re-run: python3 audit/run.py {spec['name']}",
                )
                self.assertEqual(sorted(result["viewports"]), sorted(spec["viewports"]))
                failed = [f"{vp}: {c['name']}" for vp, cs in result["viewports"].items() for c in cs if not c["pass"]]
                self.assertEqual(failed, [], "failing UI checks")

    def test_results_hold_no_page_text(self) -> None:
        # Results are committed publicly; they must stay numbers-only.
        for path in (ROOT / "audit" / "results").glob("*.json"):
            text = path.read_text()
            with self.subTest(result=path.name):
                self.assertNotRegex(text, r"@[a-z0-9-]+\.[a-z]{2,}")


if __name__ == "__main__":
    unittest.main()

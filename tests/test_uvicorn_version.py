"""Regression test for the uvicorn dependency update.

uvicorn 0.55.0 drops Python 3.10 (minimum is now 3.11).  The repository runs on
Python 3.11, so the direct ``uvicorn[standard]`` requirement only needs to be
pinned to a version that includes the update.  Before the change the
requirement was unpinned, which let an older uvicorn satisfy it.

Only the standard library is used, and the test inspects the project's own
requirement file rather than importing uvicorn (which is not installed in the
test environment).
"""

import re
import unittest
from pathlib import Path

REQUIREMENTS = Path(__file__).resolve().parents[1] / "requirements.txt"

# The version of uvicorn this update targets.
MINIMUM_UVICORN = (0, 55, 0)


def _uvicorn_requirement():
    """Return the active requirements.txt line for uvicorn, if any."""
    for raw_line in REQUIREMENTS.read_text(encoding="utf-8").splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if re.match(r"^uvicorn(\[[^\]]*\])?", line):
            return line
    return None


def _parse_version(text):
    parts = []
    for piece in text.split("."):
        match = re.match(r"^(\d+)", piece)
        if not match:
            break
        parts.append(int(match.group(1)))
    return tuple(parts)


class UvicornVersionTest(unittest.TestCase):
    """The uvicorn requirement must include the 0.55.0 update."""

    def test_uvicorn_requirement_is_pinned_to_at_least_0_55_0(self):
        requirement = _uvicorn_requirement()
        self.assertIsNotNone(
            requirement, "requirements.txt must keep uvicorn as a direct dependency"
        )

        version_match = re.search(
            r"(?:===|==|>=|~=)\s*(\d+(?:\.\d+)*)", requirement
        )
        self.assertIsNotNone(
            version_match,
            f"uvicorn requirement is unpinned and may resolve below 0.55.0: "
            f"{requirement!r}",
        )

        pinned = _parse_version(version_match.group(1))
        self.assertGreaterEqual(
            pinned,
            MINIMUM_UVICORN,
            f"uvicorn must be pinned to >= {'.'.join(map(str, MINIMUM_UVICORN))}, "
            f"found {requirement!r}",
        )


if __name__ == "__main__":
    unittest.main()
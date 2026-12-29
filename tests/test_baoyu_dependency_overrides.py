from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[1] / "presentation-studio" / "engines" / "baoyu"


def yaml_overrides(path: Path) -> dict[str, str]:
    """Read the flat top-level ``overrides:`` mapping of a pnpm YAML file."""

    match = re.search(r"^overrides:\n((?:  \S.*\n)+)", path.read_text(encoding="utf-8"), re.MULTILINE)
    if match is None:
        return {}
    pairs = (line.split(": ", 1) for line in match.group(1).splitlines())
    return {name.strip().strip("'\""): version.strip().strip("'\"") for name, version in pairs}


class BaoyuDependencyOverrideTests(unittest.TestCase):
    """The security overrides must survive every lockfile regeneration.

    pnpm 11+ ignores ``pnpm.overrides`` in package.json, so Dependabot PR #56 dropped the
    image-size override from pnpm-lock.yaml and still passed every check.
    """

    def setUp(self) -> None:
        self.package = json.loads((ENGINE / "package.json").read_text(encoding="utf-8"))
        self.expected = self.package["pnpm"]["overrides"]

    def test_every_pnpm_version_sees_the_same_overrides(self) -> None:
        self.assertTrue(self.expected)
        self.assertEqual(self.expected, yaml_overrides(ENGINE / "pnpm-workspace.yaml"))

    def test_pnpm_lockfile_keeps_the_overrides(self) -> None:
        self.assertEqual(self.expected, yaml_overrides(ENGINE / "pnpm-lock.yaml"))

    def test_npm_has_the_same_overrides(self) -> None:
        for name, version in self.expected.items():
            self.assertEqual(version, self.package["overrides"].get(name), name)


if __name__ == "__main__":
    unittest.main()

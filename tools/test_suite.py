#!/usr/bin/env python3
"""Run tests and report missing private firmware fixtures without hiding skips."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-complete", action="store_true",
                        help="Fail if any tests were skipped because local research inputs are absent")
    args = parser.parse_args(argv)
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), pattern="test_*.py",
                                                 top_level_dir=str(ROOT / "tests"))
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    print(f"TEST SUMMARY: run={result.testsRun} failed={len(result.failures)} "
          f"errors={len(result.errors)} skipped={len(result.skipped)}")
    if not result.wasSuccessful():
        return 1
    if args.require_complete and result.skipped:
        print("INCOMPLETE: local firmware/upstream fixtures are absent; full regression was not run", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

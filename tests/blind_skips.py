"""What the blinded half skipped, checked again where the box can be seen.

``scripts/pytest-without-the-box.sh`` hides the box, so a test that
reads it without ``@pytest.mark.box`` is meant to fail there. One that
*skips* when the box is absent did not fail: the blinded half skipped it
and the ``-m box`` half deselected it, so it ran in neither and could go
red unseen (``SNAG-TEST-023``).

So the script loads this module as a pytest plugin, which writes every
skip and its reason to a ledger, and then runs it as a program outside
the blind. That second run takes only the skipped tests, and each must
skip again for the same reason. One that passes, fails or skips for
another reason out here was skipped because the box was hidden, and
wants the mark.

**The outcome is compared, never the reason's wording.** A skip that has
nothing to do with the box (an empty parameter set, a handoff with no
scheduled section) reads the same on both sides and needs no list here.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

_LEDGER = pytest.StashKey[dict[str, str]]()


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--skip-ledger", help="write every skip and its reason here, as JSON")


def pytest_configure(config: pytest.Config) -> None:
    config.stash[_LEDGER] = {}


def _reason(report: pytest.TestReport | pytest.CollectReport) -> str:
    longrepr = report.longrepr
    return longrepr[2] if isinstance(longrepr, tuple) else str(longrepr)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item: pytest.Item):
    report = yield
    # An expected failure is reported as skipped too, but its test ran.
    if report.skipped and not hasattr(report, "wasxfail"):
        # The path in full: a node id is relative to a root directory that
        # pytest chooses from its arguments, and the two runs' differ.
        inner = item.nodeid.partition("::")[2]
        item.config.stash[_LEDGER][f"{item.path}::{inner}"] = _reason(report)
    return report


@pytest.hookimpl(wrapper=True)
def pytest_make_collect_report(collector: pytest.Collector):
    report = yield
    # A module that skips itself whole never yields an item to report.
    if report.skipped:
        collector.config.stash[_LEDGER][str(collector.path)] = _reason(report)
    return report


def pytest_sessionfinish(session: pytest.Session) -> None:
    target = session.config.getoption("--skip-ledger")
    if target:
        Path(target).write_text(json.dumps(session.config.stash[_LEDGER]))


def unmarked(blind: dict[str, str], seen: dict[str, str]) -> list[str]:
    """The tests skipped in the blind that do not skip alike outside it."""
    return sorted(test for test, reason in blind.items() if seen.get(test) != reason)


def main(argv: list[str]) -> int:
    try:
        blind = json.loads(Path(argv[0]).read_text())
    except (OSError, ValueError) as exc:
        # No ledger is not an empty one: nobody recorded what was skipped.
        print(f"the blinded half left no readable skip ledger: {exc}")
        return 1
    if not blind:
        return 0

    with tempfile.TemporaryDirectory() as folder:
        ledger = Path(folder) / "seen.json"
        run = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
             "-p", "tests.blind_skips", f"--skip-ledger={ledger}", *blind],
            capture_output=True,
            text=True,
        )
        seen = json.loads(ledger.read_text()) if ledger.exists() else {}

    found = unmarked(blind, seen)
    if not found:
        return 0
    print(run.stdout + run.stderr)
    print(
        f"{len(found)} test(s) skipped only because the box was hidden, so neither "
        "push half runs them. Mark each @pytest.mark.box (SNAG-TEST-023):"
    )
    for test in found:
        print(f"  {test}\n    skipped in the blind: {blind[test]}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

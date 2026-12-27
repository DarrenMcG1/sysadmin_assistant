"""The blinded half, run by several pytest processes at once.

``scripts/pytest-without-the-box.sh`` ran it in one piece, 7 min 30 s on
2026-12-27, and every push waited for it. This module is both ends of
the split: run as a program it starts the parts and joins what they
report, and loaded into each part as a plugin it decides what runs there.

**The parts share a queue, not a plan.** Each collects the whole half
and takes the next unclaimed unit until none is left, a claim being a
file only one process can create. So no list of durations is kept here
to go stale. A unit is a file, whose tests keep their order and their
fixtures, except for the files in ``SPLIT``, taken one test at a time.

**A split run can go green by not running something**, which one process
could not. So each part records what it collected and what it ran, and
the join refuses a part that left no record, parts that collected
different tests, and any test that did not run exactly once.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from collections import Counter
from itertools import groupby
from pathlib import Path

import pytest

#: Enough that the longest single test, 71 s on 2026-12-27, is what is waited for.
PARTS = 8

#: How many tests that did not run once are named before the rest are counted.
NAMED = 10

#: Files too slow to be one unit, whose tests pass in any order and alone.
SPLIT = frozenset({"test_config_defaults.py", "test_snag_claims.py"})


def units(items: list[pytest.Item]) -> list[list[pytest.Item]]:
    """What a part claims at a time, the split files' tests first."""
    single = [[item] for item in items if item.path.name in SPLIT]
    whole = [item for item in items if item.path.name not in SPLIT]
    return single + [list(group) for _, group in groupby(whole, key=lambda item: item.path)]


class Part:
    """The plugin: claim units, run them, and record what happened."""

    def __init__(self, folder: Path, number: int) -> None:
        self.claims = folder / "claims"
        self.record = folder / f"part-{number}.json"
        self.collected: list[str] = []
        self.deselected = 0
        self.ran: list[str] = []
        self.outcomes: Counter[str] = Counter()

    def _claim(self, index: int) -> bool:
        try:
            (self.claims / str(index)).touch(exist_ok=False)
        except FileExistsError:
            return False
        return True

    def pytest_deselected(self, items: list[pytest.Item]) -> None:
        self.deselected += len(items)

    @pytest.hookimpl(tryfirst=True)
    def pytest_runtestloop(self, session: pytest.Session) -> bool | None:
        self.collected = [item.nodeid for item in session.items]
        if session.testsfailed:
            return None  # A collection error: pytest's own loop refuses it.
        for index, unit in enumerate(units(session.items)):
            if not self._claim(index):
                continue
            # The next unit is not known yet, so each is torn down whole.
            for item, following in zip(unit, [*unit[1:], None], strict=True):
                item.config.hook.pytest_runtest_protocol(item=item, nextitem=following)
                if session.shouldfail:
                    raise session.Failed(session.shouldfail)
                if session.shouldstop:
                    raise session.Interrupted(session.shouldstop)
        return True

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        if hasattr(report, "wasxfail"):
            if report.when == "call":
                self.outcomes["xfailed" if report.skipped else "xpassed"] += 1
        elif report.when == "call" or not report.passed:
            self.outcomes[report.outcome] += 1

    def pytest_runtest_logfinish(self, nodeid: str) -> None:
        self.ran.append(nodeid)

    def pytest_sessionfinish(self) -> None:
        self.record.write_text(json.dumps({
            "collected": self.collected,
            "deselected": self.deselected,
            "ran": self.ran,
            "outcomes": self.outcomes,
        }))


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--part", type=int, help="this process's number among the parts")
    parser.addoption("--part-folder", help="where the parts keep their claims and records")


def pytest_configure(config: pytest.Config) -> None:
    folder = config.getoption("--part-folder")
    if folder:
        config.pluginmanager.register(Part(Path(folder), config.getoption("--part")))


def _read(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def faults(records: list[dict | None]) -> list[str]:
    """Every way the parts together are not one whole run."""
    found = [
        f"part {number} left no record of what it ran"
        for number, record in enumerate(records)
        if record is None
    ]
    present = [record for record in records if record is not None]
    if not present:
        return found
    if any(record["collected"] != present[0]["collected"] for record in present):
        found.append("the parts did not collect the same tests in the same order")
    ran = Counter(test for record in present for test in record["ran"])
    whole = {test for record in present for test in record["collected"]} | set(ran)
    wrong = [f"{test} ran {ran[test]} times" for test in sorted(whole) if ran[test] != 1]
    if len(wrong) > NAMED:
        wrong[NAMED:] = [f"and {len(wrong) - NAMED} more did not run exactly once"]
    return found + wrong


def summary(records: list[dict]) -> str:
    """One line in pytest's own words, counted over every part."""
    totals: Counter[str] = Counter()
    for record in records:
        totals.update(record["outcomes"])
    totals["deselected"] = records[0]["deselected"]
    counted = ", ".join(f"{count} {word}" for word, count in totals.items() if count)
    return f"{counted or 'no tests ran'} in {len(records)} parts"


def main(argv: list[str]) -> int:
    """Run the half in parts; ``argv`` is the skip ledger, then pytest's arguments."""
    ledger, arguments = Path(argv[0]), argv[1:]
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        (folder / "claims").mkdir()
        running: list[subprocess.Popen[bytes]] = []
        try:
            for number in range(PARTS):
                with (folder / f"part-{number}.txt").open("wb") as output:
                    running.append(subprocess.Popen(
                        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                         "-p", "tests.blind_parts", f"--part={number}", f"--part-folder={folder}",
                         "-p", "tests.blind_skips", f"--skip-ledger={folder}/skips-{number}.json",
                         *arguments],
                        stdout=output,
                        stderr=subprocess.STDOUT,
                    ))
            statuses = [part.wait() for part in running]
        finally:
            for part in running:
                if part.poll() is None:
                    part.kill()
                    part.wait()

        records = [_read(folder / f"part-{number}.json") for number in range(PARTS)]
        skips = [_read(folder / f"skips-{number}.json") for number in range(PARTS)]
        found = faults(records)
        found += [
            f"part {number} left no record of what it skipped"
            for number, skipped in enumerate(skips)
            if skipped is None
        ]
        # Every part meets the same collection error, so it is printed once.
        # The last line is left out of the comparison: it holds the duration.
        shown: set[tuple[str, ...]] = set()
        for number, status in enumerate(statuses):
            if status:
                output = (folder / f"part-{number}.txt").read_text(errors="replace")
                said = tuple(output.splitlines()[:-1])
                if said in shown:
                    continue
                shown.add(said)
                print(f"--- part {number} exited {status} ---\n{output}")
        for fault in found:
            print(fault)
        present = [record for record in records if record is not None]
        if present:
            print(summary(present))
        if any(statuses) or found:
            return next((status for status in statuses if status > 0), 1)

        joined: dict[str, str] = {}
        for skipped in skips:
            joined.update(skipped or {})
        ledger.write_text(json.dumps(joined))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

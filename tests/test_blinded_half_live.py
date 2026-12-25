"""The pre-push gate's non-``box`` half really cannot see the box.

``scripts/pytest-without-the-box.sh`` runs ``-m "not box"`` the way
GitHub's runner meets it, so a test that reads the box without the mark
fails at push rather than in CI. That is only true for what the script
hides, and until ``SNAG-TEST-020`` it hid the network alone: the Claude
settings, the unit files, ``systemctl --user`` and the journal were all
still the box's, and a probe reading each passed inside the blind.

So this drives the real script at a probe file whose every test asserts
an absence, one per thing the ``box`` mark names in ``pyproject.toml``.
The premise runs first and outside the blind: each probe is worth
something only if the thing it says is absent is present out here.
Remove a mount from the script and the probe for it passes outside and
fails inside, which is the red this file exists to give.
"""

from __future__ import annotations

import socket
import subprocess
from pathlib import Path

import pytest

from tests import blind_skips

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "pytest-without-the-box.sh"
HOME = Path.home()

SETTINGS = HOME / ".claude" / "settings.json"
UNIT_DIRS = (HOME / ".config" / "systemd" / "user", Path("/etc/systemd/system"))
DATABASE = ("127.0.0.1", 5432)
SOCKET = "/run/postgresql/.s.PGSQL.5432"


def _database_answers() -> bool:
    try:
        with socket.create_connection(DATABASE, timeout=2):
            return True
    except OSError:
        return False


def _socket_answers() -> bool:
    try:
        with socket.socket(socket.AF_UNIX) as client:
            client.connect(SOCKET)
            return True
    except OSError:
        return False


def _systemctl_user_answers() -> bool:
    result = subprocess.run(
        ["systemctl", "--user", "show", "-p", "Version"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    return result.returncode == 0


def _journal_lines(*scope: str) -> str:
    result = subprocess.run(
        ["journalctl", *scope, "-q", "-n", "1", "--no-pager"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    return result.stdout.strip()


# Each test is an absence the blind must produce. The probe imports
# nothing from this repository, so it runs whatever the suite's state.
PROBE = f'''
import socket
import subprocess
from pathlib import Path


def test_the_database_refuses():
    try:
        socket.create_connection({DATABASE!r}, timeout=2).close()
    except OSError:
        return
    raise AssertionError("the database answered inside the blind")


def test_the_database_socket_refuses():
    try:
        with socket.socket(socket.AF_UNIX) as client:
            client.connect({SOCKET!r})
    except OSError:
        return
    raise AssertionError("the database answered by its socket inside the blind")


def test_the_claude_settings_are_absent():
    assert not Path({str(SETTINGS)!r}).exists()


def test_the_user_unit_files_are_absent():
    assert not list(Path({str(UNIT_DIRS[0])!r}).iterdir())


def test_the_system_unit_files_are_absent():
    assert not list(Path({str(UNIT_DIRS[1])!r}).iterdir())


def test_systemctl_user_cannot_connect():
    result = subprocess.run(
        ["systemctl", "--user", "show", "-p", "Version"],
        capture_output=True, text=True, timeout=10,
    )
    assert result.returncode != 0, result.stdout


def test_the_system_journal_is_empty():
    result = subprocess.run(
        ["journalctl", "-q", "-n", "1", "--no-pager"],
        capture_output=True, text=True, timeout=10,
    )
    assert not result.stdout.strip(), result.stdout


def test_the_user_journal_is_empty():
    result = subprocess.run(
        ["journalctl", "--user", "-q", "-n", "1", "--no-pager"],
        capture_output=True, text=True, timeout=10,
    )
    assert not result.stdout.strip(), result.stdout
'''

PROBE_COUNT = PROBE.count("\ndef test_")


@pytest.mark.box
@pytest.mark.premise
class TestTheBoxIsVisibleOutsideTheBlind:
    """Without these, an absence inside the blind proves nothing."""

    def test_the_database_answers(self):
        assert _database_answers(), f"nothing listens on {DATABASE}"

    def test_the_database_socket_answers(self):
        assert _socket_answers(), f"nothing listens on {SOCKET}"

    def test_the_claude_settings_exist(self):
        assert SETTINGS.is_file(), SETTINGS

    @pytest.mark.parametrize("directory", UNIT_DIRS, ids=lambda p: str(p))
    def test_the_unit_directory_holds_units(self, directory: Path):
        assert list(directory.iterdir()), f"{directory} is empty"

    def test_systemctl_user_answers(self):
        assert _systemctl_user_answers()

    @pytest.mark.parametrize("scope", [(), ("--user",)], ids=["system", "user"])
    def test_the_journal_has_records(self, scope: tuple[str, ...]):
        assert _journal_lines(*scope), f"journalctl {' '.join(scope)} read nothing"


@pytest.mark.box
class TestTheBlindHidesEachOne:
    def test_every_probe_meets_an_absence(self, tmp_path: Path):
        probe = tmp_path / "test_probe.py"
        probe.write_text(PROBE)
        result = subprocess.run(
            [str(SCRIPT), "-p", "no:cacheprovider", "-rf", str(probe)],
            capture_output=True,
            text=True,
            timeout=120,
            cwd=REPO,
        )
        output = result.stdout + result.stderr
        assert result.returncode == 0, output
        # Eight passed and none deselected: a probe the script's `-m` had
        # filtered out would pass this vacuously.
        assert f"{PROBE_COUNT} passed" in output, output
        assert "deselected" not in output, output

    def test_the_probe_counts_every_absence(self):
        assert PROBE_COUNT == 8


# One test per way a skip can differ outside the blind, and two that do
# not. The specimen is the second: ``tests/test_game_spans_db.py`` was red
# for thirteen days on a date in the test, skipped in the blind and
# deselected by ``-m box``.
SKIPS = f'''
import socket

import pytest


def _database_answers():
    try:
        socket.create_connection({DATABASE!r}, timeout=2).close()
    except OSError:
        return False
    return True


needs_database = pytest.mark.skipif(not _database_answers(), reason="no database")


@needs_database
def test_skips_in_the_blind_and_passes_outside():
    pass


@needs_database
def test_skips_in_the_blind_and_fails_outside():
    raise AssertionError("red, and no push half saw it")


def test_skips_for_another_reason_outside():
    pytest.skip("no rows" if _database_answers() else "no database")


def test_skips_alike_on_both_sides():
    pytest.skip("nothing to do with the box")


@pytest.mark.xfail(reason="an expected failure ran, so it is not a skip")
def test_is_expected_to_fail():
    raise AssertionError
'''

MODULE_SKIP = f'''
import socket

import pytest

try:
    socket.create_connection({DATABASE!r}, timeout=2).close()
except OSError:
    pytest.skip("no database", allow_module_level=True)


def test_never_collected_in_the_blind():
    pass
'''


def _drive_the_blind(*probes: Path) -> tuple[int, str]:
    result = subprocess.run(
        [str(SCRIPT), "-p", "no:cacheprovider", *map(str, probes)],
        capture_output=True,
        text=True,
        timeout=120,
        cwd=REPO,
    )
    return result.returncode, result.stdout + result.stderr


@pytest.mark.box
class TestASkipIsCheckedOutsideTheBlind:
    """A test that skips for want of the box ran in neither push half (``SNAG-TEST-023``)."""

    def test_every_skip_the_blind_caused_is_named(self, tmp_path: Path):
        probe = tmp_path / "test_skips.py"
        probe.write_text(SKIPS)
        whole = tmp_path / "test_module_skip.py"
        whole.write_text(MODULE_SKIP)

        status, output = _drive_the_blind(probe, whole)

        assert status != 0, output
        assert "4 test(s) skipped only because the box was hidden" in output, output
        named = output.split("Mark each @pytest.mark.box")[1]
        assert f"{probe}::test_skips_in_the_blind_and_passes_outside" in named
        assert f"{probe}::test_skips_in_the_blind_and_fails_outside" in named
        assert f"{probe}::test_skips_for_another_reason_outside" in named
        assert f"{whole}\n" in named
        assert "test_skips_alike_on_both_sides" not in named
        assert "test_is_expected_to_fail" not in named

    def test_a_skip_the_box_did_not_cause_passes(self, tmp_path: Path):
        probe = tmp_path / "test_skips.py"
        probe.write_text('import pytest\n\n\ndef test_it():\n    pytest.skip("always")\n')

        status, output = _drive_the_blind(probe)

        assert status == 0, output
        assert "1 skipped" in output, output

    def test_a_red_blind_half_is_still_red(self, tmp_path: Path):
        """The script no longer ``exec``s pytest, so its status has to be carried."""
        probe = tmp_path / "test_red.py"
        probe.write_text("def test_it():\n    raise AssertionError\n")

        status, output = _drive_the_blind(probe)

        assert status != 0, output


class TestAMissingLedgerIsNotAnEmptyOne:
    """If the blinded half stops before writing, nothing was checked."""

    @pytest.mark.parametrize("content", [None, "", '{"half": '])
    def test_it_is_refused(self, tmp_path: Path, content: str | None, capsys):
        ledger = tmp_path / "skips.json"
        if content is not None:
            ledger.write_text(content)

        assert blind_skips.main([str(ledger)]) == 1
        assert "no readable skip ledger" in capsys.readouterr().out

    def test_an_empty_one_is_clean(self, tmp_path: Path):
        ledger = tmp_path / "skips.json"
        ledger.write_text("{}")

        assert blind_skips.main([str(ledger)]) == 0

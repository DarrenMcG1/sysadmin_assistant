"""``scripts/live-update`` moves the live folder and restarts only what changed.

The owner's ruling on question 23 (kept 2026-12-06, estate message
``40d9956f``): the daemon runs from a live folder on merged main. The script is
driven here against a scratch origin with ``systemctl``, ``kill``, the venv
sync and the health URL stubbed through its ``SYSADMIN_LIVE_*`` seams, so no
case touches the box's daemon or its units.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "live-update"
LIVE_MARK = ".local/share/sysadmin-assistant-live"

pytestmark = pytest.mark.skipif(shutil.which("flock") is None, reason="flock is util-linux")


#: Scratch repositories see none of the box's git: no inherited ``GIT_DIR``
#: (the pre-push hook runs this file with one set) and no global config, whose
#: hooks path would run the estate's gates on a scratch commit.
GIT_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | {
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
}


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=cwd, check=True, capture_output=True, text=True, env=GIT_ENV,
    ).stdout.strip()


class Box:
    """A scratch origin, a live clone detached at its main, and stubbed tools."""

    def __init__(self, tmp: Path) -> None:
        self.tmp = tmp
        self.origin = tmp / "origin.git"
        self.work = tmp / "work"
        self.live = tmp / "live"
        self.calls = tmp / "calls.log"
        self.pid = tmp / "pid"
        self.system_unit = tmp / "sysadmin.service"
        self.sync = "true"
        _git(tmp, "init", "-q", "--bare", "-b", "main", str(self.origin))
        _git(tmp, "clone", "-q", str(self.origin), str(self.work))
        self.commit({"docs/a.md": "a\n", "sysadmin/x.py": "x = 1\n"})
        _git(tmp, "clone", "-q", "--no-checkout", str(self.origin), str(self.live))
        _git(self.live, "checkout", "-q", "--detach", "origin/main")
        self.pid.write_text("100\n")
        self.system_unit.write_text(f"WorkingDirectory=/home/u/{LIVE_MARK}\n")
        (tmp / "health.json").write_text('{"status": "ok"}\n')
        self._stub("systemctl", f"""
            echo "systemctl $*" >> {self.calls}
            [[ $1 == show ]] && cat {self.pid}
            exit 0""")
        # The stub kill plays Restart=always: the daemon comes back as a new PID.
        self._stub("kill", f"""
            echo "kill $*" >> {self.calls}
            echo $(( $(cat {self.pid}) + 1 )) > {self.pid}""")

    def _stub(self, name: str, body: str) -> None:
        path = self.tmp / name
        lines = (line.strip() for line in body.splitlines())
        path.write_text("#!/usr/bin/env bash\n" + "\n".join(lines) + "\n")
        path.chmod(0o755)

    def commit(self, files: dict[str, str]) -> None:
        for name, text in files.items():
            path = self.work / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        _git(self.work, "add", "-A")
        _git(self.work, "commit", "-q", "-m", "c")
        _git(self.work, "push", "-q", "origin", "HEAD:main")

    def settled(self) -> str:
        return _git(self.live, "rev-parse", "refs/sysadmin/live-settled")

    def run(self) -> subprocess.CompletedProcess[str]:
        env = {
            **GIT_ENV,
            "SYSADMIN_LIVE": str(self.live),
            "SYSADMIN_LIVE_STATE": str(self.tmp / "state"),
            "SYSADMIN_LIVE_UNIT_DIR": str(self.tmp / "units"),
            "SYSADMIN_LIVE_SYSTEM_UNIT": str(self.system_unit),
            "SYSADMIN_LIVE_SYSTEMCTL": str(self.tmp / "systemctl"),
            "SYSADMIN_LIVE_KILL": str(self.tmp / "kill"),
            "SYSADMIN_LIVE_SYNC": self.sync,
            "SYSADMIN_LIVE_HEALTH_URL": f"file://{self.tmp / 'health.json'}",
            "SYSADMIN_LIVE_HEALTH_WAIT": "4",
        }
        return subprocess.run([str(SCRIPT)], env=env, capture_output=True, text=True, timeout=60)

    def log(self) -> str:
        return self.calls.read_text() if self.calls.exists() else ""


@pytest.fixture
def box(tmp_path: Path) -> Box:
    return Box(tmp_path)


def test_nothing_new_is_current(box: Box) -> None:
    result = box.run()
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("CURRENT")
    assert "kill" not in box.log()


def test_a_document_moves_the_folder_and_restarts_nothing(box: Box) -> None:
    box.commit({"docs/a.md": "b\n"})
    result = box.run()
    assert result.returncode == 0, result.stderr
    assert "UPDATED" in result.stdout
    assert "RESTART" not in result.stdout
    assert box.settled() == _git(box.live, "rev-parse", "HEAD")


def test_code_restarts_the_daemon_and_waits_for_a_new_pid(box: Box) -> None:
    box.commit({"sysadmin/x.py": "x = 2\n"})
    result = box.run()
    assert result.returncode == 0, result.stderr
    assert "RESTART  sysadmin.service (TERM to 100)" in result.stdout
    assert "HEALTHY" in result.stdout and "MainPID 101" in result.stdout
    assert "kill -TERM 100" in box.log()


def test_a_daemon_on_another_folder_is_left(box: Box) -> None:
    """A rollback to the work folder is never restarted from here."""
    box.system_unit.write_text("WorkingDirectory=/home/u/projects/sysadmin_assistant\n")
    box.commit({"config.yaml": "a: 1\n"})
    result = box.run()
    assert result.returncode == 0, result.stderr
    assert "LEFT     sysadmin.service runs from another folder" in result.stdout
    assert "kill" not in box.log()


def test_a_stopped_daemon_fails_the_run_and_is_retried(box: Box) -> None:
    box.pid.write_text("0\n")
    seeded = _git(box.live, "rev-parse", "HEAD")
    box.commit({"sysadmin/x.py": "x = 3\n"})
    result = box.run()
    assert result.returncode == 1
    assert "is not running" in result.stderr
    assert box.settled() == seeded
    box.pid.write_text("200\n")
    again = box.run()
    assert again.returncode == 0, again.stderr
    assert "BEHIND" in again.stdout and "TERM to 200" in again.stdout
    assert "a failed follow-up, or the first run after install-live.sh" in again.stdout


def test_a_seeded_settled_ref_is_not_reported_as_a_failure(box: Box) -> None:
    """SNAG-SYSD-012: install-live.sh seeds the ref and moves the folder.

    The first run then finds the settled commit behind the checkout with
    nothing having failed, so the line must not say a follow-up failed.
    """
    seeded = _git(box.live, "rev-parse", "HEAD")
    box.commit({"sysadmin/x.py": "x = 4\n"})
    _git(box.live, "update-ref", "refs/sysadmin/live-settled", seeded)
    _git(box.live, "fetch", "-q", "origin")
    _git(box.live, "checkout", "-q", "--detach", "origin/main")
    result = box.run()
    assert result.returncode == 0, result.stderr
    assert "BEHIND" in result.stdout
    assert "a follow-up after" not in result.stdout
    assert "TERM to 100" in result.stdout
    assert box.settled() == _git(box.live, "rev-parse", "HEAD")


def test_a_failed_sync_leaves_the_daemon_and_the_settled_ref(box: Box) -> None:
    first = box.run()
    assert first.returncode == 0
    settled = box.settled()
    box.sync = "false"
    box.commit({"uv.lock": "lock\n"})
    result = box.run()
    assert result.returncode == 1
    assert "LEFT     sysadmin.service; its environment did not sync" in result.stdout
    assert box.settled() == settled
    assert "kill" not in box.log()


def test_code_try_restarts_the_tray(box: Box) -> None:
    """try-restart, so a tray quit from its own menu is not started again."""
    box.commit({"sysadmin/x.py": "x = 5\n"})
    result = box.run()
    assert result.returncode == 0, result.stderr
    assert "TRAY     sysadmin-tray.service try-restarted" in result.stdout
    assert "systemctl --user try-restart sysadmin-tray.service" in box.log()


def test_tray_code_restarts_the_tray_and_not_the_daemon(box: Box) -> None:
    box.commit({"sysadmin_tray/app.py": "y = 1\n"})
    result = box.run()
    assert result.returncode == 0, result.stderr
    assert "TRAY" in result.stdout
    assert "kill" not in box.log()


def test_a_document_restarts_no_tray(box: Box) -> None:
    box.commit({"docs/a.md": "d\n"})
    result = box.run()
    assert result.returncode == 0, result.stderr
    assert "try-restart" not in box.log()


def test_a_failed_sync_leaves_the_tray(box: Box) -> None:
    box.sync = "false"
    box.commit({"uv.lock": "lock 2\n"})
    result = box.run()
    assert result.returncode == 1
    assert "LEFT     sysadmin-tray.service; its environment did not sync" in result.stdout
    assert "try-restart" not in box.log()


def test_a_tray_unit_change_installs_both_user_units(box: Box) -> None:
    (box.tmp / "units").mkdir()
    box.commit({
        "systemd/sysadmin-tray.service": "[Service]\n",
        "systemd/sysadmin-replay-failures.service": "[Service]\n",
    })
    result = box.run()
    assert result.returncode == 0, result.stderr
    units = "sysadmin-tray.service sysadmin-replay-failures.service"
    assert f"UNITS    {units} installed" in result.stdout
    assert (box.tmp / "units" / "sysadmin-replay-failures.service").read_text() == "[Service]\n"
    assert "systemctl --user daemon-reload" in box.log()
    assert "try-restart sysadmin-tray.service" in box.log()


def test_a_system_unit_change_is_named_as_the_owners(box: Box) -> None:
    box.commit({"systemd/sysadmin.service": "[Unit]\n"})
    result = box.run()
    assert result.returncode == 0, result.stderr
    assert "OWNER    systemd/sysadmin.service changed" in result.stdout
    assert "kill" not in box.log()


def test_a_changed_file_in_the_live_folder_is_refused(box: Box) -> None:
    (box.live / "docs" / "a.md").write_text("hand edit\n")
    box.commit({"docs/a.md": "c\n"})
    result = box.run()
    assert result.returncode == 1
    assert "has changed files" in result.stderr


def test_the_tracked_units_name_the_folder_the_script_restarts_from() -> None:
    """The script's restart guard greps the installed unit for the live path,
    so the tracked unit must hold the same spelling or no restart ever fires."""
    for unit in ("sysadmin.service", "sysadmin-failed.service"):
        assert LIVE_MARK in (REPO / "systemd" / unit).read_text(encoding="utf-8")
    # install-live.sh installs the tray units only once their tracked copies
    # name the live folder, by the same grep (Session 497).
    for unit in ("sysadmin-tray.service", "sysadmin-replay-failures.service"):
        text = (REPO / "systemd" / unit).read_text(encoding="utf-8")
        assert f"WorkingDirectory=/home/gaddi/{LIVE_MARK}\n" in text
        assert f"ExecStart=/home/gaddi/{LIVE_MARK}/.venv/bin/" in text
    assert LIVE_MARK.replace(".", r"\.") in SCRIPT.read_text(encoding="utf-8")
    service = (REPO / "systemd" / "sysadmin-assistant-live.service").read_text(encoding="utf-8")
    assert "ExecStart=%h/" + LIVE_MARK + "/scripts/live-update" in service

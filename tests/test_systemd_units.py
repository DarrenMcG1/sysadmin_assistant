"""The unit files, and the pairs inside them that must not drift apart.

Session 39. ``OnFailure=`` and ``StartLimitBurst=`` are two halves of one
change: with ``Restart=always`` and no burst limit the unit sits in
``activating (auto-restart)`` for ever and **never enters ``failed``**, so
the failure hook is installed, correct, and unreachable. That is the same
silence-reads-as-health shape the escalation ladder was built to fix, and
it is the kind of half-change this repository has shipped before — a
retention row with no ``TABLE_TIMESTAMP_MAP`` entry, an agent name absent
from ``AGENT_NAMES``.

**What these tests cannot see.** They read the files in ``systemd/``, which
is the source deployment copies *from*; nothing here can tell whether
``/etc/systemd/system`` actually matches, because CI has no such directory
and the installed copy needs root to change. Drift between the two is
caught by ``GET /api/units/status``, not by this file.
"""

from pathlib import Path

import pytest

UNITS = Path(__file__).resolve().parents[1] / "systemd"
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def _directives(unit: str) -> dict[str, str]:
    """Parse a unit file into directive → value, ignoring section headers.

    Comments are stripped, which is most of these files by volume: the
    reasoning lives in them precisely because a directive cannot carry it.
    """
    values: dict[str, str] = {}
    for raw in (UNITS / unit).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", ";", "[")):
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip()
    return values


def _credentials(unit: str) -> dict[str, str]:
    """``LoadCredential=`` id → source, every line of it.

    ``_directives`` keeps the last value of a key, and this directive is
    the one the daemon's unit repeats.
    """
    values: dict[str, str] = {}
    for raw in (UNITS / unit).read_text(encoding="utf-8").splitlines():
        key, _, value = raw.strip().partition("=")
        if key.strip() == "LoadCredential":
            cred_id, _, source = value.strip().partition(":")
            values[cred_id] = source
    return values


def _script_lines(name: str) -> list[str]:
    return (SCRIPTS / name).read_text(encoding="utf-8").splitlines()


def _script_code(name: str) -> str:
    """A script with its comment lines removed.

    These scripts are mostly comments by volume, and every one of them
    names the commands below it. Asserting on the raw text therefore
    matches the explanation as readily as the code.
    """
    return "\n".join(
        line for line in _script_lines(name) if not line.lstrip().startswith("#")
    )


def test_the_unit_directory_is_where_this_thinks_it_is():
    """Guard against every test below passing because the path is wrong."""
    assert UNITS.is_dir(), f"{UNITS} not found — adjust parents[1]"
    assert (UNITS / "sysadmin.service").is_file()


class TestFailureIsReportable:
    def test_restart_always_is_paired_with_a_burst_limit(self):
        """Without the limit, `failed` is unreachable and no hook can fire."""
        directives = _directives("sysadmin.service")
        assert directives.get("Restart") == "always"
        assert "StartLimitBurst" in directives, (
            "Restart=always with no StartLimitBurst never reaches `failed`, "
            "so OnFailure= and every `systemctl is-failed` check are dead code"
        )
        assert int(directives["StartLimitBurst"]) > 0

    def test_the_burst_window_outlasts_the_restart_delay(self):
        """A window shorter than the delays it counts can never be tripped.

        With RestartSec=10 and a burst of 5, roughly 50 seconds of loop is
        needed; a StartLimitIntervalSec below that measures nothing and the
        unit would restart for ever while looking limited.

        Under ``Type=notify`` a start that never sends ``READY=1`` also
        spends the whole start timeout in ``activating`` before it is
        killed, so the cycle the window counts is timeout + delay. Session
        327 rehearsed it at 90 + 10 s against this window: the limit
        tripped 8 min 23 s after the first start, with 97 s to spare. A
        timeout of 110 s or more would make it loop for ever.
        """
        directives = _directives("sysadmin.service")
        window = int(directives["StartLimitIntervalSec"])
        burst = int(directives["StartLimitBurst"])
        delay = int(directives["RestartSec"])
        if directives.get("Type") == "notify":
            # 90 s is systemd's DefaultTimeoutStartSec, for a unit setting none.
            delay += int(directives.get("TimeoutStartSec", "90"))
        assert window > burst * delay, (
            f"{burst} restarts {delay}s apart need more than {burst * delay}s, "
            f"but the window is {window}s — the limit can never trip"
        )

    def test_a_loop_that_wedges_on_every_start_still_reaches_failed(self):
        """The watchdog adds a restart loop of its own, and it must be finite.

        A process that sends ``READY=1`` and then wedges is killed one
        ``WatchdogSec=`` after it last pinged, and restarted ``RestartSec=``
        later. Five of those must fit inside the window, as five start
        timeouts must above, or ``OnFailure=`` never hears of it. The 10 s
        allowed for startup is above the worst start in the journal (5.8 s
        of 182, Session 332).
        """
        directives = _directives("sysadmin.service")
        window = int(directives["StartLimitIntervalSec"])
        burst = int(directives["StartLimitBurst"])
        cycle = 10 + int(directives["WatchdogSec"]) + int(directives["RestartSec"])
        assert window > burst * cycle, (
            f"{burst} watchdog kills {cycle}s apart need more than "
            f"{burst * cycle}s, but the window is {window}s"
        )

    def test_onfailure_fires_only_at_the_start_limit(self):
        """The handler says "systemd gave up", so it must hear only that.

        From systemd 254 the default ``RestartMode=normal`` passes through
        ``failed`` on each auto-restart, and ``OnFailure=`` fires on every
        failed start. Session 330 rehearsed it on 262: 4 firings for a
        3-start loop under ``normal``, 1 under ``direct``. Each firing is a
        critical row and a toast that never expires, reading "DOWN until it
        is started" while the unit is still restarting itself.
        SNAG-SYSD-010.
        """
        directives = _directives("sysadmin.service")
        assert "OnFailure" in directives
        assert directives.get("RestartMode") == "direct", (
            "OnFailure= without RestartMode=direct fires on every failed "
            "start, not only when the start limit trips"
        )

    def test_onfailure_names_a_unit_that_exists_here(self):
        """A hook pointing at a missing unit fails silently at the worst moment."""
        target = _directives("sysadmin.service")["OnFailure"]
        assert (UNITS / target).is_file(), f"OnFailure={target} has no unit file"

    def test_the_handler_has_no_failure_handler_of_its_own(self):
        """A failure handler with a failure handler is a loop."""
        assert "OnFailure" not in _directives("sysadmin-failed.service")

    def test_the_handler_is_a_oneshot_that_cannot_hang(self):
        """A handler that blocks holds a job open while the fault goes unsaid."""
        directives = _directives("sysadmin-failed.service")
        assert directives["Type"] == "oneshot"
        assert 0 < int(directives["TimeoutStartSec"]) <= 60

    @pytest.mark.box
    def test_the_handler_runs_a_script_that_exists_and_is_executable(self):
        exec_start = _directives("sysadmin-failed.service")["ExecStart"]
        script = Path(exec_start.split()[0])
        assert script.is_file(), f"ExecStart script missing: {script}"
        assert script.stat().st_mode & 0o111, f"not executable: {script}"

    @pytest.mark.parametrize(
        "flag", ["--urgency=critical", "--expire-time=0"]
    )
    def test_the_notification_persists_rather_than_expiring(self, flag):
        """The whole point of the session, in two flags.

        The reported failure was a transient toast nobody was in the room
        to see. ``--expire-time=0`` is what makes the notification still be
        there on return; without it this handler reproduces the miss.
        """
        assert flag in _script_code("notify-unit-failed.sh")

    def test_the_broker_credential_arrives_by_loadcredential_not_env(self):
        """ADR-0003: the MQTT password reaches this service as a systemd
        credential, never as configuration.

        ``config.yaml`` is tracked in git and has never held a secret, and
        this repository reads no environment variables — so the only door
        left is ``LoadCredential=``, which delivers the password into
        ``$CREDENTIALS_DIRECTORY`` without touching git, the environment,
        or the process list. The id must stay ``mqtt``: the publisher code
        will read ``$CREDENTIALS_DIRECTORY/mqtt`` by that name.
        """
        directives = _directives("sysadmin.service")
        credentials = _credentials("sysadmin.service")
        assert "mqtt" in credentials, f"no 'mqtt' credential in {credentials!r}"
        assert credentials["mqtt"].startswith("/"), "credential source must be an absolute path"
        assert "EnvironmentFile" not in directives, (
            "an EnvironmentFile= would reintroduce the env-var door this "
            "repository's conventions keep closed"
        )

    def test_the_api_token_arrives_by_the_id_the_code_reads(self):
        """SNAG-API-005: the bearer token is a credential, for ADR-0003's reasons.

        The id is pinned to ``CREDENTIAL_ID`` rather than spelt twice: a
        unit and a reader that disagree leave the daemon with no token,
        and that fails open — the warning at startup is all that says so.
        """
        from sysadmin.core.api_token import CREDENTIAL_ID, DELIVERED_DIRECTORY

        credentials = _credentials("sysadmin.service")
        assert CREDENTIAL_ID in credentials, f"no {CREDENTIAL_ID!r} in {credentials!r}"
        assert credentials[CREDENTIAL_ID].startswith("/etc/credstore/")
        # The tray reads systemd's delivered copy, named after this unit.
        assert DELIVERED_DIRECTORY.name == "sysadmin.service"

    def test_the_handler_writes_to_the_journal_before_the_session_bus(self):
        """Journald is the destination that does not need anyone logged in.

        If the notification is attempted first and the script exits on
        failure, a failure that happens while nobody is logged in is
        recorded nowhere at all.

        Comment lines are stripped first. The script explains both
        commands in prose above the code, so an ordering assertion over
        the raw text compares where they are *discussed* rather than where
        they run — which is how this test failed on its first outing while
        the script was correct.
        """
        code = _script_code("notify-unit-failed.sh")
        assert code.index("systemd-cat") < code.index("notify-send")


class TestTheWatchdogIsArmed:
    """``Type=notify`` and ``WatchdogSec=``, and the period between them.

    Session 332, the unit half of ``sysadmin/core/sd_notify.py``. The two
    directives go together: ``WatchdogSec=`` under ``Type=simple`` still
    arms a watchdog, but systemd then hands out no ``NOTIFY_SOCKET``, so
    the sender cannot ping it and the unit is killed one period after
    every start.
    """

    #: The longest the API's event loop has been measured to block, in
    #: seconds: ``GET /api/services/actions`` took up to 9.3 s on
    #: 2026-10-02 and held a concurrent ``GET /api/health`` for up to 5.3 s
    #: of it. The whole call is the bound, because the probe cannot see a
    #: block between its 50 ms polls. Re-measure before lowering
    #: ``WatchdogSec=``.
    WORST_MEASURED_BLOCK_S = 9.3

    def test_the_unit_is_notify_with_a_watchdog(self):
        directives = _directives("sysadmin.service")
        assert directives.get("Type") == "notify"
        assert int(directives.get("WatchdogSec", "0")) > 0, (
            "Type=notify with no WatchdogSec= is readiness only; a wedged "
            "event loop then stays `active` for ever"
        )

    def test_the_start_timeout_is_stated_not_inherited(self):
        """The burst arithmetic must not rest on ``system.conf``."""
        assert "TimeoutStartSec" in _directives("sysadmin.service")

    def test_half_the_period_clears_the_worst_measured_block(self):
        """The sender pings every half period, so a block over P/2 kills.

        A block that begins just before a ping is due adds to the P/2
        already elapsed since the last one, so P/2 is what the loop can
        survive, not P. The margin is 2x on top of that: the route behind
        the measurement grew from 1.3 s to 9.3 s between 2026-08-25 and
        2026-10-02.
        """
        period = int(_directives("sysadmin.service")["WatchdogSec"])
        assert period / 2 >= 2 * self.WORST_MEASURED_BLOCK_S, (
            f"WatchdogSec={period} pings every {period / 2}s, within 2x of "
            f"a {self.WORST_MEASURED_BLOCK_S}s block already measured"
        )

    def test_the_sender_is_the_main_process(self):
        """``NotifyAccess=`` stays at ``main``, the ``Type=notify`` default.

        ``sd_notify.watchdog_interval`` arms only when ``WATCHDOG_PID`` is
        its own PID, and uvicorn with ``--workers 1`` serves from the main
        process. ``all`` would let any child's datagram count as a ping.
        """
        directives = _directives("sysadmin.service")
        assert directives.get("NotifyAccess", "main") == "main"
        assert "--workers 1" in directives["ExecStart"]


class TestTheAnnouncerAsksBeforeItSpeaks:
    """SNAG-SYSD-004. The guard tested for the bus, not for a server on it.

    ``Linger=yes`` starts ``user@1000.service`` at boot, so
    ``/run/user/1000/bus`` exists with nobody logged in. The old guard
    passed there, the call reached a D-Bus activation
    (``plasma_waitforname``, whose whole job is to block until the name
    appears), and the handler was killed at ``TimeoutStartSec=30`` — four
    of four firings since 2026-08-22.

    **Note what was green throughout.**
    ``test_the_handler_is_a_oneshot_that_cannot_hang`` above asserts
    ``TimeoutStartSec`` exists and is sane, and it is: 30 seconds, which is
    the thing that *fired*. A test that the hang is bounded is not a test
    that the hang cannot happen, and this file carried the first without
    the second for the whole life of the defect.

    These are the static half. ``tests/test_notify_guard_live.py`` drives
    the guard against a real bus with nothing listening, which is the only
    place the mechanism itself is observable.
    """

    def test_the_guard_is_its_own_script_and_is_executable(self):
        """It has one production caller and is drivable on its own.

        ``check-migrations.sh``'s shape, and for its reason: a question the
        announcer must ask before it can act is testable only if it can be
        asked without the announcer's side effects, which include a journal
        line and an ``alerts`` row.
        """
        guard = SCRIPTS / "notification-server-present.sh"
        assert guard.is_file(), f"missing: {guard}"
        assert guard.stat().st_mode & 0o111, f"not executable: {guard}"

    def test_the_announcer_calls_the_guard_before_notify_send(self):
        code = _script_code("notify-unit-failed.sh")
        assert "notification-server-present.sh" in code, (
            "the announcer must ask whether anything is listening; without "
            "it, notify-send blocks for 60s on a bus with no server"
        )
        assert code.index("notification-server-present.sh") < code.index("notify-send")

    def test_the_announcer_no_longer_guards_on_the_socket(self):
        """The refuted predicate, asserted absent rather than merely replaced.

        A socket test left beside the new one would pass on a lingering box
        exactly as it did before, and the fix would be a second opinion
        rather than a correction.
        """
        code = _script_code("notify-unit-failed.sh")
        assert "-S /run/user/1000/bus" not in code, (
            "the bus socket exists at boot under Linger=yes — testing for "
            "it is the defect SNAG-SYSD-004 records"
        )

    def test_the_guard_asks_a_question_the_bus_daemon_answers(self):
        """``NameHasOwner`` cannot be caught in activation; ``Notify`` can.

        This is the whole mechanism. A call to
        ``org.freedesktop.Notifications`` on an unowned name starts
        ``plasma_waitforname``; a call to ``org.freedesktop.DBus`` is
        answered by the bus itself. Measured: five guard calls against a
        private bus started zero waiters, one ``notify-send`` started one.
        """
        code = _script_code("notification-server-present.sh")
        assert "NameHasOwner" in code
        assert "org.freedesktop.DBus" in code, (
            "the question must be addressed to the bus daemon, or asking it "
            "triggers the activation the question exists to avoid"
        )

    def test_the_guard_bounds_its_own_question(self):
        """A guard against hanging that can itself hang is not a guard.

        The measured answer is ~4 ms; the bound exists for a wedged bus
        daemon, which would otherwise leave even this call unanswered.
        """
        code = _script_code("notification-server-present.sh")
        assert "timeout" in code

    def test_the_guard_reports_not_knowing_apart_from_knowing_no(self):
        """``ports_checked``'s rule, at the size of an exit status.

        Three verdicts, ``check-migrations.sh``'s three: a server is
        listening, nothing is listening, or the question could not be
        answered. Collapsing the last two would report a broken bus as a
        box that is merely pre-login.
        """
        code = _script_code("notification-server-present.sh")
        assert "exit 0" in code and "exit 1" in code and "exit 2" in code


class TestTheReplayRunsAtEveryLogin:
    """``SNAG-SYSD-005``. The announcer speaks at the moment of the failure,
    which four times in five was a boot with nobody logged in. This unit
    speaks at the moment somebody arrives — so the property that matters is
    that it runs *again* on the next login, and most of the ways to get this
    unit wrong are ways to make it run once.
    """

    UNIT = "sysadmin-replay-failures.service"

    def test_the_unit_exists(self):
        assert (UNITS / self.UNIT).is_file()

    def test_it_is_wanted_by_the_target_that_cycles_per_login(self):
        """``graphical-session.target``, never ``default.target``.

        ``Linger=yes`` keeps ``user@1000.service`` alive across logouts, so
        a unit hung off ``default.target`` runs once at boot — with no
        display, which is the bug — and never again. The graphical target
        is stopped at logout and started at login, which the journal shows
        against the tray: stopped 2026-08-22 23:38:42, started 2026-08-23
        14:44:57.
        """
        directives = _directives(self.UNIT)
        assert directives["WantedBy"] == "graphical-session.target"
        assert directives["After"] == "graphical-session.target"

    def test_it_does_not_remain_after_exit(self):
        """The one directive that would silently reduce this to a single run.

        A ``oneshot`` with ``RemainAfterExit=yes`` stays ``active`` once it
        has run, so the next start of the target does not pull it in again
        — and the failure mode is silence at every login after the first,
        which is this entry's own defect rebuilt inside its fix.
        """
        assert "RemainAfterExit" not in _directives(self.UNIT)

    def test_it_is_a_oneshot_with_no_restart(self):
        """A retry inside one session repeats a question already answered.

        The script waits a full derived budget for a notification server; if
        that failed, starting it again immediately asks the same thing.
        """
        directives = _directives(self.UNIT)
        assert directives["Type"] == "oneshot"
        assert "Restart" not in directives

    def test_its_timeout_is_a_backstop_and_not_the_bound(self):
        """``SNAG-SYSD-004``'s lesson: the unit timeout must not be the only bound.

        There, ``TimeoutStartSec=30`` was the sole limit on a call that
        wanted 60, so the only symptom of the defect was a killed unit.
        Here every component bounds itself and this sits above the sum, so
        reaching it means something stranger than a slow login.
        """
        from sysadmin.core.failure_replay import MAX_SPOKEN, WAIT_BUDGET_SECONDS

        timeout = int(_directives(self.UNIT)["TimeoutStartSec"])
        worst_case = WAIT_BUDGET_SECONDS + MAX_SPOKEN * 30
        assert timeout > worst_case, (
            f"TimeoutStartSec={timeout} would kill a run that is still within "
            f"its own bounds ({worst_case:.0f}s)"
        )

    def test_it_runs_a_console_script_this_project_declares(self):
        """Wired and undeclared is a unit that fails at every login.

        The same half-change shape as a retention row with no
        ``TABLE_TIMESTAMP_MAP`` entry, at the size of an entry point.
        """
        exec_start = _directives(self.UNIT)["ExecStart"]
        binary = Path(exec_start.split()[0])
        assert binary.name == "sysadmin-replay-failures"

        pyproject = (UNITS.parent / "pyproject.toml").read_text(encoding="utf-8")
        assert "sysadmin-replay-failures = " in pyproject

    @pytest.mark.box
    def test_it_names_the_working_directory(self):
        """The monitorable-project contract's requirement, and load-bearing
        here: the script resolves the guard relative to the repository.

        The repository it runs is the live folder since Session 497, a
        checkout of origin/main, and the binary must come from that
        checkout's venv, not the work folder's.
        """
        directives = _directives(self.UNIT)
        live = Path.home() / ".local/share/sysadmin-assistant-live"
        assert directives["WorkingDirectory"] == str(live)
        assert directives["ExecStart"].startswith(f"{live}/.venv/bin/")

"""How far back the journal reaches, and the loops and floods that shorten it.

Session 414 found the gap.  journald runs on its defaults here, so the
system and user files share one 4G cap.  baloo's crash loop wrote about
207k ``systemd-coredump`` records between 2026-10-20 and 2026-10-22,
filled that cap, and the vacuum cut the journal back to three days.
**Nothing in this service noticed**: venture-assistant did, when its
nightly drain found 10-17 to 10-20 gone (estate message ``4a35a2e7``).
estate-manager's ADR-0185 places the box's disk disposition with this
repository, so the watch is here.

Three families, one per cause a reader can act on:

- ``Short journal window`` — the oldest retained record is younger than
  ``min_window_days``.  This is the symptom every journal reader pays
  for, whatever filled the cap.
- ``Core dump loop in <exe>`` — one executable dumped ``loop_count``
  times or more in the last ``loop_window_minutes``.  This is the cause
  seen hours before the window collapses: baloo's loop ran for two and
  a half days before anyone looked.
- ``Journal flood from <identifier>`` — one ``SYSLOG_IDENTIFIER`` wrote
  ``flood_lines`` lines or more in the last ``flood_window_minutes``.
  The same early cause for a program that only logs too much, which
  dumps no core and so never reached the loop family: Steam's web
  helper wrote 13.4 M lines in three nights from 2026-12-04, and the
  window row opened on 2026-12-11, after the damage (``SNAG-LOG-023``).

Six rules.

1. **The window is the shorter of the two scopes.**  The daemon reads
   both: the system journal, and its user's own with ``--user``.
   Measured 2026-10-23 they started five minutes apart (12:16 and
   12:21), because journald vacuums one directory.  The shorter one is
   what a reader of either scope can rely on.
2. **Not knowing is not a fault, and it holds open rows.**  A read that
   fails raises nothing and resolves nothing, so a broken ``journalctl``
   cannot close a row that is still true.  That is
   :mod:`sysadmin.monitor.collation`'s fail-open rule.
3. **Raised once per open row; this family resolves its own rows.**  It
   stays out of :data:`sysadmin.monitor.agent.RESOLVABLE_TITLE_PATTERNS`
   for collation's rule-4 reason: a second owner closes a row while the
   first still holds it true.  The window title ends in a word none of those
   patterns ends in, and a test pins that.  The loop and flood titles
   end in a program's name, so an executable or identifier named for
   one of the service kinds (``critical``, ``unreachable``) would be
   matched; no such program exists here, and the test pins the names
   measured.
4. **A loop is counted per executable, never in total.**  The remedy is
   per program (disable it, fix it), and a total would sum three
   unrelated browser crashes into one false loop.  Measured over the
   24 hours to 2026-10-23 21:50: three dumps from three executables.
   The flood's worst hour held 11,963 from ``baloo_file_extractor``.
5. **A flood is counted per identifier too, and its line sits between
   two measured populations.**  Measured 2026-12-13 over the whole
   retained journal (2026-12-05 02:49 to 14:00 that day, 16.2 M lines,
   159 identifiers), as a trailing hour at every five-minute poll: the
   busiest program that is not a fault, venture's ``llama-server``
   (``venture-chat-large.service``, a per-request prompt-cache dump
   during its nightly run), peaked at 112,538; Steam's flood peaked at
   682,662.  Every other identifier stayed under 3,400 in any clock
   hour.  The default of 250,000 leaves 2.2 times below it and 2.7
   above, and each of Steam's four floods crossed it 25 to 110 minutes
   after it began, days before the window fell under its floor.
6. **One read, both scopes, values only.**  An unflagged ``journalctl``
   run as the daemon's user merges the system journal with that user's
   own, so a ``--user`` read beside it would count Steam twice.
   ``-o cat --output-fields=SYSLOG_IDENTIFIER`` prints one identifier
   per record and nothing for a record without one (2 of 941,900 in
   the day to 2026-12-13 14:00), and it read Steam's worst hour in
   1.75 s where JSON took 7 s.  **Stated limit**: a flood near ten
   million lines an hour would outrun :func:`_run`'s 30 s timeout, the
   read would return ``None``, and rule 2 would raise nothing.  The
   window row still opens when the cap fills.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from sysadmin.monitor.journal import _run, since_timestamp

#: ``details`` key marking the window row.  Its value is always
#: :data:`WINDOW_SUBJECT`, because the box has one journal window.
HORIZON_DETAIL_KEY = "journal_horizon"
WINDOW_SUBJECT = "window"

#: ``details`` key naming the executable a loop row is about.
COREDUMP_DETAIL_KEY = "coredump_exe"

#: ``details`` key naming the identifier a flood row is about.  Distinct
#: from :data:`HORIZON_DETAIL_KEY`, or the window branch would claim it.
FLOOD_DETAIL_KEY = "journal_flood_identifier"

#: Both families are ``warning``, for collation's reason: ``critical``
#: breaks through DND and ``info`` is below the tray's notify floor.
HORIZON_SEVERITY = "warning"

#: ``systemd-coredump``'s catalogue id for "Process … dumped core".
#: Filtering on it keeps the read to dump records alone; the unit's
#: other lines (start, stop, the stack trace) carry other ids or none.
COREDUMP_MESSAGE_ID = "fc2e22bc6ee647b6b90729ab34a250b1"

WINDOW_TITLE = "Short journal window"


def loop_title(exe: str) -> str:
    """The title for a dump loop in ``exe``, its basename last."""
    return f"Core dump loop in {os.path.basename(exe)}"


def flood_title(identifier: str) -> str:
    """The title for a journal flood from ``identifier``."""
    return f"Journal flood from {identifier}"


@dataclass(frozen=True)
class Window:
    """How far back the journal reaches, per scope.

    ``None`` for a scope whose read failed or came back empty.
    """

    system_head: datetime | None
    user_head: datetime | None
    measured_at: datetime

    @property
    def head(self) -> datetime | None:
        """The newer of the two heads — rule 1.  ``None`` if both failed."""
        heads = [h for h in (self.system_head, self.user_head) if h is not None]
        return max(heads) if heads else None

    @property
    def days(self) -> float | None:
        head = self.head
        if head is None:
            return None
        return (self.measured_at - head).total_seconds() / 86_400


@dataclass(frozen=True)
class Loop:
    """One executable that dumped core at least ``loop_count`` times."""

    exe: str
    count: int
    window_minutes: int

    @property
    def title(self) -> str:
        return loop_title(self.exe)

    @property
    def message(self) -> str:
        return (
            f"{self.exe} dumped core {self.count} times in the last "
            f"{self.window_minutes} minutes. Each dump is a journal "
            f"record, and a loop fills the journal's size cap until the "
            f"vacuum cuts its window short. Stop the program or fix the "
            f"crash; coredumpctl info {os.path.basename(self.exe)} shows "
            f"the newest trace."
        )

    @property
    def details(self) -> dict[str, Any]:
        return {
            COREDUMP_DETAIL_KEY: self.exe,
            "dumps": self.count,
            "window_minutes": self.window_minutes,
        }


@dataclass(frozen=True)
class Flood:
    """One ``SYSLOG_IDENTIFIER`` that wrote at least ``flood_lines`` lines."""

    identifier: str
    count: int
    window_minutes: int

    @property
    def title(self) -> str:
        return flood_title(self.identifier)

    @property
    def message(self) -> str:
        return (
            f"{self.identifier} wrote {self.count:,} journal lines in the "
            f"last {self.window_minutes} minutes. The journal keeps a fixed "
            f"size, so a flood pushes out older records until the window "
            f"falls short. Find what it repeats with journalctl "
            f"SYSLOG_IDENTIFIER={self.identifier} -n 20, then quieten or "
            f"fix the program."
        )

    @property
    def details(self) -> dict[str, Any]:
        return {
            FLOOD_DETAIL_KEY: self.identifier,
            "lines": self.count,
            "window_minutes": self.window_minutes,
        }


def window_message(window: Window, min_days: float) -> str:
    """The window row's sentence, stating both instants and the floor."""
    head = window.head
    assert head is not None and window.days is not None
    return (
        f"The journal reaches back {window.days:.1f} days, to "
        f"{head.astimezone():%Y-%m-%d %H:%M}, under the {min_days:g}-day "
        f"floor. Records older than that are gone, so a reader that "
        f"looks further back finds nothing. Usual cause: something "
        f"flooding the journal (see any open core dump loop or "
        f"journal flood row); "
        f"journalctl --disk-usage shows the cap."
    )


def window_details(window: Window, min_days: float) -> dict[str, Any]:
    return {
        HORIZON_DETAIL_KEY: WINDOW_SUBJECT,
        "window_days": round(window.days or 0.0, 2),
        "min_window_days": min_days,
        "system_head": window.system_head.isoformat() if window.system_head else None,
        "user_head": window.user_head.isoformat() if window.user_head else None,
    }


def is_short(window: Window, min_days: float) -> bool | None:
    """Whether the window is under the floor; ``None`` when unknown."""
    days = window.days
    if days is None:
        return None
    return days < min_days


def loops_from(
    exe_counts: dict[str, int], loop_count: int, window_minutes: int
) -> list[Loop]:
    """Executables at or over ``loop_count``, most dumps first — rule 4."""
    found = [
        Loop(exe=exe, count=n, window_minutes=window_minutes)
        for exe, n in exe_counts.items()
        if n >= loop_count
    ]
    return sorted(found, key=lambda loop: (-loop.count, loop.exe))


def floods_from(
    identifier_counts: dict[str, int], flood_lines: int, window_minutes: int
) -> list[Flood]:
    """Identifiers at or over ``flood_lines``, most lines first — rule 5."""
    found = [
        Flood(identifier=ident, count=n, window_minutes=window_minutes)
        for ident, n in identifier_counts.items()
        if n >= flood_lines
    ]
    return sorted(found, key=lambda flood: (-flood.count, flood.identifier))


def _epoch_head(stdout: str | None) -> datetime | None:
    """The ``__REALTIME_TIMESTAMP`` of a one-record JSON read, or ``None``."""
    if not stdout:
        return None
    try:
        micros = int(json.loads(stdout.splitlines()[0])["__REALTIME_TIMESTAMP"])
    except (ValueError, KeyError, TypeError, IndexError):
        return None
    return datetime.fromtimestamp(micros / 1_000_000, tz=UTC)


async def read_head(user: bool) -> datetime | None:
    """The oldest retained record's time in one scope.

    ``-n +1`` is the oldest record (systemd 255 and later) and costs
    about 2 ms here, against a journal of 4G.  No ``build_env`` is
    needed for ``--user``: journalctl reads the files, not the bus, and
    it answered under the daemon's stripped environment.
    """
    cmd = ["journalctl", "-n", "+1", "-o", "json",
           "--output-fields=__REALTIME_TIMESTAMP", "--no-pager", "-q"]
    if user:
        cmd.insert(1, "--user")
    return _epoch_head(await _run(cmd, "journal-head"))


async def read_window(now: datetime | None = None) -> Window:
    """Both scopes' heads, measured against ``now``."""
    return Window(
        system_head=await read_head(user=False),
        user_head=await read_head(user=True),
        measured_at=now or datetime.now(UTC),
    )


async def read_dump_counts(
    window_minutes: int, now: datetime | None = None
) -> dict[str, int] | None:
    """Core dumps per executable in the last ``window_minutes``.

    ``None`` when the read failed, which is not the same as no dumps —
    rule 2.  The flood's worst hour was 11,963 records and read in
    0.55 s, inside :func:`sysadmin.monitor.journal._run`'s 30 s timeout.
    """
    since = (now or datetime.now(UTC)) - timedelta(minutes=window_minutes)
    cmd = ["journalctl", f"MESSAGE_ID={COREDUMP_MESSAGE_ID}",
           "--since", since_timestamp(since), "-o", "json",
           "--output-fields=COREDUMP_EXE", "--no-pager", "-q"]
    stdout = await _run(cmd, "systemd-coredump")
    if stdout is None:
        return None
    counts: dict[str, int] = {}
    for line in stdout.splitlines():
        try:
            exe = json.loads(line).get("COREDUMP_EXE")
        except ValueError:
            continue
        if isinstance(exe, str) and exe:
            counts[exe] = counts.get(exe, 0) + 1
    return counts


async def read_identifier_counts(
    window_minutes: int, now: datetime | None = None
) -> dict[str, int] | None:
    """Journal lines per ``SYSLOG_IDENTIFIER`` in the last ``window_minutes``.

    ``None`` when the read failed — rule 2.  One unflagged read covers
    both scopes, and a record with no identifier prints nothing — rule 6.
    """
    since = (now or datetime.now(UTC)) - timedelta(minutes=window_minutes)
    cmd = ["journalctl", "--since", since_timestamp(since), "-o", "cat",
           "--output-fields=SYSLOG_IDENTIFIER", "--no-pager", "-q"]
    stdout = await _run(cmd, "journal-flood")
    if stdout is None:
        return None
    counts: dict[str, int] = {}
    for line in stdout.splitlines():
        if line:
            counts[line] = counts.get(line, 0) + 1
    return counts

"""The session-opening block, measured against the box (SNAG-ESTATE-008).

``docs/roadmap/STATUS.md`` opens with what a sitting is owed.  Measured on
2026-08-16, all three actions it carried had already been done — two of
them by a party that never touched the document — and it went on asking
for five sittings; on 2026-08-24 the same file asserted a retention
boundary three hours before it happened.  Nothing had ever checked it.

These tests pin the three things that make the check worth having: that a
claim it cannot read is *unknown* rather than agreement, that the two
kinds of failure stay told apart (a stale document and a stale box want
opposite repairs), and that the patterns still find the claims in the real
file — which is the failure mode of the whole mechanism, since a reworded
sentence would otherwise retire the check in silence.
"""

import ast
import contextlib
import os
import re
import subprocess
import sys
import time
from dataclasses import replace
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.routing import APIRoute

from sysadmin.core.config import REPO_ROOT
from sysadmin.core.schema_guard import EXIT_STATUS, SchemaStatus
from sysadmin.ops_claims import (
    CHECK_KEYS,
    CLAIM_PATTERNS,
    CODE_SPAN_RE,
    COLLECT_TIMEOUT_SECONDS,
    DAEMON_ROOT_MODULE,
    EXPIRY_FORMAT,
    EXPIRY_NAIVE_FORMAT,
    FLAP_PIN_FLIPS_AT,
    FLAP_WINDOW_DAYS,
    KEYLESS_CHECKS,
    MARKER_RE,
    MAX_NAMED_ALERTS,
    PACKAGE,
    SCHEMA_SCRIPT,
    STATUS_PATH,
    Claim,
    DatabaseFacts,
    FlapReading,
    FolderSchema,
    Marker,
    SourceSweep,
    UnitState,
    _schema_work_folder_detail,
    _work_folder_detail,
    check_alerts,
    check_all,
    check_deploy,
    check_expiry,
    check_flapping,
    check_markers,
    check_open_titles,
    check_rotating,
    check_schema,
    check_tests,
    claim_sentence,
    code_spans,
    compare_claim,
    daemon_modules,
    flapping_candidates,
    flatten,
    like_matches,
    load_region,
    main,
    measure_database,
    measure_folder_schema,
    measure_live_schema,
    measure_routes,
    measure_tests,
    measure_unit,
    newest_source,
    overall,
    printed_region,
    quick_status_rows,
    read_claim,
    read_markers,
    rotating_patterns,
    states_clock,
    status_figures,
    sweep_sources,
)
from sysadmin.snag_claims import strip_code_spans


@contextlib.contextmanager
def _zone(name: str):
    """Run a block at a nominated timezone, restoring the box's own.

    ``time.tzset`` is what makes ``astimezone()`` move, so the zone cannot
    be injected as an argument: :func:`sysadmin.ops_claims.check_expiry`
    reads the process's idea of local time exactly as the document's own
    author does.  Copied in shape from the ``SNAG-ESTATE-013`` check that
    retired with the entry — the mechanism it drove lives on here.
    """
    before = os.environ.get("TZ")
    os.environ["TZ"] = name
    time.tzset()
    try:
        yield
    finally:
        if before is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = before
        time.tzset()


DOCUMENT = """# Project Status Dashboard

> **No deploy is owed.** `sysadmin` was restarted at **2026-08-24 09:58:28**
> and `alerts` holds **2** unresolved rows in total.

## Quick Status

| Area | Status | Notes |
|------|--------|-------|
| API | Complete | **46 routes** across 8 routers; *44 before Session 27* |
| Database | Complete | **14 tables** (15 counting `alembic_version`), head **013** |

---

## Recently Completed

- an older sitting, when there were **99 routes** and head **007**
"""


class TestPrintedRegion:
    def test_it_stops_at_the_heading_after_the_table(self):
        """Rule 1.

        The rest of the file restates old figures on purpose, so a region
        that ran to the end of the document would find two values for
        every claim and report the lot unreadable.  Falsified by widening
        the region: with the whole document passed in, ``routes`` reads
        ``None``.
        """
        region = printed_region(DOCUMENT)
        assert region is not None
        assert "**46 routes**" in region
        assert "**99 routes**" not in region
        assert read_claim(region, "routes") == ("46", "")
        assert read_claim(DOCUMENT, "routes")[0] is None

    def test_it_keeps_the_block_above_the_table(self):
        """The sub-session block is the half the snag was filed about."""
        region = printed_region(DOCUMENT)
        assert region is not None
        assert "restarted at **2026-08-24 09:58:28**" in region

    def test_a_document_with_no_quick_status_is_none_not_empty(self):
        """A guessed region would narrow to nothing and blame the prose.

        ``None`` sends every claim to ``unknown`` naming the *file*, which
        is a different instruction to the reader from "the sentence has
        been reworded".
        """
        assert printed_region("# Something else entirely\n\nno table here\n") is None
        region, problem = load_region(Path("/nonexistent/STATUS.md"))
        assert region is None
        assert "could not be read" in problem


class TestReadClaim:
    def test_a_missing_claim_names_the_pattern_it_looked_for(self):
        value, problem = read_claim("nothing of interest", "routes")
        assert value is None
        assert "routes" in problem

    def test_two_different_figures_are_refused_rather_than_resolved(self):
        """Rule 2.

        Taking the first match would report agreement with whichever half
        happened to be written first, while the document went on
        contradicting itself.  Falsified by ``re.search`` in place of
        ``finditer``: this returns ``"46"`` and passes the wrong way.
        """
        value, problem = read_claim("**46 routes** … later, **47 routes**", "routes")
        assert value is None
        assert "2 different figures" in problem
        assert "46" in problem and "47" in problem

    def test_the_same_figure_twice_is_still_one_claim(self):
        """A block that restates a figure consistently has not drifted."""
        assert read_claim("**46 routes** … still **46 routes**", "routes") == ("46", "")


class TestCompareClaim:
    def test_an_unmeasured_box_is_unknown_and_says_which_side_failed(self):
        """Rule 2 — ``unknown`` is not a flavour of ``mismatch``.

        "The sentence was reworded" and "PostgreSQL is down" call for
        entirely different responses, so the note names the side.
        """
        claim = compare_claim(
            "k", "K", "46", "", None, "the database did not answer (OperationalError)"
        )
        assert claim.verdict == "unknown"
        assert "database did not answer" in claim.note

    def test_an_unreadable_document_is_unknown_not_match(self):
        claim = compare_claim("k", "K", None, "the block states no figure", "46", "")
        assert claim.verdict == "unknown"
        assert "no figure" in claim.note

    def test_agreement_carries_no_note(self):
        claim = compare_claim("k", "K", "46", "", "46", "")
        assert claim.verdict == "match"
        assert claim.note == ""


class TestAlerts:
    def _facts(self, count, titles=()):
        return DatabaseFacts(tables=14, unresolved=count, open_titles=tuple(titles))

    def test_a_rise_says_something_opened_since(self):
        claim = check_alerts("holds **2** unresolved rows", "", self._facts(7))
        assert claim.verdict == "mismatch"
        assert "5 more" in claim.note

    def test_a_fall_says_an_action_may_already_be_done(self):
        """Rule 5, and it is the case the snag was filed for.

        ``SNAG-DB-002``'s eight collation rows resolved themselves when
        estate-manager ran the ``REINDEX``; four documents went on asking
        for it for three days.  A fall is the signal that already existed
        and had no reader.
        """
        claim = check_alerts("holds **8** unresolved rows", "", self._facts(0))
        assert claim.verdict == "mismatch"
        assert "8 fewer" in claim.note
        assert "already be done" in claim.note

    def test_the_open_rows_are_named_and_the_overflow_is_stated(self):
        """A cap that drops rows silently is the roll-up that names nothing."""
        titles = [f"warning: fault {n}" for n in range(MAX_NAMED_ALERTS + 3)]
        claim = check_alerts("holds **8** unresolved rows", "", self._facts(len(titles), titles))
        assert len(claim.detail) == MAX_NAMED_ALERTS + 1
        assert claim.detail[-1] == "… and 3 more"

    def test_no_open_rows_means_no_detail(self):
        claim = check_alerts("holds **0** unresolved rows", "", self._facts(0))
        assert claim.verdict == "match"
        assert claim.detail == ()


class TestDeploy:
    UNIT = UnitState(
        loaded=True,
        active_state="active",
        entered_at=1000.0,
        main_pid="4242",
        working_directory=str(REPO_ROOT),
    )

    @staticmethod
    def _sweep(served=None, unserved=None, problem=""):
        return SourceSweep(served, unserved, problem)

    def test_a_source_edit_after_the_start_names_the_file_and_the_remedy(self):
        """Rule 4 — the running process is not serving what is on disk."""
        with patch(
            "sysadmin.ops_claims.sweep_sources",
            return_value=self._sweep(served=(REPO_ROOT / "sysadmin" / "main.py", 2000.0)),
        ):
            claim = check_deploy(self.UNIT)
        assert claim.verdict == "mismatch"
        assert "kill -TERM 4242" in claim.note
        assert claim.detail and "sysadmin/main.py" in claim.detail[0]

    def test_a_start_after_the_newest_edit_is_a_match(self):
        with patch(
            "sysadmin.ops_claims.sweep_sources",
            return_value=self._sweep(served=(REPO_ROOT / "sysadmin" / "main.py", 500.0)),
        ):
            claim = check_deploy(self.UNIT)
        assert claim.verdict == "match"
        assert claim.detail == ()

    def test_a_newer_module_outside_the_graph_is_a_match_that_names_it(self):
        """The defect this rewrite closes, stated as behaviour.

        ``snag_claims.py`` is a console script the daemon never imports.
        Sweeping every ``.py`` reported a restart owed for it on eleven
        consecutive sittings; the restart moved nothing a caller could
        observe, and ``SNAG-SYSD-007`` is what the eleventh eventually
        cost.  The verdict is what changes.  The *naming* is what stops
        the fix from being a silence — a reader who saw the edit must be
        able to tell "considered" from "never looked at".
        """
        with patch(
            "sysadmin.ops_claims.sweep_sources",
            return_value=self._sweep(
                served=(REPO_ROOT / "sysadmin" / "main.py", 500.0),
                unserved=(REPO_ROOT / "sysadmin" / "snag_claims.py", 2000.0),
            ),
        ):
            claim = check_deploy(self.UNIT)
        assert claim.verdict == "match"
        assert claim.note == ""
        assert claim.detail and "sysadmin/snag_claims.py" in claim.detail[0]
        assert "no restart is owed" in claim.detail[0]

    def test_an_older_module_outside_the_graph_is_not_mentioned(self):
        """Only a file newer than the start could have been misread."""
        with patch(
            "sysadmin.ops_claims.sweep_sources",
            return_value=self._sweep(
                served=(REPO_ROOT / "sysadmin" / "main.py", 500.0),
                unserved=(REPO_ROOT / "sysadmin" / "snag_claims.py", 600.0),
            ),
        ):
            claim = check_deploy(self.UNIT)
        assert claim.verdict == "match"
        assert claim.detail == ()

    def test_a_graph_that_could_not_be_walked_is_unknown(self):
        """Rule 2, in the direction that matters most for this check.

        An incomplete walk is a *narrower* population, and a narrower
        population reports a restart is not owed.  Falling back to the
        whole sweep would be the old defect and falling back to nothing
        would be zero-because-blind served as zero-because-clean, so the
        walk is total or the claim is unknown.
        """
        with patch(
            "sysadmin.ops_claims.sweep_sources",
            return_value=self._sweep(problem="could not parse main.py (SyntaxError)"),
        ):
            claim = check_deploy(self.UNIT)
        assert claim.verdict == "unknown"
        assert "SyntaxError" in claim.note

    def test_an_empty_graph_is_unknown_rather_than_a_match(self):
        with patch(
            "sysadmin.ops_claims.sweep_sources", return_value=self._sweep()
        ):
            claim = check_deploy(self.UNIT)
        assert claim.verdict == "unknown"
        assert DAEMON_ROOT_MODULE in claim.note

    def test_a_unit_systemd_has_never_heard_of_is_unknown(self):
        """The trap this module exists to remove, in its own measurement.

        ``systemctl show`` answers for a unit that does not exist, exits
        ``0``, and prints ``ActiveState=inactive``.  Read without the
        ``LoadState`` gate that is a timestamp of ``0`` — older than every
        file on disk — so the deploy check would report a restart owed on
        a box where the unit is not installed at all.
        """
        absent = UnitState(loaded=False, active_state="", entered_at=None, problem="not-found")
        claim = check_deploy(absent)
        assert claim.verdict == "unknown"
        assert claim.measured is None

    def test_it_sweeps_the_folder_the_unit_runs_from(self):
        """The unit's ``WorkingDirectory`` is the root swept, never the checkout."""
        live = Path("/srv/live")
        unit = replace(self.UNIT, working_directory=str(live))
        with patch(
            "sysadmin.ops_claims.sweep_sources",
            return_value=self._sweep(served=(live / "sysadmin" / "main.py", 500.0)),
        ) as sweep, patch("sysadmin.ops_claims._work_folder_detail", return_value=()):
            claim = check_deploy(unit)
        assert sweep.call_args.args == (live / "sysadmin",)
        assert claim.verdict == "match"
        assert str(live) in claim.measured

    @pytest.mark.parametrize("folder", ["", "relative/path"])
    def test_a_unit_naming_no_absolute_folder_is_unknown(self, folder):
        """Falling back to the work folder would be the defect this fixes."""
        unit = replace(self.UNIT, working_directory=folder)
        with patch("sysadmin.ops_claims.sweep_sources") as sweep:
            claim = check_deploy(unit)
        assert claim.verdict == "unknown"
        assert "WorkingDirectory" in claim.note
        sweep.assert_not_called()


class TestDeployFromTheLiveFolder:
    """The deploy claim at two real trees, neither of them this checkout.

    Not stubbed at ``sweep_sources``, because the stubbed cases above pass
    paths under ``REPO_ROOT`` and so cannot reach the ``relative_to`` the
    detail lines render with: a live-folder path made relative to the
    checkout raises.
    """

    MAIN = {"main": "from sysadmin.held import thing\n", "held": "thing = 1\n"}

    def _unit(self, folder: Path) -> UnitState:
        return UnitState(True, "active", 1000.0, "4242", working_directory=str(folder))

    @staticmethod
    def _age(root: Path, stamp: float) -> None:
        for path in root.rglob("*.py"):
            os.utime(path, (stamp, stamp))

    def test_a_live_edit_after_the_start_is_a_restart_owed(self, tmp_path):
        live = tmp_path / "live"
        _tree(live, self.MAIN)
        self._age(live, 2000.0)
        with patch("sysadmin.ops_claims._work_folder_detail", return_value=()):
            claim = check_deploy(self._unit(live))
        assert claim.verdict == "mismatch"
        assert "kill -TERM 4242" in claim.note
        assert claim.detail[0].startswith("sysadmin/")

    def test_a_newer_unserved_live_module_is_named_relative_to_the_live_folder(self, tmp_path):
        live = tmp_path / "live"
        _tree(live, {**self.MAIN, "tool": "x = 1\n"})
        self._age(live, 500.0)
        os.utime(live / "sysadmin" / "tool.py", (2000.0, 2000.0))
        with patch("sysadmin.ops_claims._work_folder_detail", return_value=()):
            claim = check_deploy(self._unit(live))
        assert claim.verdict == "match"
        assert claim.detail[0].startswith("sysadmin/tool.py")
        assert "no restart is owed" in claim.detail[0]

    def test_a_branch_edit_in_the_work_folder_is_a_match_that_says_what_it_waits_on(
        self, tmp_path
    ):
        """The original defect: a work-folder edit read as a restart owed."""
        live, work = tmp_path / "live", tmp_path / "work"
        _tree(live, self.MAIN)
        _tree(work, {**self.MAIN, "held": "thing = 2\n"})
        self._age(live, 500.0)
        self._age(work, 2000.0)
        detail = _work_folder_detail(live, 1000.0, work)
        assert detail and detail[0].startswith("sysadmin/held.py")
        assert "after the merge and live-update" in detail[0]
        with patch(
            "sysadmin.ops_claims._work_folder_detail",
            side_effect=lambda folder, entered: _work_folder_detail(folder, entered, work),
        ):
            claim = check_deploy(self._unit(live))
        assert claim.verdict == "match"
        assert claim.detail == detail

    def test_a_merged_module_rewritten_by_a_branch_switch_is_not_named(self, tmp_path):
        """``SNAG-SYSD-013``: newer mtimes over the bytes the live folder holds."""
        live, work = tmp_path / "live", tmp_path / "work"
        _tree(live, self.MAIN)
        _tree(work, self.MAIN)
        self._age(live, 500.0)
        self._age(work, 2000.0)
        assert _work_folder_detail(live, 1000.0, work) == ()

    def test_a_merged_module_written_last_does_not_hide_a_real_edit(self, tmp_path):
        """The bytes are compared before the newest is taken, not after."""
        live, work = tmp_path / "live", tmp_path / "work"
        _tree(live, self.MAIN)
        _tree(work, {**self.MAIN, "held": "thing = 2\n"})
        self._age(work, 2000.0)
        os.utime(work / "sysadmin" / "main.py", (3000.0, 3000.0))
        detail = _work_folder_detail(live, 1000.0, work)
        assert detail and detail[0].startswith("sysadmin/held.py")

    def test_a_module_only_the_branch_has_is_named(self, tmp_path):
        """No live copy to compare against is a difference, not an error."""
        live, work = tmp_path / "live", tmp_path / "work"
        _tree(live, {"main": "x = 1\n"})
        _tree(work, self.MAIN)
        self._age(work, 500.0)
        os.utime(work / "sysadmin" / "held.py", (2000.0, 2000.0))
        detail = _work_folder_detail(live, 1000.0, work)
        assert detail and detail[0].startswith("sysadmin/held.py")


    def test_the_work_folder_says_nothing_when_the_daemon_runs_it(self, tmp_path):
        work = tmp_path / "work"
        _tree(work, self.MAIN)
        self._age(work, 2000.0)
        assert _work_folder_detail(work, 1000.0, work) == ()

    def test_an_older_work_folder_says_nothing(self, tmp_path):
        live, work = tmp_path / "live", tmp_path / "work"
        _tree(live, self.MAIN)
        _tree(work, self.MAIN)
        self._age(work, 500.0)
        assert _work_folder_detail(live, 1000.0, work) == ()


class TestSchemaFromTheLiveFolder:
    """The schema claim asks the folder the daemon runs from (Session 502).

    Driven at real stand-in scripts under ``tmp_path`` rather than a
    patched ``subprocess.run``, so the exit status, the two streams and
    the executable bit all reach the reader the way the live folder's
    ``check-migrations.sh`` delivers them.
    """

    @staticmethod
    def _folder(root: Path, body: str, mode: int = 0o755) -> Path:
        script = root / SCHEMA_SCRIPT
        script.parent.mkdir(parents=True)
        script.write_text(f"#!/usr/bin/env bash\n{body}\n", encoding="utf-8")
        script.chmod(mode)
        return root

    @staticmethod
    def _unit(folder: Path | str) -> UnitState:
        return UnitState(True, "active", 1000.0, "4242", working_directory=str(folder))

    WORK_MATCH = SchemaStatus("match", "022", "022", None)
    WORK_AT_021 = SchemaStatus(
        "mismatch", "022", "021", "database schema is at revision 021 but this code expects 022"
    )

    def test_a_match_reads_the_revision_off_the_script(self, tmp_path):
        folder = self._folder(tmp_path, 'echo "schema at 021 (head)"; exit 0')
        live = measure_folder_schema(folder)
        assert live == FolderSchema(folder, "match", revision="021")
        claim = check_schema(live, SchemaStatus("match", "021", "021", None))
        assert claim.verdict == "match"
        assert claim.measured == f"021, the head of {folder}"
        assert claim.detail == ()

    @pytest.mark.parametrize(("code", "verdict"), [(1, "mismatch"), (2, "unknown")])
    def test_a_fault_carries_the_script_s_own_sentence(self, tmp_path, code, verdict):
        folder = self._folder(tmp_path, f'echo "{verdict}: the reason" >&2; exit {code}')
        live = measure_folder_schema(folder)
        assert live.verdict == verdict
        assert live.problem == f"{verdict}: the reason"
        assert live.revision is None

    def test_an_exit_status_outside_the_three_is_unknown(self, tmp_path):
        folder = self._folder(tmp_path, "exit 7")
        live = measure_folder_schema(folder)
        assert live.verdict == "unknown"
        assert "exited 7, none of the three" in live.problem

    @pytest.mark.parametrize("mode", [None, 0o644])
    def test_a_script_that_cannot_run_is_unknown(self, tmp_path, mode):
        """Missing, and present but not executable: nothing looked."""
        folder = tmp_path if mode is None else self._folder(tmp_path, "exit 0", mode)
        live = measure_folder_schema(folder)
        assert live.verdict == "unknown"
        assert live.problem.startswith("cannot run")

    def test_a_script_that_hangs_is_unknown(self, tmp_path):
        folder = self._folder(tmp_path, "exec sleep 5")
        live = measure_folder_schema(folder, timeout=0.2)
        assert live.verdict == "unknown"
        assert "did not answer within 0.2 s" in live.problem

    @pytest.mark.parametrize("folder", ["", "relative/path"])
    def test_a_unit_naming_no_absolute_folder_runs_nothing(self, folder):
        """Falling back to the work folder would be the defect this fixes."""
        with patch("sysadmin.ops_claims.subprocess.run") as run:
            live = measure_live_schema(self._unit(folder))
        run.assert_not_called()
        assert live.verdict == "unknown" and live.folder is None
        assert "WorkingDirectory" in live.problem

    def test_the_unit_s_folder_is_the_one_asked(self, tmp_path):
        folder = self._folder(tmp_path / "live", 'echo "schema at 021 (head)"')
        assert measure_live_schema(self._unit(folder)).folder == folder

    def test_a_branch_migration_applied_before_its_merge_is_a_mismatch(self, tmp_path):
        """The original defect: the work folder matched, so the claim read green.

        The live folder's script exits 1 because the database is at the
        branch's ``022`` and the live head is ``021``; the daemon's next
        restart would meet the guard.  Falsified by restoring the old
        call, ``check_schema(status.verdict, ...)``, which reads ``match``.
        """
        live = FolderSchema(tmp_path / "live", "mismatch", problem="mismatch: at 022, expects 021")
        claim = check_schema(live, self.WORK_MATCH)
        assert claim.verdict == "mismatch"
        assert claim.note == "mismatch: at 022, expects 021"
        detail = _schema_work_folder_detail(live, self.WORK_MATCH, tmp_path / "work")
        assert claim.detail == detail
        assert "applied ahead of its merge" in detail[0]
        assert "sysadmin-assistant-live.service" in detail[0]

    def test_a_work_folder_behind_the_database_does_not_owe_a_restart(self, tmp_path):
        live = FolderSchema(tmp_path / "live", "match", revision="021")
        claim = check_schema(live, self.WORK_AT_021)
        assert claim.verdict == "match"
        assert "a commit here is blocked" in claim.detail[0]
        assert "restart is not affected" in claim.detail[0]

    def test_the_work_folder_says_nothing_when_the_daemon_runs_it(self, tmp_path):
        live = FolderSchema(tmp_path, "mismatch", problem="x")
        assert _schema_work_folder_detail(live, self.WORK_MATCH, tmp_path) == ()

    def test_agreeing_folders_say_nothing(self, tmp_path):
        live = FolderSchema(tmp_path / "live", "match", revision="022")
        assert _schema_work_folder_detail(live, self.WORK_MATCH, tmp_path / "work") == ()

    def test_check_all_asks_the_unit_s_folder(self, tmp_path):
        """The wiring: ``check_all`` hands the unit to the schema claim."""
        folder = self._folder(
            tmp_path / "live", 'echo "mismatch: from the live folder" >&2; exit 1'
        )
        with (
            patch("sysadmin.ops_claims.measure_unit", return_value=self._unit(folder)),
            patch("sysadmin.ops_claims.schema_status", return_value=self.WORK_MATCH),
        ):
            claims = {claim.key: claim for claim in check_all(Path("/nonexistent/STATUS.md"))}
        assert claims["schema"].verdict == "mismatch"
        assert claims["schema"].note == "mismatch: from the live folder"


def _tree(root, modules: dict[str, str]):
    """Write a synthetic ``sysadmin`` package and return its root."""
    package = root / PACKAGE
    for name, body in modules.items():
        path = package / f"{name.replace('.', '/')}.py"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
    return package


class TestTheGraphIsWalkedNotTraced:
    """Which modules the population is drawn from, at a synthetic tree.

    Driven here rather than only against the real package because the two
    rules are opposites and a real tree can only witness them together:
    an implementation that returned *everything* satisfies the lazy-edge
    test, and one keyed on module scope satisfies the exclusion test.
    Each rule needs the specimen the other one would pass.
    """

    LAZY = {
        "main": "from sysadmin.held import thing\n",
        "held": "def review():\n    from sysadmin.lazy import Client\n\n    return Client\n",
        "lazy": "Client = object\n",
        "tool": "def main():\n    return 0\n",
    }

    def test_a_function_level_import_is_an_edge(self, tmp_path):
        """The handoff's stated blocker, and the reason this is an AST walk.

        ``sysadmin/core/llm_client.py`` is imported inside three review
        functions and nowhere at module scope.  A population measured by
        importing ``create_app()`` never executes those bodies and so
        drops it — which is what made the previous sitting conclude the
        measurement had to come from a running daemon over a new surface.
        It does not: the statement is in the tree either way.
        """
        root = _tree(tmp_path, self.LAZY)
        reached, problem = daemon_modules(root)
        assert problem == ""
        assert root / "lazy.py" in reached

    def test_a_module_nothing_imports_is_dropped(self, tmp_path):
        root = _tree(tmp_path, self.LAZY)
        reached, problem = daemon_modules(root)
        assert problem == ""
        assert root / "tool.py" not in reached
        assert reached == {root / "main.py", root / "held.py", root / "lazy.py"}

    def test_an_unparseable_reachable_module_is_a_problem(self, tmp_path):
        root = _tree(tmp_path, {**self.LAZY, "held": "def review( :\n"})
        reached, problem = daemon_modules(root)
        assert reached == frozenset()
        assert "SyntaxError" in problem

    def test_an_unparseable_module_outside_the_graph_is_not(self, tmp_path):
        """A broken console script cannot make the daemon's claim unknown."""
        root = _tree(tmp_path, {**self.LAZY, "tool": "def main( :\n"})
        reached, problem = daemon_modules(root)
        assert problem == ""
        assert root / "tool.py" not in reached

    def test_a_missing_root_is_a_problem(self, tmp_path):
        root = _tree(tmp_path, {"tool": "x = 1\n"})
        reached, problem = daemon_modules(root)
        assert reached == frozenset()
        assert DAEMON_ROOT_MODULE in problem

    def test_a_relative_import_is_an_edge(self, tmp_path):
        """Empty population under ``sysadmin/`` today, kept anyway.

        Zero relative imports exist here (measured 2026-09-06), so this
        rule is unreachable through the real package — which is exactly
        why it is pinned at a synthetic one.  The failure mode of getting
        it wrong is a *narrower* graph, and a narrower graph reports no
        restart owed: silent, and in the one direction rule 4 must not
        fail in.
        """
        root = _tree(
            tmp_path,
            {"main": "from .sibling import thing\n", "sibling": "thing = 1\n"},
        )
        reached, problem = daemon_modules(root)
        assert problem == ""
        assert root / "sibling.py" in reached

    def test_a_package_init_above_an_imported_module_is_an_edge(self, tmp_path):
        """Importing ``a.b.c`` runs ``a/b/__init__.py`` first, so it is ours.

        Written after the mutation drive rather than before it: dropping
        the ancestor clause loses six ``__init__.py`` files from the real
        package, none of them named by any statement in it.  One level of
        ancestry reaches all eleven of this package's inits *today*, which
        is a coincidence of which modules are imported directly — so the
        specimen is two levels deep, where one level is not enough.
        """
        root = _tree(
            tmp_path,
            {
                "main": "from sysadmin.deep.inner.leaf import thing\n",
                "deep.__init__": "",
                "deep.inner.__init__": "",
                "deep.inner.leaf": "thing = 1\n",
            },
        )
        reached, problem = daemon_modules(root)
        assert problem == ""
        assert root / "deep" / "__init__.py" in reached
        assert root / "deep" / "inner" / "__init__.py" in reached

    def test_a_stray_module_in_pycache_is_never_named(self, tmp_path):
        """It is written *by* the run, so counting it ages every daemon.

        Pinned at ``sweep_sources`` rather than at ``daemon_modules``,
        because the first version of this test passed against the filter
        deliberately removed: a file under ``__pycache__`` carries a
        dotted name nothing imports, so it is already excluded by being
        unreachable and witnessed the filter not at all.  The side where
        the filter is load-bearing is the *unserved* sweep, which has no
        reachability to hide behind — an unfiltered one would put a
        build artefact in the claim's detail as the newest thing on disk.
        """
        root = _tree(tmp_path, self.LAZY)
        stray = root / "__pycache__" / "stray.py"
        stray.parent.mkdir(parents=True, exist_ok=True)
        stray.write_text("x = 1\n")
        os.utime(stray, (2_000_000_000, 2_000_000_000))

        sweep = sweep_sources(root)
        assert sweep.problem == ""
        assert sweep.served is not None and sweep.served[0] != stray
        assert sweep.unserved is None or sweep.unserved[0] != stray


class TestTheGraphAgainstTheRealPackage:
    """The live half — the rules above, at the tree that has the defect."""

    def test_the_lazily_imported_client_is_in_the_population(self):
        reached, problem = daemon_modules()
        assert problem == ""
        assert REPO_ROOT / "sysadmin" / "core" / "llm_client.py" in reached

    def test_the_console_script_that_held_the_red_is_not(self):
        """``snag_claims.py`` — 70 commits, and the file the claim was red for."""
        reached, problem = daemon_modules()
        assert problem == ""
        assert REPO_ROOT / "sysadmin" / "snag_claims.py" not in reached

    def test_every_module_outside_the_graph_is_a_script_or_alembic_s(self):
        """The exclusion is *derived*, never a hand-written list of six.

        A list would be a second statement of which modules are the
        daemon's, free to disagree with the walk that decides it —
        ``SNAG-DB-003``'s shape.  The claim instead is a property: a
        module this daemon cannot reach is one some other process runs,
        and the console scripts are declared in ``pyproject.toml``.
        ``metadata.py`` is the one that is nobody's entry point —
        ``alembic/env.py`` imports it — and is named because it is the
        exception rather than because it is expected.
        """
        import tomllib

        manifest = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text())
        scripts = {
            target.split(":")[0]
            for target in manifest["project"]["scripts"].values()
            if target.startswith(f"{PACKAGE}.")
        }
        allowed = {
            REPO_ROOT / f"{module.replace('.', '/')}.py" for module in scripts
        } | {REPO_ROOT / PACKAGE / "metadata.py"}

        reached, problem = daemon_modules()
        assert problem == ""
        everything = {
            path
            for path in (REPO_ROOT / PACKAGE).rglob("*.py")
            if "__pycache__" not in path.parts
        }
        outside = everything - reached
        assert outside, "the walk reached everything — it is not narrowing at all"
        assert outside <= allowed, sorted(str(p) for p in outside - allowed)

    def test_no_import_is_dynamic_so_the_walk_is_complete(self):
        """The guard that outlives the fix.

        The walk sees every ``import`` statement and nothing else.  That
        is a *complete* account of the daemon's graph only while no
        module reaches for one by name — measured 2026-09-06, zero do.
        The day one does, the population narrows silently and the claim
        starts reporting no restart owed for a module the daemon holds,
        which is the direction rule 4 exists to fail away from.
        """
        machinery = ("importlib", "__import__", "import_module", "pkgutil")
        offenders = [
            f"{path.relative_to(REPO_ROOT)}:{node.lineno}"
            for path in (REPO_ROOT / PACKAGE).rglob("*.py")
            if "__pycache__" not in path.parts
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
            if isinstance(node, ast.Name | ast.Attribute)
            and getattr(node, "id", getattr(node, "attr", "")) in machinery
        ]
        assert offenders == [], offenders


class TestNewestSource:
    def test_an_empty_population_has_no_newest(self, tmp_path):
        """What makes ``SourceSweep.unserved is None`` mean anything.

        Every module being the daemon's is the ordinary state of a
        package with no console scripts in it, and the claim reads that
        as "nothing outside the graph to mention" rather than as a fault.
        An epoch of zero here would name a file that does not exist.
        """
        assert newest_source(()) is None

    def test_the_newest_wins_whatever_the_order(self, tmp_path):
        older, newer = tmp_path / "a.py", tmp_path / "b.py"
        older.write_text("")
        newer.write_text("")
        os.utime(older, (1_000, 1_000))
        os.utime(newer, (2_000, 2_000))
        for population in ([older, newer], [newer, older]):
            assert newest_source(population) == (newer, 2_000.0)


class TestTheCacheFilterIsStated:
    """The clause a behavioural test cannot reach.

    ``abandoned_runs``' treatment.  Driving the mutation is what found
    it: removing the ``__pycache__`` filter from :func:`daemon_modules`
    left all 128 tests green, because a file there is named after no
    import and reachability excludes it whatever the filter says.  The
    copy in :func:`sweep_sources` *is* observable and is pinned by
    behaviour one class down; this one is pinned by being written,
    because its job is to keep the pair symmetric so nobody deletes the
    half that matters.
    """

    def test_both_sweeps_skip_it(self):
        source = (REPO_ROOT / "sysadmin" / "ops_claims.py").read_text()
        tree = ast.parse(source)
        sweeps = {
            node.name: node
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef)
            and node.name in {"daemon_modules", "sweep_sources"}
        }
        assert set(sweeps) == {"daemon_modules", "sweep_sources"}
        for name, node in sweeps.items():
            body = ast.get_source_segment(source, node) or ""
            assert '"__pycache__" not in path.parts' in body, name


class TestTheSweepPartitions:
    def test_the_two_sides_are_disjoint_and_cover_the_package(self, tmp_path):
        root = _tree(tmp_path, TestTheGraphIsWalkedNotTraced.LAZY)
        (root / "tool.py").touch()  # the newest file, and outside the graph
        sweep = sweep_sources(root)
        assert sweep.problem == ""
        assert sweep.served is not None and sweep.unserved is not None
        assert sweep.unserved[0] == root / "tool.py"
        assert sweep.served[0] != root / "tool.py"

    def test_a_problem_carries_no_population(self, tmp_path):
        root = _tree(tmp_path, {"tool": "x = 1\n"})
        sweep = sweep_sources(root)
        assert sweep.problem
        assert sweep.served is None and sweep.unserved is None

class TestMeasurement:
    def test_systemctl_reports_a_nonexistent_unit_as_not_loaded(self):
        """Driven against the real ``systemctl``, not a stub.

        The whole point of the ``LoadState`` gate is what the binary does
        rather than what a fixture says it does, and a stub written by the
        same hand as the gate would agree with it by construction.
        """
        state = measure_unit("definitely-not-a-unit-8f2a.service")
        assert state.loaded is False
        assert state.entered_at is None
        assert state.problem

    def test_the_working_directory_is_read_off_the_unit(self):
        shown = (
            "LoadState=loaded\nActiveState=active\nActiveEnterTimestamp=@1000\n"
            "MainPID=4242\nWorkingDirectory=/srv/live\n"
        )
        with patch("sysadmin.ops_claims.subprocess.run") as run:
            run.return_value = subprocess.CompletedProcess(
                args=[], returncode=0, stdout=shown, stderr=""
            )
            state = measure_unit()
        assert "WorkingDirectory" in run.call_args.args[0]
        assert state.working_directory == "/srv/live"
        assert state.entered_at == 1000.0

    def test_the_route_count_excludes_fastapi_s_own_routes(self):
        """``/openapi.json``, ``/docs``, ``/docs/oauth2-redirect``, ``/redoc``.

        Falsified by ``len(app.routes)``, which is four higher and would
        report the Quick Status table stale on the first sitting anybody
        ran this.
        """
        from sysadmin.main import create_app

        count, problem = measure_routes()
        app = create_app()
        assert problem == ""
        assert count == len([r for r in app.routes if isinstance(r, APIRoute)])
        assert count is not None and count < len(app.routes)


def _verdict(verdict):
    """A Claim carrying nothing but a verdict, for the ranking tests."""
    return Claim("k", "K", "state", None, None, verdict)


class TestOverall:
    def test_a_false_claim_outranks_a_check_that_did_not_run(self):
        """Not ``max()`` over the exit map, which would invert these.

        ``unknown`` is 2 and ``mismatch`` is 1, so the obvious ``max``
        would report a check that failed to run as more urgent than a
        claim measured false.  Falsified by writing it: the second
        assertion returns ``"unknown"``.
        """
        assert overall([_verdict("match"), _verdict("unknown")]) == "unknown"
        assert overall([_verdict("unknown"), _verdict("mismatch")]) == "mismatch"
        assert overall([_verdict("match")]) == "match"

    def test_the_exit_map_is_the_schema_check_s(self):
        """One vocabulary for both checks, imported rather than restated."""
        assert EXIT_STATUS == {"match": 0, "mismatch": 1, "unknown": 2}


class TestAgainstTheRealDocument:
    """The live half.  These are what fire the day the block is reworded."""

    @pytest.mark.premise
    def test_every_pattern_finds_its_claim_in_the_real_status_file(self):
        """A check whose subject silently disappears is no check at all.

        This is the one assertion that cannot be satisfied by editing this
        file: it reads ``docs/roadmap/STATUS.md`` as it stands.  If it
        fails, either the block moved or a sentence was rewritten, and the
        answer is to re-anchor the pattern — not to delete the claim.

        **The premise for this class, and it is about the document rather
        than the box** (`SNAG-TEST-007`, 2026-09-05).  ``assert region is
        not None`` is ordered first so a failure names the missing block;
        everything after it is a dict comprehension over
        :data:`CLAIM_PATTERNS`, which is empty — and therefore green —
        for a region nothing could be read out of.

        The file reaches the box too: :func:`check_all` runs the state
        checks, which dial 8500 and query the live ``alerts`` table, and
        that is the property ``tests/test_live_drive_premises.py`` now
        keys on.  No premise is owed for *that* half and the reason is
        worth stating rather than leaving as silence — nothing here
        believes a negative about the box.  ``test_the_state_checks_run
        _even_with_no_document`` asserts the ``schema`` verdict is one of
        the three the vocabulary admits and that the document-shaped
        claims all read ``unknown``; ``test_main_exits_through_the_shared
        _map`` asserts the exit code is in the map.  Both hold whether or
        not 8500 answered, deliberately, because ``unknown`` is what this
        module returns for every way of not-knowing — the premise is
        enforced in the producer, which is :data:`PRE_CONVENTION`'s
        argument for ``test_snag_claims.py`` arriving one module over.
        """
        region, problem = load_region()
        assert region is not None, problem
        unreadable = {
            key: read_claim(region, key)[1]
            for key in CLAIM_PATTERNS
            if read_claim(region, key)[0] is None
        }
        assert not unreadable, f"STATUS.md no longer states: {unreadable}"

    def test_the_documented_restart_parses_as_a_time(self):
        region, _ = load_region()
        assert region is not None
        stamp, _ = read_claim(region, "daemon_start")
        assert stamp is not None
        datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S")

    def test_the_state_checks_run_even_with_no_document(self):
        """A missing document is a reason to know less about the document.

        It is never a reason to stop asking whether the box is behind its
        checkout, which is the half that costs an outage.
        """
        claims = check_all(Path("/nonexistent/STATUS.md"))
        by_key = {claim.key: claim for claim in claims}
        assert by_key["schema"].verdict in {"match", "mismatch", "unknown"}
        assert by_key["schema"].kind == "state"
        assert all(claim.verdict == "unknown" for claim in claims if claim.kind == "claim")

    def test_main_exits_through_the_shared_map(self, capsys):
        code = main(["--status-file", str(STATUS_PATH)])
        printed = capsys.readouterr().out
        assert code in EXIT_STATUS.values()
        assert printed.splitlines()


class TestTheWrapperNeverEdits:
    """Rule 6 — it reports, the sitting edits.

    ``tests/test_schema_guard.py`` asserts the word ``upgrade`` appears in
    no executable line of ``check-migrations.sh``, for the same reason: the
    only place a future edit would put the forbidden behaviour is the
    script, and an assertion about prose would not catch it.
    """

    SCRIPT = REPO_ROOT / "scripts" / "check-ops-claims.sh"

    def test_it_exists_and_is_executable(self):
        import os

        assert self.SCRIPT.is_file()
        assert os.access(self.SCRIPT, os.X_OK)

    def test_no_executable_line_writes_to_a_document(self):
        lines = [
            line
            for line in self.SCRIPT.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        body = "\n".join(lines)
        assert "sed -i" not in body
        assert "STATUS.md" not in body
        assert ">>" not in body

    def test_pyproject_declares_the_console_script(self):
        pyproject = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        assert 'sysadmin-check-claims = "sysadmin.ops_claims:main"' in pyproject


@pytest.mark.parametrize("key", sorted(CLAIM_PATTERNS))
def test_each_pattern_requires_the_emphasis(key):
    """The bold is load-bearing.

    It is what separates the figure this file has just measured from the
    history the same sentence carries — "**46 routes** … 44 before Session
    27".  A pattern without it reads both.
    """
    assert "\\*\\*" in CLAIM_PATTERNS[key]


class TestProseWraps:
    """A paragraph reflow must not retire a claim.

    Found by using it: the first rewrite of the block under this check put
    ``holds **2**`` and ``unresolved`` on two lines *with a blockquote
    marker between them*, and the claim came back unreadable — correct by
    rule 2 and useless, because ``unknown`` for a reason no reader would
    guess is how a check goes quiet.  Falsified by removing the
    :func:`flatten` call: the first assertion below is the shape that
    actually occurred, and it fails.
    """

    def test_a_claim_split_across_two_lines_is_still_read(self):
        wrapped = "> `alerts` holds **2**\n> unresolved rows in total."
        assert read_claim(wrapped, "alerts") == ("2", "")

    def test_the_same_holds_for_the_other_prose_claims(self):
        assert read_claim("> head\n> **013**", "migration_head") == ("013", "")
        assert read_claim("> restarted\n> at **2026-08-24 21:46:11**", "daemon_start")[0] == (
            "2026-08-24 21:46:11"
        )

    def test_the_captured_timestamp_never_contains_a_newline(self):
        """``\\s+`` inside the value would swallow the wrap into the claim.

        The comparison is against ``ActiveEnterTimestamp`` rendered as a
        wall clock, so a value with a newline in it can only ever
        mismatch — a false ``no`` where the document is fine.
        """
        stamp, _ = read_claim("restarted at **2026-08-24 21:46:11**", "daemon_start")
        assert stamp is not None and "\n" not in stamp


# ---------------------------------------------------------------------------
# SNAG-ESTATE-011 — the convention
# ---------------------------------------------------------------------------


class TestMarkers:
    """A marker names a check and never a value — rule 7.

    That distinction is the whole design.  ``<!-- routes=46 -->`` beside a
    sentence is a second statement of one fact that can agree with the box
    while the prose disagrees, and nothing notices; ``<!--check:routes-->``
    states no fact at all, so there is nothing for it to drift from.
    """

    def test_a_marker_wrapped_onto_its_own_quoted_line_is_still_read(self):
        """Falsified by matching against the region rather than :func:`flatten`.

        The same failure :class:`TestProseWraps` pins one level down: a
        paragraph reflow must not be able to retire a claim, and it would
        be perverse for the mechanism that makes claims explicit to be the
        one thing a reflow can switch off.
        """
        wrapped = "> `alerts` holds **2** unresolved rows\n> <!--check:alerts-->"
        assert [marker.key for marker in read_markers(wrapped)] == ["alerts"]

    def test_the_argument_is_carried_and_is_empty_for_a_plain_marker(self):
        markers = read_markers(
            "<!--check:expires 2026-08-25T03:32 the estate row--> <!--check:alerts-->"
        )
        assert [(m.key, m.argument) for m in markers] == [
            ("expires", "2026-08-25T03:32 the estate row"),
            ("alerts", ""),
        ]

    def test_the_known_names_are_derived_not_written_beside_the_patterns(self):
        """``max_priority_for`` against ``PRIORITY_MAP``'s rule.

        Falsified by hand-writing :data:`CHECK_KEYS`: adding a pattern
        without adding its name would then make the new figure
        unmarkable, and the report would tell a sitting to add a marker
        it goes on to reject.
        """
        assert CHECK_KEYS == frozenset(CLAIM_PATTERNS) | KEYLESS_CHECKS
        assert "routes" in CHECK_KEYS and "expires" in CHECK_KEYS


class TestAQuotedMarkerIsAQuotation:
    """``SNAG-DOCS-005`` — a marker between backticks states nothing.

    The convention's syntax is also something a document has to be able to
    *write about*, and the block that explains it is the block this module
    reads.  Before the fix the two were indistinguishable, and the failure
    was quiet in both directions: a quoted key nothing implements was
    reported as a broken marker, and a quoted key that *is* implemented
    silenced the ``unclaimed`` finding beside a sentence claiming nothing.
    The block paid for it in prose — *"One thing this block deliberately
    does not do: quote a marker"* — so the entry's empty population was an
    avoidance rather than a measurement.

    The founding case is the sibling's, not a hypothesis:
    :mod:`sysadmin.snag_claims` shipped the same shape without the guard
    and its first live run reported two checks nobody implements,
    ``helth`` and ``routes``, both "named by" an entry that only quotes
    them.
    """

    QUOTED = "> The `<!--check:helth-->` marker names a check and states no value."
    DOUBLED = "> Session 76 wrote that ``the `<!--check:helth-->` marker`` names a check."

    def test_a_quoted_marker_is_not_read_as_one(self):
        assert read_markers(self.QUOTED) == []

    def test_the_doubled_fence_is_where_the_naive_pattern_leaks(self):
        """The reason :data:`CODE_SPAN_RE` closes on a run of its own length.

        Markdown writes a span containing a span with a doubled fence, and
        ``snag_list.md`` carries exactly this sentence.  Falsified against
        ``` `[^`]+` ``` — which passes the test above and fails this one,
        closing at the *inner* backtick and leaving the marker bare.  Driven
        the same way one function over, where
        ``sysadmin-check-snags`` reports the naive pattern a narrowing of
        ``SNAG-DOCS-005`` rather than a closure.
        """
        assert read_markers(self.DOUBLED) == []
        naive = re.compile(r"`[^`]+`")
        assert MARKER_RE.search(naive.sub(" ", self.DOUBLED)) is not None

    def test_a_real_marker_beside_a_quoted_one_is_still_read(self):
        """The fix must remove the quotation and nothing else.

        A code span the marker does not sit inside is ordinary prose
        furniture — every claim in the real block wears one — so a pattern
        that ate to the next backtick would retire the live markers while
        closing the entry.
        """
        region = "> `alerts` holds **2** rows <!--check:alerts-->\n> unlike `<!--check:helth-->`"
        assert [marker.key for marker in read_markers(region)] == ["alerts"]

    def test_quoting_an_implemented_key_no_longer_silences_its_finding(self):
        """The second direction, and the control is what makes it evidence.

        A finding's absence says nothing until its presence has been
        observed, so the same region is read twice — once stating the
        figure with nothing quoted, once with the marker quoted beside it.
        """
        stated = "> The application serves **7 routes**."
        control = check_markers(stated, read_markers(stated))
        assert "unclaimed:routes" in {finding.key for finding in control}

        quoted = stated + " The `<!--check:routes-->` marker names a check."
        findings = {finding.key for finding in check_markers(quoted, read_markers(quoted))}
        assert "unclaimed:routes" in findings
        assert "marker:routes" not in findings

    def test_quoting_a_key_nobody_implements_invents_no_finding(self):
        region = "> Session 76's `<!--check:helth-->` fired from both sides."
        # may-not-turn: a quoted marker naming a check nobody implements must invent no finding
        # at all, so an empty list is the assertion rather than a thin population
        assert [finding.key for finding in check_markers(region, read_markers(region))] == []

    def test_the_sibling_s_copy_and_this_one_agree_shape_for_shape(self):
        """Import where you can, pin where you cannot.

        :func:`sysadmin.snag_claims.strip_code_spans` is a copy rather than
        an import — two composition roots must not couple to share a
        regex, and a snag-list parse must not move because the dashboard's
        reader was edited.  What replaces the import is this: the two are
        pinned on *behaviour*, over every shape this box's documents
        actually write, rather than on a pattern string.  It is the pin
        that outlives ``SNAG-DOCS-005``'s check, which was retired with
        the entry the day both sides were fixed.

        Falsified by pointing :data:`CODE_SPAN_RE` at ``` `[^`]+` ```,
        which parts company from the sibling on the doubled fence — the
        divergence that would otherwise let one module close the entry
        while the other still leaks.
        """
        shapes = (
            self.QUOTED,
            self.DOUBLED,
            "``a fence holding a `span` inside it``",
            "a `span`, a `second span` and prose between them",
            "an unpaired ` backtick and a <!--check:alerts--> after it",
            "a span across\na line break: `one\ntwo`",
            "no span at all",
        )
        for shape in shapes:
            assert CODE_SPAN_RE.sub(" ", shape) == strip_code_spans(shape), shape
        assert any(CODE_SPAN_RE.sub(" ", shape) != shape for shape in shapes)


class TestTheConventionsTwoFailures:
    BLOCK = (
        "> `alerts` holds **2** unresolved rows <!--check:alerts-->\n"
        "> and **46 routes** exist.\n"
    )

    def test_a_marker_naming_a_check_nobody_implements_is_reported(self):
        """Falsified by ignoring an unknown name.

        A typo, a rename or a deleted check all end the same way: the
        sentence looks verified and is not, which is worse than prose —
        prose never claimed to have been checked.
        """
        findings = check_markers(self.BLOCK, [Marker("helth", "", "")])
        assert [claim.key for claim in findings][0] == "marker:helth"
        assert findings[0].verdict == "unknown"
        assert "nothing implements 'helth'" in findings[0].note

    def test_a_figure_no_line_claims_is_reported(self):
        """The enforcement point SNAG-ESTATE-008 asked for and could not have."""
        findings = check_markers(self.BLOCK, read_markers(self.BLOCK))
        keys = [claim.key for claim in findings]
        assert "unclaimed:routes" in keys
        assert "unclaimed:alerts" not in keys, "the marker on that line claims it"

    def test_a_figure_the_block_does_not_state_is_not_reported_as_unclaimed(self):
        """Absence of a claim is not an unclaimed claim.

        Falsified by iterating :data:`CLAIM_PATTERNS` without testing the
        prose: every block would then owe a marker for every check,
        including ones about sentences it does not contain.
        """
        findings = check_markers(self.BLOCK, read_markers(self.BLOCK))
        assert "unclaimed:daemon_start" not in [claim.key for claim in findings]

    def test_the_marker_is_additive_and_cannot_switch_a_check_off(self):
        """Rule 7's second half, and the one that keeps rule 2 true.

        ``**46 routes**`` carries no marker in :attr:`BLOCK`, and the
        routes claim is still compared — so deleting a marker can never
        be a way to retire a check, only a way to be told about it.
        """
        claims = {claim.key: claim for claim in check_all(Path("/nonexistent"))}
        assert "routes" in claims
        assert claims["routes"].kind == "claim"

    def test_convention_findings_carry_no_sides_to_compare(self):
        """Rule 3's third kind: the remedy is a marker, not a reword or a restart."""
        finding = check_markers(self.BLOCK, [Marker("nope", "", "")])[0]
        assert finding.kind == "convention"
        assert finding.documented is None and finding.measured is None


class TestExpiry:
    """A prediction is timed, not measured — rules 8 and 9.

    The instance that opened SNAG-ESTATE-011: "the row clears at 03:32
    with nothing done", written at 00:30 and true of nothing yet.  Every
    fixture here carries an offset since SNAG-ESTATE-013: the marker that
    opened *that* entry did not, and named an instant an hour before the
    thing it predicted.
    """

    #: The prose is a local wall clock, so the block and the marker agree
    #: only when the marker's offset is this box's.  ``+01:00`` rather
    #: than a rendered ``datetime.now()``: a fixture whose zone follows
    #: the process cannot demonstrate the disagreement these tests are
    #: about, and a naive fixture is what the module now refuses.
    BLOCK = (
        "> the estate row clears at 03:32 with nothing done "
        "<!--check:expires 2026-08-25T03:32+01:00 estate scan row-->"
    )
    #: Read out of the block rather than hand-built.  Since
    #: ``SNAG-DOCS-008`` a marker carries the sentence it stands in, and
    #: a hand-built marker paired with a separate block is exactly the
    #: region/marker mismatch that field exists to make unrepresentable —
    #: these tests used to do it four times.
    MARKER = read_markers(BLOCK)[0]
    BST = timezone(timedelta(hours=1))

    def _marker(self, argument: str) -> Marker:
        """A marker standing in the block's sentence, carrying ``argument``.

        The convention findings — no instant, unparseable instant — return
        before the pin, so the sentence cannot reach them.  It is the
        block's own anyway, so that a test which later *did* come to
        depend on it would be depending on something real rather than on
        an empty string chosen because nothing read it.
        """
        return Marker("expires", argument, self.MARKER.sentence)

    def _at(self, hour: int, minute: int) -> datetime:
        """A clock in the marker's own zone, so the arithmetic is readable."""
        return datetime(2026, 8, 25, hour, minute, tzinfo=self.BST)

    def test_before_its_moment_the_prediction_stands(self):
        claim = check_expiry(self.MARKER, self._at(0, 30))
        assert claim.verdict == "match"
        assert "to run" in (claim.measured or "")
        assert claim.subject.endswith("estate scan row")

    def test_after_its_moment_it_is_unknown_rather_than_false(self):
        """Falsified by returning ``mismatch``.

        A passed boundary does not make the sentence wrong — the
        prediction may well have come true.  What nobody did is look, and
        rule 2 reserves ``unknown`` for exactly that.
        """
        claim = check_expiry(self.MARKER, self._at(6, 32))
        assert claim.verdict == "unknown"
        assert "nobody re-measured it" in claim.note

    def test_the_instant_is_pinned_to_the_prose_rather_than_trusted(self):
        """Rule 9.  Falsified by skipping the pin.

        The instant is the single fact this document states twice — the
        marker needs a date the prose has no room for — so it is handled
        the way ``syslog_priority`` is handled against ``PRIORITY_MAP``:
        pinned by a check, not asserted on each side.
        """
        drifted = (
            "> the estate row clears at 04:15 with nothing done "
            "<!--check:expires 2026-08-25T03:32+01:00 estate scan row-->"
        )
        claim = check_expiry(read_markers(drifted)[0], self._at(0, 30))
        assert claim.verdict == "unknown"
        assert "03:32" in claim.note and "does not" in claim.note

    def test_the_pin_does_not_read_the_markers_own_copy_of_the_instant(self):
        """Found by running it, not by a fixture — and the fixture was green.

        The first implementation searched the flattened region, which
        contains the marker, so ``03:32`` matched the marker's own text
        and the pin passed whatever the sentence said.  A pin that
        searches text containing the thing it is pinning is the check
        agreeing with itself by construction.  Falsified by dropping the
        ``MARKER_RE.sub`` in :func:`_sentence_at`, which is where that
        stripping moved when the pin narrowed (``SNAG-DOCS-008``); the
        test above shares this fixture now and is falsified by skipping
        the pin instead, so the two remain two mutations rather than one.
        """
        only_in_the_marker = (
            "> the estate row clears at 04:15 with nothing done "
            "<!--check:expires 2026-08-25T03:32+01:00 estate scan row-->"
        )
        claim = check_expiry(read_markers(only_in_the_marker)[0], self._at(0, 30))
        assert claim.verdict == "unknown"
        assert "the sentence it stands in does not" in claim.note

    def test_a_marker_with_no_instant_is_a_convention_finding(self):
        claim = check_expiry(self._marker(""), self._at(0, 30))
        assert claim.kind == "convention"
        assert "carries no instant" in claim.note

    def test_the_example_it_offers_is_one_the_module_would_accept(self):
        """The remedy in a convention finding must not be a third format.

        A message suggesting a shape ``EXPIRY_FORMAT`` rejects is a
        remedy that fails when followed, which is worse than none — the
        author has then written the marker twice and been refused twice.
        Falsified by rendering the example with ``EXPIRY_NAIVE_FORMAT``.
        """
        claim = check_expiry(self._marker(""), self._at(0, 30))
        offered = re.search(r"<!--check:expires (\S+)", claim.note)
        assert offered, claim.note
        assert datetime.strptime(offered.group(1), EXPIRY_FORMAT).tzinfo is not None

    def test_an_unparseable_instant_names_the_form_it_wanted(self):
        claim = check_expiry(self._marker("tomorrow-ish"), self._at(0, 30))
        assert claim.kind == "convention"
        assert "tomorrow-ish" in claim.note

    def test_two_predictions_are_two_claims(self):
        """The family's members are declared by the document, not by this module."""
        block = (
            "> one clears at 03:32 <!--check:expires 2026-08-25T03:32+01:00 estate row-->\n"
            "> another leaves the window at 14:11 "
            "<!--check:expires 2026-08-25T14:11+01:00 log rows-->"
        )
        markers = [m for m in read_markers(block) if m.key == "expires"]
        claims = [check_expiry(m, self._at(0, 30)) for m in markers]
        assert [claim.key for claim in claims] == [
            "expires:2026-08-25T03:32+01:00",
            "expires:2026-08-25T14:11+01:00",
        ]
        assert all(claim.verdict == "match" for claim in claims)


#: Where STATUS.md's opening block went on 2026-10-19 (Session 387).  The
#: live block is rewritten in place since then, so it no longer collects
#: the clocks and superseded restarts the drives below need; this is the
#: same prose, frozen, so it cannot age out either.
ARCHIVED_BLOCK = REPO_ROOT / "docs" / "roadmap" / "archive" / "status_opening_block_2026-10-19.md"


def with_history(region: str) -> str:
    """The archived block's prose ahead of the live ``region``.

    Flattened before its markers are blanked, because a marker wrapped
    across two blockquote lines only matches :data:`MARKER_RE` once the
    ``>`` is gone.  Blanked because they are inert where they stand: the
    checker reads STATUS.md alone, and a copy would be a second statement
    of a live marker.
    """
    history = MARKER_RE.sub(" ", flatten(ARCHIVED_BLOCK.read_text()))
    return f"{history}\n{region}"


class TestThePinIsNarrowedToOneSentence:
    """SNAG-DOCS-008 — rule 9's pin reads the marker's sentence, not the block.

    Rule 9 always said searching the whole printed region was "the weaker
    half", and rule 10 declined to narrow it on the grounds that the two
    narrowings *"fail in different directions — a pin that cannot find its
    instant is ``unknown`` and loud, where a membership test that finds a
    title anywhere is ``match`` and silent"*.  That is true of one of the
    pin's two directions.  A pin that finds its instant in an **unrelated**
    sentence is ``match`` and silent, which is rule 10's own defect with a
    five-character needle drawn from 1440 values.

    Measured on 2026-09-04 rather than supposed: the printed region states
    **86** distinct wall clocks, **28** of them more than once, and it grew
    from 38.5 kB to 188 kB in the preceding eight days — the same
    append-only curve rule 10 closed on.
    """

    #: The founding SNAG-ESTATE-013 fault: a UTC-stamped instant copied off
    #: an estate surface into a sentence written in BST.  05:45 is the disk
    #: review slot on this box, so ``04:45+00:00`` is exactly what such a
    #: surface publishes for it — which is why the local rendering collides
    #: with eleven unrelated mentions of the schedule.
    COPIED = "2026-09-05T04:45+00:00"

    def _claim(
        self, block: str, now: datetime | None = None, argument: str | None = None
    ) -> Claim:
        """The claim for one prediction, selected by what it is about.

        **Selected rather than taken first, since 2026-09-04.**  This read
        ``next(m for m in read_markers(block) if m.key == "expires")``, and
        "the first prediction in the block" was "the one this test planted"
        only because the real document carried none — the family shipped
        untriggered on 2026-08-24 and gained its first live member the day
        this was repaired.  So the live drive below silently began measuring
        *that* marker instead of its own, which is a guard broken by the
        document doing the thing the guard exists to encourage:
        ``SNAG-LOG-004``'s ordering, a fix that widens what a reader can see
        being a regression surface for whatever reads it.

        The count is asserted rather than the first match taken, because an
        ambiguous selector is the defect being removed and picking one of
        two is how it stayed quiet.
        """
        markers = [m for m in read_markers(block) if m.key == "expires"]
        if argument is not None:
            markers = [m for m in markers if m.argument.endswith(argument)]
        assert len(markers) == 1, (
            f"{len(markers)} expires marker(s) match {argument!r} — the selector "
            "no longer names one prediction"
        )
        return check_expiry(markers[0], now or datetime(2026, 9, 1, tzinfo=UTC))

    def test_a_clock_in_another_sentence_does_not_pin_the_marker(self):
        """Falsified by pinning against the whole region: the claim passes.

        The two sentences are the smallest specimen of the shape rule 9
        admitted and rule 10 left standing — the block states the clock,
        for a different reason, somewhere the marker is not.
        """
        block = (
            "> **The estate row clears at 03:32, which is the boundary.** "
            "Nothing further is owed."
            "<!--check:expires 2026-09-05T03:32+01:00 the estate row-->"
        )
        claim = self._claim(block)
        assert claim.verdict == "unknown"
        assert "the sentence it stands in does not" in claim.note
        assert "SNAG-DOCS-008" in claim.note

    def test_the_same_clock_in_the_markers_own_sentence_still_pins(self):
        """The narrowing must not cost the correct case.

        Falsified by returning ``None`` from :func:`_sentence_at`: this
        goes ``unknown`` and the endpoint reports every prediction unpinned.
        """
        block = (
            "> **The estate row clears at 03:32 with nothing done.**"
            "<!--check:expires 2026-09-05T03:32+01:00 the estate row-->"
        )
        assert self._claim(block).verdict == "match"

    def test_the_live_region_no_longer_swallows_the_zone_fault(self):
        """The drive that settled the entry, against the real document.

        Wide, this returns ``match``: the marker renders 05:45 locally and
        the block says 05:45 eleven times for reasons that have nothing to
        do with the prediction, so ``SNAG-ESTATE-013``'s founding fault is
        reported as a healthy claim.  Narrow, the sentence says 04:45 and
        the check reaches that entry's own diagnostic.

        Falsified by pinning against the whole region.  Driven at the real
        188 kB block rather than a fixture, because the fixture cannot
        *have* the property under test — an unrelated sentence naming the
        clock is what accumulates, and no fixture accumulates.  That block
        is archived now, so it is read through :func:`with_history`.
        """
        region, problem = load_region()
        assert region, problem
        region = with_history(region)
        planted = region + (
            "\n> **The disk review row clears at 04:45 with nothing done.**"
            f"<!--check:expires {self.COPIED} the disk review row-->\n"
        )
        assert "05:45" in region, "the collision this test turns on has aged out"
        claim = self._claim(planted, argument="the disk review row")
        assert claim.verdict == "unknown"
        assert "different clocks" in claim.note

    def test_two_predictions_are_each_pinned_to_their_own_sentence(self):
        """The family ``claim_sentence`` cannot serve — the reason for the field.

        ``expires`` is the one check whose members the *document* declares,
        so two predictions are two markers with one key, which is the shape
        :func:`claim_sentence` refuses outright.  Falsified by routing the
        pin through it: both claims become ``unknown`` naming the refusal
        rather than the clock.
        """
        block = (
            "> **One clears at 03:32.**"
            "<!--check:expires 2026-09-05T03:32+01:00 the estate row--> "
            "**Another leaves the window at 14:11.**"
            "<!--check:expires 2026-09-05T14:11+01:00 the log rows-->"
        )
        markers = [m for m in read_markers(block) if m.key == "expires"]
        claims = [check_expiry(m, datetime(2026, 9, 1, tzinfo=UTC)) for m in markers]
        assert [c.verdict for c in claims] == ["match", "match"]
        assert "03:32" in markers[0].sentence and "14:11" not in markers[0].sentence
        assert "14:11" in markers[1].sentence and "03:32" not in markers[1].sentence

    def test_the_key_lookup_still_refuses_a_key_stated_twice(self):
        """The refusal that is *right* for every other check, kept intact.

        Narrowing rule 9 must not reach :func:`claim_sentence` and soften
        it: a membership claim named twice has two candidate sentences and
        taking the first reports agreement with whichever was written
        first.  Falsified by resolving the ambiguity there instead of here.
        """
        block = (
            "> **One clears at 03:32.**"
            "<!--check:expires 2026-09-05T03:32+01:00 a--> "
            "**Another at 14:11.**<!--check:expires 2026-09-05T14:11+01:00 b-->"
        )
        sentence, problem = claim_sentence(block, "expires")
        assert sentence is None
        assert "names the check twice" in problem

    def test_the_two_narrowings_share_one_locator(self):
        """Two implementations of "where does this sentence begin" is drift.

        :func:`claim_sentence` is now a key lookup over :func:`read_markers`,
        so the sentence a membership claim is read from and the sentence a
        prediction is pinned against are the same string by construction.
        Falsified by giving either its own scan.
        """
        region, problem = load_region()
        assert region, problem
        looked_up, why = claim_sentence(region, "open_titles")
        assert looked_up, why
        carried = next(m for m in read_markers(region) if m.key == "open_titles")
        assert carried.sentence == looked_up
        assert len(looked_up) < len(flatten(region)) / 100


    def test_a_marker_written_flush_against_the_full_stop_closes_its_sentence(self):
        """Two silent widenings, found by writing the fixture the note asks for.

        The new note tells an author to move the marker into the sentence
        naming the clock, and the obvious way to do that is to write it
        straight after the full stop.  :data:`SENTENCE_END_RE` wants
        whitespace or the end of the region after a terminator and a
        marker is neither, so the terminator went unseen and the sentence
        ran *backwards* through the preceding paragraph — the pin getting
        wider, arriving through the fix for the pin being too wide.
        :func:`_unmarked` is that half.

        Blanking the marker then moved the anchor past the terminator, so
        the sentence became the **next** one, which here is empty and pins
        nothing.  :func:`_anchor` is that half: a marker belongs to the
        sentence it closes.  Falsified by dropping either.
        """
        block = (
            "> **The row was already gone.** "
            "**The estate row clears at 03:32 with nothing done.**"
            "<!--check:expires 2026-09-05T03:32+01:00 the estate row-->"
        )
        marker = read_markers(block)[0]
        assert marker.sentence.startswith("**The estate row clears")
        assert "already gone" not in marker.sentence
        assert self._claim(block).verdict == "match"

    def test_the_anchor_skips_a_marker_that_precedes_it(self):
        """Whitespace is skipped on the unmarked string, not the prose.

        Two markers closing one sentence is the live document's own shape
        — ``deploy`` and ``daemon_start`` sit side by side — so the second
        must anchor past the first rather than landing inside a blank.
        Falsified by taking the probe on ``prose`` instead of ``unmarked``.
        """
        block = (
            "> **The estate row clears at 03:32 with nothing done.**"
            "<!--check:alerts--> <!--check:expires 2026-09-05T03:32+01:00 row-->"
        )
        assert {m.sentence for m in read_markers(block)} == {
            "**The estate row clears at 03:32 with nothing done.**"
        }
        assert self._claim(block).verdict == "match"


class TestTheLiveBlockCarriesAPrediction:
    """Rules 8 and 9, driven at the marker the document actually carries.

    Every other guarantee in this file is driven at a **planted** marker.
    The family shipped on 2026-08-24 and had no live member until
    2026-09-04, so the whole of it — the pin, the offset refusal, the
    timing — was pinned against blocks these tests wrote themselves,
    which is the strongest evidence available and is not the same as an
    observation.  ``SNAG-ESTATE-002``'s position exactly, one module
    over.

    **The verdict is deliberately not asserted against the wall clock.**
    A test reading ``match`` off ``datetime.now()`` turns red the morning
    the boundary passes, which is a red suite with nothing wrong — the
    calendar writing a verdict, which is the reading this repository has
    refused four times in ``snag_claims``.  So ``now`` is taken from the
    marker's **own** instant and moved a minute either side: what is
    guaranteed is that the shipped marker is well-formed and pins its
    clock in its own sentence, at any date, and the verdict a human reads
    stays the checker's to report at both ends of a sitting.
    """

    MINUTE = timedelta(minutes=1)

    def _markers(self) -> list[Marker]:
        region = printed_region(STATUS_PATH.read_text())
        assert region is not None, "the Quick Status heading moved"
        return [m for m in read_markers(region) if m.key == "expires"]

    def test_the_block_states_at_least_one_prediction(self):
        """The anti-vacuity premise, and it is the whole point of the class.

        Without it every assertion below is satisfied by a document
        carrying no prediction at all, and the class reports health over
        the untriggered family it exists to end.
        """
        assert self._markers(), (
            "docs/roadmap/STATUS.md carries no <!--check:expires ...--> marker — "
            "the family is untriggered again and every guarantee here is vacuous"
        )

    def test_every_prediction_carries_an_offset(self):
        """Falsified by writing the instant naive: the claim is a convention finding.

        ``SNAG-ESTATE-013``'s founding fault is a stamp copied off a
        UTC-publishing surface with the offset dropped on the way in, and
        it is invisible in the verdict — a naive marker is *recognised*,
        so what it produces is a ``convention`` claim rather than a
        parse error.
        """
        for marker in self._markers():
            instant = marker.argument.split(None, 1)[0]
            moment = datetime.strptime(instant, EXPIRY_FORMAT)
            assert moment.tzinfo is not None
            assert check_expiry(marker, moment - self.MINUTE).kind == "claim"

    def test_every_prediction_pins_its_clock_in_its_own_sentence(self):
        """Rule 9 at the real document — falsified by moving the marker.

        Driven a minute *before* each marker's own moment, so a passing
        boundary can never redden it: at that clock a pinned prediction
        is ``match`` and an unpinned one is ``unknown`` carrying the
        remedy.  The two are distinguishable by verdict alone, which is
        why nothing here reads the note.
        """
        for marker in self._markers():
            moment = datetime.strptime(marker.argument.split(None, 1)[0], EXPIRY_FORMAT)
            claim = check_expiry(marker, moment - self.MINUTE)
            assert claim.verdict == "match", claim.note
            assert "to run" in (claim.measured or "")

    def test_each_prediction_goes_unknown_once_its_moment_passes(self):
        """The timing half, at the shipped marker rather than a planted one.

        This is what the block buys: after the boundary the claim stops
        agreeing, so *nobody went back* is loud at the next preflight
        instead of being indistinguishable from a prediction that came
        true.
        """
        for marker in self._markers():
            moment = datetime.strptime(marker.argument.split(None, 1)[0], EXPIRY_FORMAT)
            claim = check_expiry(marker, moment + self.MINUTE)
            assert claim.verdict == "unknown"
            assert "nobody re-measured it" in (claim.note or "")


class TestTheClockStandsAlone:
    """SNAG-DOCS-032 — inside its own sentence, the pin is a bounded clock.

    :class:`TestTheBlockIsItsOwnRegressionTest` holds that no clock stated in
    *another* sentence pins a marker. This holds the other half: a token in
    the marker's own sentence that merely *contains* ``HH:MM`` does not.
    Both specimens are the region's own: the GPU's PCI address
    ``0000:03:00.0`` and a seconds-bearing time, each holding ``03:00``.

    Instants are local by construction and mid-January, so the needle is
    exactly the clock written whatever ``TZ`` the runner has.
    """

    MINUTE = timedelta(minutes=1)

    @staticmethod
    def _instant(hour: int, minute: int) -> datetime:
        return datetime(2027, 1, 15, hour, minute).astimezone()

    def _claim(self, sentence: str, moment: datetime) -> Claim:
        block = (
            f"> **{sentence}**"
            f"<!--check:expires {moment.isoformat(timespec='minutes')} the row-->"
        )
        (marker,) = (m for m in read_markers(block) if m.key == "expires")
        return check_expiry(marker, moment - self.MINUTE)

    @pytest.mark.parametrize(
        "sentence",
        [
            "The reset of amdgpu 0000:03:00.0 clears the row at 04:10.",
            "The scan logged 15:03:00 and the row clears at 04:10.",
            "The row clears at 04:10, after the 103:00 hours of uptime.",
            "The row clears at 04:10, and 03:001 is a build tag.",
        ],
        ids=["pci-address", "seconds-bearing", "digit-before", "digit-after"],
    )
    def test_a_clock_shaped_piece_of_a_longer_token_does_not_pin(self, sentence):
        """Falsified by ``clock in prose``: every one of these is ``match``."""
        claim = self._claim(sentence, self._instant(3, 0))
        assert claim.verdict == "unknown", claim.measured
        assert "the sentence it stands in does not" in (claim.note or "")

    @pytest.mark.parametrize(
        "sentence",
        [
            "The row clears at 03:00.",
            "The row clears at 03:00:00 exactly.",
            "The window runs 02:30–03:00 and the row clears with it.",
            "The row clears at `03:00`.",
            "03:00 is when the row clears.",
        ],
        ids=["full-stop", "to-the-second", "end-of-range", "code-span", "sentence-start"],
    )
    def test_a_clock_standing_alone_still_pins(self, sentence):
        """The bound must not cost the correct case, including a time to the second."""
        assert self._claim(sentence, self._instant(3, 0)).verdict == "match"

    def test_the_zone_diagnostic_is_bounded_too(self):
        """A bus address must not be read as the marker's clock in another zone.

        The marker names 03:00 at ``+05:00``, which this box renders as
        some other hour, and the sentence's only ``03:00`` is inside the
        PCI address. Unbounded, the note blames a zone copy
        (SNAG-ESTATE-013) that never happened; bounded, it is the ordinary
        unpinned note.
        """
        moment = datetime(2027, 1, 15, 3, 0, tzinfo=timezone(timedelta(hours=5)))
        if moment.astimezone().strftime("%H:%M") == "03:00":
            pytest.skip("this runner's zone is +05:00, so the two clocks coincide")
        claim = self._claim("The reset of amdgpu 0000:03:00.0 clears the row.", moment)
        assert claim.verdict == "unknown"
        assert "SNAG-ESTATE-013" not in (claim.note or "")
        assert "SNAG-DOCS-008" in (claim.note or "")

    def test_the_helper_is_what_the_check_asks(self):
        """The two specimens the entry named, at the helper directly."""
        assert not states_clock("amdgpu 0000:03:00.0", "03:00")
        assert not states_clock("at 15:03:00", "03:00")
        assert states_clock("at 15:03:00", "15:03")


class TestTheBlockIsItsOwnRegressionTest:
    """Rule 9's narrowing, driven at every clock the real block already states.

    Session 172 wrote the first live prediction and put its own needle,
    ``03:00``, into the region five more times, one of them inside the PCI
    address ``0000:03:00.0``. The pin was unaffected because it reads one
    sentence, but nothing asserted that it *stays* unaffected: a block that
    states a clock for one reason must not be able to pin a prediction
    about something else. That was the task left open under Session 172.

    **The population is the region's own needles, not a planted
    collision.** :class:`TestThePinIsNarrowedToOneSentence` drives one
    clock, ``05:45``, and fails as "aged out" the day that string leaves the
    block. The region was append-only, so its set of ``HH:MM`` substrings
    only grew: measured 2026-09-29 at **214** valid clocks in 535 kB, from
    86 in 188 kB on 2026-09-04. A drive over all of them gets harder to
    pass as the block accretes, which is the direction the hazard grows in.

    **Needles are read with overlapping matches, off the unveiled prose.**
    The pin searches :attr:`Marker.sentence`, which keeps code spans, so a
    clock inside backticks pins exactly as one in prose does. A
    non-overlapping scan of ``0000:03:00.0`` finds ``00:03`` and misses
    ``03:00``, which is the very specimen that opened this class.
    """

    MINUTE = timedelta(minutes=1)

    #: What a clock is replaced with when it is taken out of a sentence.
    #: No digit, so it cannot itself become a needle.
    NO_CLOCK = "the stated hour"

    @staticmethod
    def _needles(prose: str) -> set[str]:
        """Every substring of ``prose`` that some local instant renders to."""
        found = {m.group(1) for m in re.finditer(r"(?=(\d{2}:\d{2}))", prose)}
        return {n for n in found if int(n[:2]) < 24 and int(n[3:]) < 60}

    @staticmethod
    def _instant(clock: str) -> datetime:
        """An aware instant whose local rendering is ``clock``.

        Mid-January so no zone the suite runs in is mid-transition, and
        local by construction so the pin looks for exactly ``clock``
        whatever ``TZ`` the runner has.
        """
        hour, minute = (int(part) for part in clock.split(":"))
        return datetime(2027, 1, 15, hour, minute).astimezone()

    def test_the_region_states_clocks_to_collide_with(self):
        """The anti-vacuity premise, and it refuses because it cannot age out.

        Read with the archived block ahead of the live one: the live block
        is rewritten in place since 2026-10-19 and states only a few clocks,
        so the population is the history it held when it was append-only.
        Fewer than the 86 clocks of 2026-09-04 means the archive or the
        region is being read wrongly, and the drive below would pass over a
        population that no longer represents the block.
        """
        region, problem = load_region()
        assert region, problem
        assert len(self._needles(flatten(with_history(region)))) >= 86, (
            "the archived and live blocks state fewer clocks than the block did on "
            "2026-09-04 — one of them is being read wrongly"
        )

    def test_no_clock_the_block_states_pins_a_prediction_in_another_sentence(self):
        """Falsified by pinning against the whole region, or one sentence wider.

        One marker per needle, each closing a sentence that names no clock
        and written flush against its full stop, the style the unpinned note
        recommends. The clock is stated **in the sentence either side**, so
        besides every distant statement the block already makes, each marker
        has the nearest possible "elsewhere": the purge sentence an author
        writes just before the prediction. A pin that reaches one sentence
        back, or that loses the terminator a flush marker hides and runs on
        into the next, is caught here as well as the whole-region pin.

        Each is judged a minute before its own moment, where a pinned
        prediction is ``match`` and an unpinned one ``unknown``, so a passing
        boundary cannot redden this. The markers are read in one pass because
        :func:`read_markers` over half a megabyte is the cost, not the loop.
        """
        region, problem = load_region()
        assert region, problem
        region = with_history(region)
        needles = sorted(self._needles(flatten(region)))
        planted = region + "".join(
            f"\n> The purge before prediction {i} runs at {clock}. "
            f"**Planted prediction {i} names no hour.**"
            f"<!--check:expires {self._instant(clock).isoformat(timespec='minutes')}"
            f" planted-{i}--> The purge after it runs at {clock} too."
            for i, clock in enumerate(needles)
        )
        markers = {
            m.argument.rsplit(None, 1)[-1]: m
            for m in read_markers(planted)
            if m.key == "expires" and m.argument.rsplit(None, 1)[-1].startswith("planted-")
        }
        assert len(markers) == len(needles), "a planted marker was not read back"
        pinned = [
            clock
            for i, clock in enumerate(needles)
            if check_expiry(markers[f"planted-{i}"], self._instant(clock) - self.MINUTE).verdict
            != "unknown"
        ]
        assert not pinned, (
            f"{len(pinned)} of {len(needles)} clocks the block states elsewhere pinned "
            f"a prediction whose sentence does not name them: {pinned[:10]}"
        )

    def test_each_live_prediction_is_pinned_by_its_own_sentence_alone(self):
        """The shipped markers, with the clock taken out of their sentence only.

        Every other copy of the clock stays where the block put it, so this
        asks the question the open task asked about the real document: with
        the sentence silent, do the block's other statements of that clock
        hold the prediction up? Falsified by pinning against the whole
        region. A marker whose clock the block states nowhere else cannot
        tell the two pins apart and is left out, and if that leaves none the
        test skips and says so rather than passing over an empty set.  The
        archived block is the "elsewhere" since 2026-10-19, read through
        :func:`with_history`, because the live block no longer accumulates.
        """
        region, problem = load_region()
        assert region, problem
        prose = flatten(with_history(region))
        live = [m for m in read_markers(region) if m.key == "expires"]
        exercised = 0
        for marker in live:
            moment = datetime.strptime(marker.argument.split(None, 1)[0], EXPIRY_FORMAT)
            clock = moment.astimezone().strftime("%H:%M")
            closes = [
                m.start()
                for m in MARKER_RE.finditer(prose)
                if m.group(2).strip() == marker.argument
            ]
            assert len(closes) == 1, f"{marker.argument!r} is not stated once in the prose"
            assert states_clock(marker.sentence, clock), (
                f"{marker.argument!r} is unpinned before anything is taken out, which "
                "TestTheLiveBlockCarriesAPrediction reports; off Europe/London it is the "
                "runner's zone, and ci.yml sets TZ for that reason"
            )
            start = prose.rfind(marker.sentence.split(clock, 1)[0], 0, closes[0])
            assert start >= 0, f"the sentence {marker.argument!r} closes is not before it"
            span = prose[start : closes[0]]
            silenced = prose[:start] + span.replace(clock, self.NO_CLOCK) + prose[closes[0] :]
            if clock not in MARKER_RE.sub(" ", silenced):  # stated nowhere else
                continue
            exercised += 1
            doctored = [m for m in read_markers(silenced) if m.argument == marker.argument]
            assert len(doctored) == 1, f"{marker.argument!r} was not read back once"
            assert clock not in doctored[0].sentence, "the clock was not taken out"
            claim = check_expiry(doctored[0], moment - self.MINUTE)
            assert claim.verdict == "unknown", (
                f"{clock} is stated elsewhere in the block and pinned {marker.argument!r} "
                "with its own sentence silent"
            )
            assert "the sentence it stands in does not" in claim.note
        if not exercised:
            pytest.skip(
                f"none of the {len(live)} live prediction(s) has a clock the block also "
                "states elsewhere, so the real document cannot tell the narrow pin from "
                "the wide one today; the all-needles drive above still can"
            )


class TestTheInstantCarriesItsZone:
    """SNAG-ESTATE-013 — a zoneless instant is refused, not read as local.

    The entry's specimen is a *copy*: the estate publishes
    ``started_at: "2026-08-25T03:32:17.538288+00:00"``, a human took the
    wall clock out of it, and the marker then named 03:32 **BST** — an
    hour before the thing it predicted, and four hours *after* it west of
    Greenwich.  The magnitude is the reader's offset and the sign is the
    reader's hemisphere; what neither of them changes is that the marker
    had no zone for the check to disagree with.

    These tests are the durable half of ``check_expiry_naive_instant``,
    which retired with the entry it measured.  The registry rule is that
    a check names an open entry; the *detector* outlives it as a test,
    which is what Session 112 did with ``TestNoTriggerDiscardsItsTask``.
    """

    #: The stamp the entry quotes, verbatim.  Both forms below are
    #: rendered from this one value, so the naive marker and the aware
    #: one cannot come to name two different instants the way two typed
    #: literals would — the retired check's rule, kept.
    PRODUCER = "2026-08-25T03:32:17.538288+00:00"

    def _drive(self, instant: str, now: datetime, clocks=("03:32", "04:32")) -> Claim:
        """The real reader and the real timer, given a marker text.

        ``read_markers`` rather than a hand-built :class:`Marker`: the
        argument is the part of the convention this is about, and
        ``MARKER_RE``'s group stops at ``>``, so that ``+00:00`` survives
        it is a fact about the reader worth driving rather than assuming.

        **The prose names every clock the instant could render as**, so
        rule 9's pin is satisfied in advance and what is measured here is
        the parse.  Otherwise a correctly-parsed instant comes back
        ``unknown`` for the pin's reason and these tests report the wrong
        limb moved — which is what the first draft did at
        ``America/New_York``, where 03:32 UTC is the previous evening.
        """
        stated = ", ".join(clocks)
        region = (
            f"> the estate row clears at {stated} with nothing done "
            f"<!--check:expires {instant} estate scan row-->"
        )
        marker = next(m for m in read_markers(region) if m.key == "expires")
        return check_expiry(marker, now)

    def test_the_producer_stamp_is_the_entrys_own(self):
        """The specimen is quoted, never invented — the defect is a copy."""
        snags = (REPO_ROOT / "docs/roadmap/snag_list.md").read_text(encoding="utf-8")
        assert self.PRODUCER in snags

    def test_a_zoneless_instant_is_refused_and_names_both_readings(self):
        """Falsified by keeping ``EXPIRY_FORMAT`` naive: the drive parses.

        ``convention`` rather than a timed claim is the whole of it —
        ``Claim.measured`` is what separates a mis-timed prediction from
        a rejected marker, because both print ``??``.
        """
        producer = datetime.fromisoformat(self.PRODUCER)
        claim = self._drive(producer.strftime(EXPIRY_NAIVE_FORMAT), producer)
        assert claim.kind == "convention" and claim.measured is None
        assert "carries no offset" in claim.note

    def test_the_producers_own_form_parses(self):
        """The half that makes the refusal usable rather than a wall.

        An author copying the estate's ``started_at`` and cutting it at
        the minute writes exactly this, so a fix that refused the naive
        form and did not accept the offset-bearing one would leave the
        family with no writable shape at all.
        """
        producer = datetime.fromisoformat(self.PRODUCER)
        claim = self._drive(producer.isoformat(timespec="minutes"), producer)
        assert claim.kind == "claim" and claim.measured is not None

    def test_utc_may_be_written_as_z(self):
        """``Z`` is what a JSON surface is as likely to publish as ``+00:00``."""
        claim = self._drive("2026-08-25T03:32Z", datetime.fromisoformat(self.PRODUCER))
        assert claim.kind == "claim" and claim.measured is not None

    def test_an_epoch_is_refused_though_since_timestamp_renders_one(self):
        """The deliberate departure from ``journal.since_timestamp``.

        Both refuse the same ambiguity; only one of them has a human
        reader who must pin the instant against the sentence beside it
        (rule 9).  An epoch is unambiguous and unreadable, so it is
        refused *here* and correct *there* — a difference of reader, not
        of instant.  Falsified by teaching the parse ``@<epoch>``.
        """
        moment = datetime.fromisoformat(self.PRODUCER)
        claim = self._drive(f"@{int(moment.timestamp())}", moment)
        assert claim.kind == "convention" and claim.measured is None

    def test_a_sentence_in_the_markers_zone_rather_than_the_boxs_is_named_as_such(self):
        """Rule 9 doing more than spelling — the entry's own block, exactly.

        "the estate's stored scan of 03:32 today" beside
        ``<!--check:expires 2026-08-25T03:32…-->`` is the copy that opened
        the entry: both halves say 03:32 and both are an hour from the
        moment predicted.  Naive, the two agree and the pin passes.  With
        an offset they visibly disagree, and the note says which of them
        is in which clock rather than reporting a drifted figure.

        Falsified by pinning against ``moment.strftime`` instead of
        ``moment.astimezone().strftime``: the marker's own rendering is
        then what is looked for, it is in the prose, and the pin passes
        exactly as it did before the fix.
        """
        with _zone("Europe/London"):
            producer = datetime.fromisoformat(self.PRODUCER)
            claim = self._drive(
                producer.isoformat(timespec="minutes"), producer, clocks=("03:32",)
            )
        assert claim.verdict == "unknown"
        assert "different clocks" in claim.note
        assert "04:32" in claim.note and "03:32" in claim.note

    @pytest.mark.parametrize(
        ("zone", "displaced"),
        [("Europe/London", True), ("America/New_York", True), ("UTC", False)],
    )
    def test_the_boundary_sits_where_the_producer_stamped_it_in_every_zone(
        self, zone, displaced
    ):
        """The entry's symptom is a displacement whose *sign* the zone picks.

        Written first as "does it expire early", which is the entry's own
        wording and holds only east of Greenwich: at ``America/New_York``
        the same naive marker named an instant four hours **after** its
        subject, so the prediction outlived what it predicted and an
        early-expiry test reported the module correct.  ``SNAG-LOG-009``'s
        *"N hours late at UTC−N"* one document over.

        So what is asserted is that the boundary now sits at the
        producer's instant in **all three** zones, including the one where
        the old reading was accidentally right.  ``displaced`` records
        which zones could have demonstrated the fault at all: at UTC the
        two readings name one moment, so this is a control rather than a
        witness and says so rather than looking like evidence.
        """
        with _zone(zone):
            producer = datetime.fromisoformat(self.PRODUCER)
            naive = producer.astimezone().strftime(EXPIRY_NAIVE_FORMAT)
            offset = producer.astimezone().utcoffset() or timedelta(0)
            assert bool(offset) is displaced, "the zone database moved under this test"

            minute = timedelta(minutes=1)
            aware = producer.isoformat(timespec="minutes")
            local = (producer.astimezone().strftime("%H:%M"),)
            before = self._drive(aware, producer - minute, clocks=local)
            after = self._drive(aware, producer + minute, clocks=local)
            assert before.verdict == "match" and after.verdict == "unknown"
            assert after.measured and "passed" in after.measured

            # And the reading that produced the displacement no longer parses,
            # in the zone where it was wrong and in the zone where it was not.
            assert self._drive(naive, producer, clocks=local).kind == "convention"


class TestTheClockItIsJudgedAgainst:
    """``now`` must be aware — SNAG-ESTATE-013, the guard's other half.

    ``since_timestamp``'s posture, arriving at a function that takes two
    instants rather than one.  The subtraction below would raise on its
    own, which is why this is a *relocation* of a failure rather than a
    new one; what it buys is that the failure lands on the caller that
    passed the naive clock instead of on the day somebody writes the
    first well-formed marker.
    """

    def test_a_naive_clock_is_refused_before_any_marker_is_read(self):
        """Falsified by dropping the guard: the empty marker returns a finding.

        Driven at a marker carrying **no instant at all**, deliberately.
        That path never reaches the subtraction, so it is the one drive
        that would sail past a guard placed at the arithmetic — which is
        the entire argument for putting it at the entry point.
        """
        with pytest.raises(TypeError, match="aware clock"):
            check_expiry(Marker("expires", "", ""), datetime(2026, 8, 25, 0, 30))

    def test_check_all_judges_predictions_against_an_aware_clock(self, tmp_path):
        """The default is aware, so the module's own caller is not the bug.

        Falsified by restoring ``datetime.now()``: every ``expires``
        claim in a real document becomes a ``TypeError``.
        """
        seen: list[datetime] = []

        def _spy(marker, now):
            seen.append(now)
            return Claim("expires:x", "s", "claim", None, None, "match", "")

        document = (
            "# Project Status Dashboard\n\n"
            "> a prediction <!--check:expires 2026-08-25T03:32+01:00 something-->\n\n"
            "## Quick Status\n"
        )
        status = tmp_path / "STATUS.md"
        status.write_text(document, encoding="utf-8")
        with patch("sysadmin.ops_claims.check_expiry", _spy):
            check_all(status)
        assert seen and all(moment.tzinfo is not None for moment in seen)


class TestOpenTitlesAreNamed:
    """The count cannot see a swap; this can.

    One row resolving as another opens holds the total still while the
    block's sentence about *which* rows are open goes silently wrong.

    ``BLOCK`` carries the marker because the real document does, and has
    since ``SNAG-ESTATE-011``.  The fixture went without one for as long
    as the check read the whole region, which is the shape recorded
    against ``UnitFinding.enabled``'s stand-ins: a fixture that omits a
    field the production artefact always carries is not a smaller
    document, it is a different one.
    """

    BLOCK = "> `Estate scan could not reach sources` is expected <!--check:open_titles-->."

    def test_a_row_the_block_never_mentions_is_named(self):
        facts = DatabaseFacts(
            11, 2, ("warning: Estate scan could not reach sources", "critical: Disk full on /")
        )
        claim = check_open_titles(self.BLOCK, "", facts)
        assert claim.verdict == "mismatch"
        assert claim.detail == ("unnamed: critical: Disk full on /",)

    def test_every_row_named_is_a_match(self):
        facts = DatabaseFacts(11, 1, ("warning: Estate scan could not reach sources",))
        assert check_open_titles(self.BLOCK, "", facts).verdict == "match"

    def test_the_severity_prefix_is_dropped_before_the_substring_test(self):
        """Falsified by matching the rendered ``severity: title`` string.

        The block quotes the title alone; requiring the severity beside it
        would make every row unnamed and the check permanently loud, which
        is how a check gets ignored.
        """
        facts = DatabaseFacts(11, 1, ("warning: Estate scan could not reach sources",))
        assert check_open_titles(self.BLOCK, "", facts).verdict == "match"

    def test_an_unreadable_database_is_unknown_not_a_clean_block(self):
        facts = DatabaseFacts(None, None, (), "the database did not answer (OperationalError)")
        claim = check_open_titles(self.BLOCK, "", facts)
        assert claim.verdict == "unknown"


class TestTheHaystackIsOneSentence:
    """``SNAG-ESTATE-016`` — rule 10.

    The substring test was right and the region it ran over was
    append-only, so a title written down once was named for ever.  These
    pin the narrowing itself; :class:`TestTheBlockThatOpenedTheEntry`
    drives it at the real document that produced the finding.
    """

    #: The entry's shape at fixture size: the marked sentence names one
    #: row, and a past sitting's account below it names the other.  Every
    #: test here is falsified by matching against ``flatten(BLOCK)``, which
    #: is what the check did before.
    BLOCK = (
        "> `alerts` holds **2** unresolved rows, `Estate scan could not reach\n"
        "> sources` and `Project Alfred next action idle`, **2** named here\n"
        "> <!--check:open_titles-->.\n"
        "> *(1 until 09:00 — `High VRAM usage on AMD Radeon RX 7900 XTX`\n"
        "> resolved, which is `check_alerts`' fall note doing its job.)*\n"
        "> Previously: the sitting spent itself on\n"
        "> `High VRAM usage on AMD Radeon RX 7900 XTX`, four sittings ago.\n"
    )

    def test_a_title_only_a_past_sitting_wrote_down_does_not_count(self):
        """The founding case, at fixture size.

        Falsified against the pre-fix rule: the title is in the region
        twice, so the whole-region test answers ``match`` and this
        answers ``mismatch``.
        """
        open_now = (
            "warning: Estate scan could not reach sources",
            "warning: Project Alfred next action idle",
            "warning: High VRAM usage on AMD Radeon RX 7900 XTX",
        )
        claim = check_open_titles(self.BLOCK, "", DatabaseFacts(11, 3, open_now))
        assert claim.verdict == "mismatch"
        assert claim.detail == ("unnamed: warning: High VRAM usage on AMD Radeon RX 7900 XTX",)
        assert "past sitting" in claim.note
        # The pre-fix reading, spelled out rather than described.
        assert "High VRAM usage on AMD Radeon RX 7900 XTX" in flatten(self.BLOCK)

    def test_the_rows_the_sentence_names_still_match(self):
        """The narrowing discriminates; it did not merely get stricter.

        Same block, same 178 kB-shaped history, a different population —
        and the verdict moves with the population rather than with the
        change.
        """
        open_now = (
            "warning: Estate scan could not reach sources",
            "warning: Project Alfred next action idle",
        )
        assert check_open_titles(self.BLOCK, "", DatabaseFacts(11, 2, open_now)).verdict == "match"

    def test_a_resolved_title_the_fall_note_names_is_not_an_offence(self):
        """The direction the docstring reserves stays reserved.

        ``check_alerts``' fall note legitimately names a row that has
        since resolved, and the parenthetical carrying it sits outside the
        marked sentence — so it neither satisfies this check nor breaks
        it.  Falsified by asserting on the sentence rather than the
        verdict: a rule that refused an unmatched *name* would fire here.
        """
        open_now = ("warning: Estate scan could not reach sources",
                    "warning: Project Alfred next action idle")
        sentence, _ = claim_sentence(self.BLOCK, "open_titles")
        assert "resolved, which is" not in sentence
        assert check_open_titles(self.BLOCK, "", DatabaseFacts(11, 2, open_now)).verdict == "match"


class TestTheMarkerDecidesWhereNotWhether:
    """Rule 10's half of rule 7 — the marker may never yield ``match``.

    A marker is additive and cannot gate a check.  Here it decides the
    haystack, so its absence is a genuine not-knowing; what rule 2 buys is
    that not-knowing is a third verdict, so ``delete the marker`` cannot
    be used to make a failing check pass.
    """

    UNMARKED = "> `alerts` holds **1** unresolved row, `Disk full on /`, **1** named here."

    def test_no_marker_is_unknown_and_names_the_remedy(self):
        claim = check_open_titles(
            self.UNMARKED, "", DatabaseFacts(11, 1, ("critical: Disk full on /",))
        )
        assert claim.verdict == "unknown"
        assert "<!--check:open_titles-->" in claim.note

    def test_deleting_the_marker_cannot_turn_a_mismatch_into_a_match(self):
        """The property, driven at both spellings of one block.

        Falsified by falling back to the whole region when no marker is
        found — which is the pre-fix behaviour and would answer ``match``
        here, since the row is named further down.
        """
        marked = (
            "> `alerts` holds **1** unresolved row, `Disk full on /`, **1** named\n"
            "> here <!--check:open_titles-->.\n"
            "> Previously: `Estate scan could not reach sources` was open too.\n"
        )
        unmarked = marked.replace(" <!--check:open_titles-->", "")
        facts = DatabaseFacts(
            11, 2,
            ("critical: Disk full on /", "warning: Estate scan could not reach sources"),
        )
        assert check_open_titles(marked, "", facts).verdict == "mismatch"
        assert check_open_titles(unmarked, "", facts).verdict == "unknown"

    def test_two_markers_are_refused_rather_than_resolved(self):
        """``read_claim``'s rule for a span instead of a value.

        The live document carries the shape today — ``migration_head`` is
        marked in two places — so this is not a hypothetical.  Falsified
        by taking the first hit, which answers ``match`` here.
        """
        block = (
            "> `alerts` holds **1** unresolved row, `Disk full on /`, **1** named\n"
            "> here <!--check:open_titles-->.\n"
            "> Later: `Estate scan could not reach sources` <!--check:open_titles-->.\n"
        )
        sentence, problem = claim_sentence(block, "open_titles")
        assert sentence is None
        assert "twice" in problem
        claim = check_open_titles(block, "", DatabaseFacts(11, 1, ("critical: Disk full on /",)))
        assert claim.verdict == "unknown"

    def test_the_real_document_still_carries_exactly_one(self):
        """The live half — this fires the day the block loses its marker.

        Which is the whole point of the verdict being ``unknown``: the
        check goes loud rather than agreeable, and this says so first.
        """
        region, problem = load_region()
        assert region, problem
        sentence, why = claim_sentence(region, "open_titles")
        assert sentence is not None, why
        assert len(sentence) < len(flatten(region)) / 100


class TestTheSentenceBoundary:
    """What may and may not end a sentence — :data:`SENTENCE_END_RE`."""

    def test_a_full_stop_inside_a_quoted_title_does_not_end_it(self):
        """Alert titles carry full stops and this is not hypothetical.

        ``sysadmin.service failed`` and ``Estate hook session-notice.sh not
        wired for Notification`` are both real titles on this box.  **The
        veil is what saves them, not the lookahead** — this test was
        written crediting the lookahead and stayed green when it was
        removed, because a quoted title is blanked before any boundary is
        looked for.  Falsified by veiling with a single space instead.
        The lookahead's own population is
        :meth:`test_a_bolded_lead_in_sentence_is_not_swallowed`.
        """
        block = (
            "> `alerts` holds **2** unresolved rows, `sysadmin.service failed` and\n"
            "> `Estate hook session-notice.sh not wired for Notification`, **2**\n"
            "> named here <!--check:open_titles-->.\n"
        )
        facts = DatabaseFacts(
            11, 2,
            ("critical: sysadmin.service failed",
             "warning: Estate hook session-notice.sh not wired for Notification"),
        )
        assert check_open_titles(block, "", facts).verdict == "match"

    def test_a_full_stop_with_a_space_inside_a_quoted_title_is_veiled(self):
        """The half the lookahead alone cannot reach.

        Falsified by veiling with a single space the way
        :func:`read_markers` does: the offsets stop indexing the original
        and the slice lands in the wrong place.
        """
        block = (
            "> `alerts` holds **1** unresolved row,\n"
            "> `Log error: sysadmin.service — Failed with result. Retrying now`,\n"
            "> **1** named here <!--check:open_titles-->.\n"
        )
        facts = DatabaseFacts(
            11, 1,
            ("warning: Log error: sysadmin.service — Failed with result. Retrying now",),
        )
        assert check_open_titles(block, "", facts).verdict == "match"

    def test_a_bolded_lead_in_sentence_is_not_swallowed(self):
        """:data:`SENTENCE_END_RE`'s trailing class, at its live shape.

        Every paragraph in this block opens with a bolded lead-in, so
        ``.**`` is how a sentence ends here **290 times** in the printed
        region.  A terminator that insists on whitespace immediately after
        the stop refuses all of them, and the marked sentence then runs
        backwards through the lead-in — rule 10's defect at one paragraph.

        Falsified against ``[.!?](?=\\s|$)``, which is what shipped first
        and which swallows the lead-in whole.
        """
        block = (
            "> **The estate wrote nothing overnight and `Disk full on /` cleared.**\n"
            "> `alerts` holds **1** unresolved row, `Project Alfred next action\n"
            "> idle`, **1** named here <!--check:open_titles-->.\n"
        )
        sentence, _ = claim_sentence(block, "open_titles")
        assert "cleared" not in sentence
        facts = DatabaseFacts(
            11, 2,
            ("critical: Disk full on /", "warning: Project Alfred next action idle"),
        )
        claim = check_open_titles(block, "", facts)
        assert claim.verdict == "mismatch"
        assert claim.detail == ("unnamed: critical: Disk full on /",)

    def test_a_decimal_figure_in_prose_does_not_end_the_sentence(self):
        """The lookahead's own population, and it is not the quoted title.

        A figure the block measures is written in **bold**, not in a code
        span — ``median uptime **1.77 h**`` is the shape — so the veil
        does not reach it and only the lookahead does.  Without one the
        sentence is cut at ``1.`` and every title after it reads unnamed,
        which is a false ``mismatch`` a sitting cannot fix by rewording.

        Falsified against ``[.!?]``, which is the pattern with no
        lookahead at all.  **The figure has to sit between the titles and
        the marker**, which the first version of this test got wrong: a
        cut ahead of the list leaves every title inside the sentence and
        the check answers ``match`` either way, so the fixture agreed with
        the mutation it was written to kill.
        """
        block = (
            "> `alerts` holds **1** unresolved row, `Project Alfred next action\n"
            "> idle`, and the daemon's median life is **1.77 h**, **1** named\n"
            "> here <!--check:open_titles-->.\n"
        )
        facts = DatabaseFacts(11, 1, ("warning: Project Alfred next action idle",))
        assert check_open_titles(block, "", facts).verdict == "match"

    def test_a_parenthetical_closes_before_the_marked_sentence(self):
        """``.)*`` is why ``)`` and ``*`` are both in the class.

        The block's fall notes are written ``*(… doing its job.)*``, and a
        note that cannot close is joined to the sentence *after* it — so
        the marked sentence would inherit every title the note names,
        which is the direction that yields ``match``.  The note is placed
        before the marked sentence deliberately: after it, the extraction
        ends at the marker's own full stop and the class decides nothing.
        The first version of this test made that mistake and passed
        against ``[.!?](?=\\s|$)``.

        Falsified against that pattern, which swallows the note.
        """
        block = (
            "> *(2 until 09:00 — `Disk full on /` cleared, the fall note doing\n"
            "> its job.)* `alerts` holds **1** unresolved row, `Project Alfred\n"
            "> next action idle`, **1** named here <!--check:open_titles-->.\n"
        )
        sentence, _ = claim_sentence(block, "open_titles")
        assert "fall note" not in sentence
        facts = DatabaseFacts(
            11, 2,
            ("critical: Disk full on /", "warning: Project Alfred next action idle"),
        )
        claim = check_open_titles(block, "", facts)
        assert claim.verdict == "mismatch"
        assert claim.detail == ("unnamed: critical: Disk full on /",)

    def test_the_previous_sentence_is_not_part_of_the_haystack(self):
        block = (
            "> The estate wrote nothing overnight and `Disk full on /` cleared.\n"
            "> `alerts` holds **1** unresolved row, `Project Alfred next action\n"
            "> idle`, **1** named here <!--check:open_titles-->.\n"
        )
        facts = DatabaseFacts(
            11, 2,
            ("critical: Disk full on /", "warning: Project Alfred next action idle"),
        )
        claim = check_open_titles(block, "", facts)
        assert claim.verdict == "mismatch"
        assert claim.detail == ("unnamed: critical: Disk full on /",)

    def test_a_block_with_no_terminator_at_all_is_the_whole_region(self):
        """The degenerate case fails toward the old behaviour, not a crash.

        A marked sentence with nothing to bound it is the whole block,
        which is exactly what the check did before rule 10 — no worse, and
        reachable only by a document nobody would write.
        """
        block = "> `Disk full on /` is open <!--check:open_titles-->"
        facts = DatabaseFacts(11, 1, ("critical: Disk full on /",))
        assert check_open_titles(block, "", facts).verdict == "match"


class TestTheSentenceIsReadTheWayMarkersAre:
    """The veil is one rule read twice — ``SNAG-DOCS-005`` and rule 10."""

    def test_a_quoted_marker_does_not_anchor_the_check(self):
        """Quoting a marker re-arms nothing, here either.

        ``read_markers`` already refuses a marker inside a code span; a
        second reader that accepted one would put the two at odds about
        which sentences the document marks.
        """
        block = "> The `<!--check:open_titles-->` marker names this check."
        sentence, problem = claim_sentence(block, "open_titles")
        assert sentence is None
        assert "no sentence carries" in problem

    def test_the_two_veilings_would_still_agree_on_the_real_document(self):
        """The fact that licensed collapsing them into one.

        :func:`read_markers` used to blank each code span with a *single*
        space, because it wanted only the set of markers; locating a
        sentence needs offsets that still index the prose, so it reads the
        length-preserving veil now (``SNAG-DOCS-008``).  That swap is
        behaviour-preserving only while the two see the same markers —
        26.5 kB of the live block is code spans — so the discarded veiling
        is driven here rather than deleted along with its call site.
        Falsified by collapsing spans to the empty string, which lets a
        marker straddling one re-form.
        """
        region, problem = load_region()
        assert region, problem
        from sysadmin.ops_claims import _veiled

        prose = flatten(region)
        discarded = CODE_SPAN_RE.sub(" ", prose)
        assert len(discarded) < len(prose), "the block carries no code spans to veil"
        seen = [(m.group(1), m.group(2).strip()) for m in MARKER_RE.finditer(discarded)]
        assert seen == [(m.key, m.argument) for m in read_markers(region)]
        assert len(_veiled(prose)) == len(prose)

    def test_a_marker_in_the_sentence_cannot_satisfy_the_check(self):
        """``prose_without_markers``' reason, one span narrower.

        An ``expires`` argument is free text naming what the prediction is
        about, so a marker sharing the sentence could put a title into it
        and have the check agree with the checker's own words.  Falsified
        by returning the slice unstripped.
        """
        block = (
            "> `alerts` holds **1** unresolved row <!--check:expires\n"
            "> 2026-09-05T03:32+01:00 the Disk full on / row clears-->, **1**\n"
            "> named here <!--check:open_titles-->.\n"
        )
        claim = check_open_titles(block, "", DatabaseFacts(11, 1, ("critical: Disk full on /",)))
        assert claim.verdict == "mismatch"


#: The commit ``SNAG-ESTATE-016`` was found at — the block hand-corrected
#: that afternoon, and the last revision in which the marked sentence named
#: a row that was not open.
SPECIMEN_COMMIT = "9a3fe30"


@pytest.fixture(scope="module")
def region():
    """``docs/roadmap/STATUS.md``'s printed region as it stood at the commit.

    Skipped when the commit does not resolve — a shallow clone or a
    rewritten history — and a **red** for every other way ``git show``
    can fail, since a gate that swallows those goes green on exactly the
    box where the pin matters.
    """
    resolved = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"{SPECIMEN_COMMIT}^{{commit}}"],
        cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )
    if resolved.returncode != 0:
        pytest.skip(f"{SPECIMEN_COMMIT} is not in this checkout — the specimen is unreadable")
    shown = subprocess.run(
        ["git", "show", f"{SPECIMEN_COMMIT}:docs/roadmap/STATUS.md"],
        cwd=REPO_ROOT, capture_output=True, text=True, check=True,
    )
    printed = printed_region(shown.stdout)
    assert printed is not None, "the specimen has no '## Quick Status' heading"
    return printed


class TestTheBlockThatOpenedTheEntry:
    """The specimen, driven at the real document rather than at its shape.

    ``SNAG-ESTATE-016`` was found because a hand-corrected block disagreed
    with a green check.  This reads ``docs/roadmap/STATUS.md`` as it stood
    at ``9a3fe30`` — 178,301 characters flattened — and asserts the two
    verdicts the entry reports: the sentence named a row that was not open
    and omitted one that was, and the check said ``match``.

    Skipped, never failed, when the commit is not in this checkout: a
    shallow clone or a rewritten history is a reason to know less about
    the specimen, and :class:`TestTheHaystackIsOneSentence` carries the
    rules regardless.  Gated on the **commit resolving**, never on
    ``git show`` working — a subprocess that fails for any other reason is
    a red, because ``importorskip``-shaped gates go green on the one box
    where the pin matters.
    """

    #: The four rows unresolved at that commit, per the entry.  The fourth
    #: is the discriminator: the sentence names ``GPU was reset — every
    #: client lost its VRAM`` instead, which had already resolved.
    OPEN_THEN = (
        "critical: High disk usage on /",
        "warning: Project ImbaBots next action idle",
        "warning: Estate port 3110 registry breach",
        "warning: High VRAM usage on AMD Radeon RX 7900 XTX",
    )
    MISSING = "High VRAM usage on AMD Radeon RX 7900 XTX"
    NAMED_INSTEAD = "GPU was reset — every client lost its VRAM"

    def test_the_specimen_is_the_one_the_entry_measured(self, region):
        """The premise, asserted before either verdict is believed.

        The entry's number is what makes the mechanism a mechanism, and a
        specimen that had drifted would let both assertions below pass for
        the wrong reason.
        """
        assert len(flatten(region)) == 178301

    def test_the_marked_sentence_named_a_row_that_was_not_open(self, region):
        sentence, problem = claim_sentence(region, "open_titles")
        assert sentence is not None, problem
        assert self.NAMED_INSTEAD in sentence
        assert self.MISSING not in sentence

    def test_the_missing_title_was_in_the_region_once_and_far_below(self, region):
        """Why the pre-fix check said ``match``, measured rather than said.

        One occurrence, in an account of a fault four sittings old — so
        the whole-region test was satisfied by history and the marked
        sentence was never consulted.
        """
        prose = flatten(region)
        assert prose.count(self.MISSING) == 1
        marker = prose.index("<!--check:open_titles-->")
        assert prose.index(self.MISSING) > marker
        # Far enough below that no sentence boundary could reach it.
        assert prose.index(self.MISSING) - marker > 5000

    def test_the_narrowed_check_refutes_the_block_the_old_one_passed(self, region):
        claim = check_open_titles(region, "", DatabaseFacts(14, 4, self.OPEN_THEN))
        assert claim.verdict == "mismatch"
        assert claim.documented == "3 named"
        assert claim.measured == "4 open"
        assert claim.detail == (f"unnamed: warning: {self.MISSING}",)

    def test_the_same_block_still_matches_the_rows_it_claimed(self, region):
        """The narrowing discriminates rather than merely refusing.

        Same 178 kB, same sentence, the population the sentence describes
        — and the verdict moves with the population.  Without this the
        test above is satisfied by any change that makes the check louder.
        """
        claimed = self.OPEN_THEN[:3] + (f"warning: {self.NAMED_INSTEAD}",)
        assert check_open_titles(region, "", DatabaseFacts(14, 4, claimed)).verdict == "match"


class TestTheConventionAgainstTheRealDocument:
    """The live half — these fire the day the block gains an unmarked figure."""

    def test_the_real_block_leaves_no_figure_unclaimed(self):
        region, problem = load_region()
        assert region is not None, problem
        findings = check_markers(region, read_markers(region))
        # may-not-turn: the live STATUS.md block leaves no figure unclaimed, which is what the
        # assert below states, so the filtered list is empty on a healthy document
        unclaimed = [claim.key for claim in findings if claim.key.startswith("unclaimed:")]
        assert not unclaimed, f"STATUS.md states these and no line claims them: {unclaimed}"

    def test_every_marker_in_the_real_block_names_a_check_that_exists(self):
        region, problem = load_region()
        assert region is not None, problem
        unknown = sorted({m.key for m in read_markers(region)} - CHECK_KEYS)
        assert not unknown, f"STATUS.md names checks nobody implements: {unknown}"

    def test_every_prediction_in_the_real_block_is_pinned_to_its_sentence(self):
        """Rule 9 against the document rather than a fixture.

        A marker whose wall clock has drifted out of the prose is the one
        way the expiry family can go quiet, so it is asserted here as well
        as in :class:`TestExpiry`.

        **The loop body ran for the first time on 2026-09-04**, the family
        having shipped untriggered on 2026-08-24 — so what this asserted
        for eleven days was that an empty ``for`` completes.  Driving it at
        the first live marker found it **half a guard**: it keyed on two
        note substrings, and every :func:`_convention` refusal writes a
        note carrying neither, so a naive instant (``SNAG-ESTATE-013``'s
        own founding shape), an unparseable one and a marker carrying no
        instant at all *all passed*.  Measured, not reasoned — all three
        driven at the real document.

        ``kind`` is what separates them, and it is deliberately not a
        verdict test: a prediction whose moment has passed earns
        ``unknown`` by rule 8, so asserting the verdict would turn this red
        on the morning a prediction came true — the calendar writing a
        failure, which is the reading this repository has refused four
        times over.  A convention finding is the third *kind* (rule 7), so
        the axis that separates a broken marker from a passed one is the
        one that carries no date in it.
        """
        region, problem = load_region()
        assert region is not None, problem
        for marker in read_markers(region):
            if marker.key != "expires":
                continue
            claim = check_expiry(marker, datetime.now().astimezone())
            assert claim.kind != "convention", f"malformed: {claim.note}"
            assert "does not" not in claim.note, f"unpinned: {marker.argument}"
            assert "different clocks" not in claim.note, f"zone drift: {marker.argument}"


class TestSupersededClaimsAreDemoted:
    """The document convention rule 2 implies, stated at last (SNAG-DOCS-019).

    :func:`read_claim` refuses a region stating one claim two ways, and
    the region is the *narrative*, which was append-only.  So every claim
    in the block carries a standing obligation on the sitting that
    rewrites it: **the sentence it supersedes must stop matching the
    pattern.**  Nothing said so — not this module, not its docstrings, not
    a test — and the obligation is invisible until it is breached, because
    a sitting that does not restart never meets it.

    Session 212 met it: it restarted the daemon, wrote the new sentence
    beside its predecessor's identically-spelled one, and
    ``check-ops-claims.sh`` answered ``unknown`` naming both moments.
    That is rule 2 working exactly as designed, reporting a drift whose
    remedy was written down nowhere.

    **The convention is honoured and has never been recorded.** Across the
    262 commits touching ``STATUS.md`` whose region parses, **162 hold
    exactly one** full-datetime restart claim, **100 hold none**, and
    **none has ever held two** — measured 2026-09-10 by replaying every
    revision of the file through :func:`printed_region`.

    **It is one obligation and not one respelling**, which is the part the
    entry got wrong and which decides how this is asserted.  The live
    region carries **ten** superseded restart records in **four** distinct
    spellings — five unbolded and time-only (``restarted at 16:24:42``),
    three unbolded with the date (``restarted at 2026-09-04 10:59:25``),
    one bolded with the ``at`` dropped (``restarted **2026-08-30
    14:29:19**``) and one with the date moved out of the bold
    (``restarted on 2026-09-10 at **18:18:57**``, Session 212's repair).
    All four share the only property that matters, so what is pinned here
    is *the claim reads one value*, never a spelling — pinning a spelling
    would make this a second statement of :data:`CLAIM_PATTERNS` and turn
    it red on a demotion that works.

    **Why a test rather than a line in a document.**  The entry named
    three candidates — a line in ``CLAUDE.md``'s session-close list, a
    clause in the pattern's own comment, and this.  The first two go stale
    in the ordinary way and neither would have caught the breach; this is
    driven by the suite the close runs, and it is red rather than one
    ``??`` in a forty-line banner.  Narrowing the pattern to the newest
    match was refused rather than deferred: a guard that silently picks a
    winner among disagreeing sentences stops reporting the drift rule 2
    exists to report — ``check_review_schedule_unread``'s defect wearing a
    regex.

    **The vacuity risk runs the other way here, and that is why the
    witnesses exist.**  ``at most one`` is satisfied by *none*, so a
    reworded sentence or a broken pattern would leave this green while the
    claim it protects had gone blind — ``ports_checked``'s rule at the
    size of an assert.  The guard therefore asserts the reader returns a
    **value**, and the two witnesses below drive it at a synthetic
    collision and at that collision repaired, so the assertion is known to
    discriminate rather than merely known to pass.

    **Five mutations were driven, and the one that decides whether this is
    a second copy of ``check-ops-claims.sh`` is the one that script
    survives.**  Taking the newest match instead of refusing — the
    narrowing this entry rejected — reddens
    :meth:`test_an_undemoted_predecessor_is_what_the_guard_refuses`
    *alone*, and the checker driven under that narrowing **beside a real
    undemoted collision in the document** reports ``ok Daemon start time``
    and exits 0: a check cannot detect a change to its own resolution
    rule, so what is asserted here is not reachable from there at all.
    Breaking the pattern so it matches nothing reddens three, which is the
    blind case an ``at most one`` spelling would have passed in silence.
    Widening the pattern to read the demotion too reddens three at today's
    document and
    :meth:`test_the_demotion_is_the_repair_and_the_claim_reads_again`
    *alone* at a document whose demotion uses one of the other three
    spellings — which is why that test is synthetic end to end: it is the
    member that still discriminates when the document holds no specimen of
    the shape it pins.
    """

    #: A second restart sentence in the spelling a restarting sitting
    #: writes, at an instant no live sentence can hold.  Synthetic on
    #: purpose: a witness spliced from today's wording goes vacuous on the
    #: edit that moves it, which is the whole failure being guarded.
    COLLIDING = "\n> Daemon restarted at **2026-01-02 03:04:05**."

    #: The same sentence demoted — the date out of the bold, which is the
    #: repair Session 212 applied.  One of the four live spellings, chosen
    #: because it is the one that keeps the whole instant in the prose.
    DEMOTED = "\n> Daemon restarted on 2026-01-02 at **03:04:05**."

    def test_no_claim_in_the_live_block_states_two_figures(self):
        """The guard.  Fires the day a sitting supersedes a claim in place.

        Every pattern-bearing claim, not only ``daemon_start`` — the
        obligation is rule 2's and belongs to all of them.  ``tests`` is
        the member that shows why this is written on *distinct values*
        rather than on match count: it states its figure twice on purpose,
        once in the Status cell and once in the Notes, and the day those
        two part company it fails here for the same reason and with the
        same remedy.
        """
        region, problem = load_region()
        assert region is not None, problem
        for key in sorted(CLAIM_PATTERNS):
            value, why = read_claim(region, key)
            assert value is not None, f"{key}: {why}"

    def test_an_undemoted_predecessor_is_what_the_guard_refuses(self):
        """The witness: the assertion above can fail, and on this input.

        The live region plus one more sentence in the spelling the block
        uses for the current restart.  Both instants are named, because a
        verdict that reported only the collision would leave the sitting
        to find the other sentence by hand.
        """
        region, problem = load_region()
        assert region is not None, problem
        value, why = read_claim(region + self.COLLIDING, "daemon_start")
        assert value is None
        assert "2 different figures" in why
        assert "2026-01-02 03:04:05" in why
        live, _ = read_claim(region, "daemon_start")
        assert live is not None and live in why

    def test_the_demotion_is_the_repair_and_the_claim_reads_again(self):
        """The same second sentence, demoted — driven at the *fix*.

        Without this the test above is satisfied by any change that makes
        the reader louder, and the convention would be pinned as *do not
        write two restart sentences* rather than as *demote the one you
        supersede*.  A control driven only at the defect cannot tell the
        two apart.
        """
        region, problem = load_region()
        assert region is not None, problem
        live, why = read_claim(region, "daemon_start")
        assert live is not None, why
        assert read_claim(region + self.DEMOTED, "daemon_start") == (live, "")

    def test_the_block_carries_superseded_restarts_the_pattern_declines(self):
        """The practice, measured against the document rather than asserted.

        A loose reading finds every restart record the narrative holds; the
        claim pattern reads one.  The gap **is** the convention, and it is
        what tells a reader of this class that the population is real
        rather than that nobody has restarted twice yet.  The loose pattern
        is deliberately not a second claim pattern: it is anchored on the
        verb and a digit alone, so every one of the four live demotion
        spellings falls inside it and none of them is pinned.  The demoted
        records are in the archived block since 2026-10-19, so the loose
        reading runs over :func:`with_history` and the claim over the live
        block alone.
        """
        region, problem = load_region()
        assert region is not None, problem
        loose = re.findall(r"restarted (?:at |on )?\*{0,2}\d{2}", flatten(with_history(region)))
        claimed = re.findall(CLAIM_PATTERNS["daemon_start"], flatten(region))
        assert len(claimed) == 1
        assert len(loose) > len(claimed), (
            "the block records exactly one restart, so this class has never "
            "observed a demotion and its population is unmeasured"
        )


def _clear_collection_cache() -> None:
    """Drop :func:`measure_tests`' per-process answer, if it has one.

    Reached for rather than required, in both callers, so that removing the
    cache is a question the two tests written about it answer — not an
    ``AttributeError`` in setup that errors the file and says nothing.
    """
    clear = getattr(measure_tests, "cache_clear", None)
    if clear is not None:
        clear()


@pytest.fixture(autouse=True)
def _uncached_collection():
    """Clear the collection cache either side of a test that stands in for it.

    :func:`measure_tests` is cached per process to keep the suite from
    paying for ~40 collections (75 s, measured).  That cache is exactly
    what makes a stand-in dangerous: one warmed by a fake ``subprocess.run``
    answers for every later caller that patched nothing, and one warmed by
    a *live* call makes a stand-in below it unobservable.  Clearing on both
    sides is what keeps these tests order-independent — and the failure it
    prevents is the per-process kind, green in one file and red under the
    whole suite.

    **It reaches for ``cache_clear`` rather than requiring it, and that is
    the fixture declining to be the guard.**  Driven as a mutation: with
    the decorator removed the strict spelling raised ``AttributeError`` in
    setup and errored all 158 tests in this file, so the statement test
    written to speak for the cache never ran — a kill so blunt it says
    nothing about what broke.  Tolerant here, the same mutation reddens
    exactly the two tests that are about the cache.
    """
    _clear_collection_cache()
    yield
    _clear_collection_cache()


class TestTheSuiteSizeClaim:
    """The Quick Status suite figure, checked at last.

    It sat **inside** the parsed region and was the only bold figure in it
    carrying no pattern, so rule 7's ``unclaimed`` finding was structurally
    blind to it: that finding enumerates :data:`CLAIM_PATTERNS`, and a
    figure with no pattern is not a figure this module can test.  It was
    wrong on 8 of the 11 sittings that measured it, and three separate
    blocks record 71, 272 and 27 tests of earlier sittings that never
    reached the cell at all.

    **The figure is what is collected and the cell says so** (owner's
    ruling 2026-09-06).  The alternative — reading the cheap figure while
    the sentence claimed *green* — is a marked claim agreeing with the box
    beside prose that disagrees, ``SNAG-ESTATE-011`` rule 1.  Greenness
    was left where it already has an owner: ``check-vacuous-guards.sh``
    runs the whole suite at the close and ``claude-postflight.sh`` raises
    an issue when it is red.  The cost axis pointed the same way and is the
    weaker argument: the close already pays for a full run and *preflight*
    runs no suite, so a passed figure costs 81.6 s exactly where nothing
    else is measuring it, against 1.9 s for the count.
    """

    def _run(self, stdout: str, returncode: int = 0):
        """A stand-in for one ``pytest --collect-only`` invocation."""
        return subprocess.CompletedProcess(args=[], returncode=returncode, stdout=stdout, stderr="")

    def test_a_clean_collection_is_the_figure(self):
        with patch("sysadmin.ops_claims.subprocess.run") as run:
            run.return_value = self._run(
                "tests/test_a.py::test_b\n\n3780 tests collected in 0.80s\n"
            )
            assert measure_tests() == (3780, "")

    def test_a_collection_error_is_refused_although_it_prints_a_count(self):
        """The founding refusal, and the shape was measured rather than assumed.

        ``pytest --collect-only`` does **not** go quiet when a test module
        will not import.  It prints ``2 tests collected, 1 error in
        0.03s`` — a *partial* count, which is a figure that looks like an
        answer and is zero-because-blind wearing one.  Taking it would
        report the suite as having shrunk to whatever collected before the
        bad import, and the remedy a reader would reach for is to edit the
        document.  ``ports_checked``'s rule at the size of a summary line.
        """
        with patch("sysadmin.ops_claims.subprocess.run") as run:
            run.return_value = self._run("2 tests collected, 1 error in 0.03s\n", returncode=2)
            count, problem = measure_tests()
        assert count is None
        assert "exited 2" in problem

    def test_a_partial_collection_that_exits_cleanly_is_refused(self):
        """The road that makes the line parse observable at all.

        **Driven as a mutation and it survived**: loosening
        :data:`COLLECTED_RE` to drop the trailing ``in`` reddened nothing,
        because the error shape it admits is already refused one line up by
        the status gate.  The two guards are multiplicative rather than
        independent — ``SNAG-AGENT-008``'s shape — and the road where only
        the regex can speak is a partial collection that exits **0**, which
        is what ``--continue-on-collection-errors`` in ``addopts`` would
        produce.  Nothing configures that today, so this is an empty
        population by construction and says so; it exists because the
        clause it pins is otherwise unreachable, and a clause nothing can
        reach is one a later sitting deletes as dead.
        """
        with patch("sysadmin.ops_claims.subprocess.run") as run:
            run.return_value = self._run("2 tests collected, 1 error in 0.03s\n")
            count, problem = measure_tests()
        assert count is None, "a partial count was taken as the suite size"
        assert "no clean" in problem

    def test_a_deselection_is_refused_and_the_line_is_what_catches_it(self):
        """The second partial-count shape, and it exits **0**.

        ``1/2 tests collected (1 deselected) in 0.00s`` is what an
        ``addopts`` carrying ``-k`` would produce, and the process exits
        cleanly — so the status gate cannot see it and the line parse is
        the only thing that can.  Driven at ``returncode=0`` deliberately:
        at a non-zero one this test would pass through the gate above and
        assert nothing about the regex it exists for.
        """
        with patch("sysadmin.ops_claims.subprocess.run") as run:
            run.return_value = self._run("1/2 tests collected (1 deselected) in 0.00s\n")
            count, problem = measure_tests()
        assert count is None
        assert "no clean" in problem

    def test_a_missing_pytest_is_unknown_and_says_which_side_failed(self):
        with patch("sysadmin.ops_claims.subprocess.run", side_effect=FileNotFoundError):
            count, problem = measure_tests()
        assert count is None
        assert "pytest could not be run (FileNotFoundError)" == problem

    def test_a_collection_that_will_not_finish_is_unknown(self):
        """The bound is why the banner cannot hang on this check."""
        with patch(
            "sysadmin.ops_claims.subprocess.run",
            side_effect=subprocess.TimeoutExpired(cmd="pytest", timeout=COLLECT_TIMEOUT_SECONDS),
        ):
            count, problem = measure_tests()
        assert count is None
        assert "TimeoutExpired" in problem

    def test_the_three_refusals_are_told_apart(self):
        """Rule 2: not-knowing is one verdict and four faults.

        A reader who is told only "unknown" re-runs the wrong thing.  The
        three roads here send them to three different places — install the
        dev extra, fix the import error, look at the ``addopts``.

        The explicit ``cache_clear`` between the three is not tidying: this
        was the first test the process-level cache broke, and it broke it
        by **passing one measurement off as three** — the set came back
        with one element.  A test that calls a cached measurement more than
        once is measuring the cache, and the fixture cannot help inside a
        single test.
        """
        problems = set()
        with patch("sysadmin.ops_claims.subprocess.run") as run:
            run.return_value = self._run("2 tests collected, 1 error in 0.03s\n", returncode=2)
            problems.add(measure_tests()[1])
            _clear_collection_cache()
            run.return_value = self._run("1/2 tests collected (1 deselected) in 0.00s\n")
            problems.add(measure_tests()[1])
        _clear_collection_cache()
        with patch("sysadmin.ops_claims.subprocess.run", side_effect=FileNotFoundError):
            problems.add(measure_tests()[1])
        assert len(problems) == 3, problems


class TestTheCollectionInvocation:
    """What the check runs, pinned — including what it must never run."""

    def _argv(self) -> list[str]:
        with patch("sysadmin.ops_claims.subprocess.run") as run:
            run.return_value = subprocess.CompletedProcess(
                args=[], returncode=0, stdout="1 test collected in 0.01s\n", stderr=""
            )
            measure_tests()
            return list(run.call_args.args[0])

    def test_it_collects_and_never_runs_the_suite(self):
        """``--collect-only`` is the whole ownership decision, as an argument.

        Without it this invocation *runs* the suite — which is the option
        the owner refused, and it would make this module a second speaker
        for a fact ``check-vacuous-guards.sh`` already asserts at the
        close.  So the flag is not a performance detail; it is where the
        second-owner refusal is enforced, and nothing else in this file
        can enforce it.
        """
        assert "--collect-only" in self._argv()

    def test_the_interpreter_is_the_one_running_this_check(self):
        """``sys.executable``, never ``uv run pytest``.

        This ships as a console script, so the interpreter executing it is
        by construction the environment the check was installed into.
        ``uv run pytest`` falls through to ``/usr/bin/pytest`` when a bare
        ``uv sync`` has pruned the ``dev`` extra, and that one fails on
        ``import estate`` — a refusal wearing a measurement's clothes.
        """
        argv = self._argv()
        assert argv[0] == sys.executable
        assert argv[1:3] == ["-m", "pytest"]

    def test_it_leaves_no_artefact_in_the_tree(self):
        """``-p no:cacheprovider``.

        A check must leave the tree as it found it —
        ``check-vacuous-guards.sh``'s posture about its own
        ``coverage.json``.  Here it does a second job: ``sweep_sources``
        reads mtimes under this checkout to name its newer modules in the
        deploy claim, so a cache directory written by one check is an
        input to another.
        """
        argv = self._argv()
        assert argv[-2:] == ["-p", "no:cacheprovider"]

    def test_it_collects_this_checkout_and_not_the_caller_s_directory(self):
        with patch("sysadmin.ops_claims.subprocess.run") as run:
            run.return_value = subprocess.CompletedProcess(
                args=[], returncode=0, stdout="1 test collected in 0.01s\n", stderr=""
            )
            measure_tests()
        assert run.call_args.kwargs["cwd"] == REPO_ROOT

    def test_the_collection_is_bounded(self):
        """The ``TimeoutExpired`` test above asserts the *handling*.

        Nothing there pins that a bound is asked for at all — a stand-in
        raising the exception raises it whether or not the real call passes
        ``timeout=``.  Driven as a mutation: deleting the argument leaves
        that test green and this one red.
        """
        with patch("sysadmin.ops_claims.subprocess.run") as run:
            run.return_value = subprocess.CompletedProcess(
                args=[], returncode=0, stdout="1 test collected in 0.01s\n", stderr=""
            )
            measure_tests()
        assert run.call_args.kwargs["timeout"] == COLLECT_TIMEOUT_SECONDS


class TestTheCollectionIsReadOncePerProcess:
    """The cache is a decision, and removing it changes no behaviour.

    That is exactly why it needs a **statement** test — ``abandoned_runs``'
    rule, the only kind that can reach a choice whose removal is invisible
    to every behavioural drive.  What it costs is measured rather than
    argued: :func:`sysadmin.snag_claims.ops_report` drives the whole of
    :func:`check_all` over a synthetic document twice per probe and the
    suite drives that, so an uncached collection ran about forty times a
    run and took the suite **75.4 s → 151 s**.  Cached, the same suite is
    79.0 s.
    """

    def test_the_measurement_is_cached(self):
        assert hasattr(measure_tests, "cache_clear"), (
            "measure_tests is no longer cached — the suite pays ~75 s for it"
        )

    def test_a_second_call_does_not_collect_again(self):
        with patch("sysadmin.ops_claims.subprocess.run") as run:
            run.return_value = subprocess.CompletedProcess(
                args=[], returncode=0, stdout="7 tests collected in 0.01s\n", stderr=""
            )
            first, second = measure_tests(), measure_tests()
        assert first == second == (7, "")
        assert run.call_count == 1


class TestTheFigureIsStatedTwiceAndBothAreRead:
    """The row states its figure in the Status column *and* in the Notes.

    That is a second statement of one fact inside one row — ``SNAG-DB-003``'s
    shape arriving in a document — and the handoff that asked for this check
    treated the cell as carrying one figure.  A pattern anchored on either
    spelling alone would report agreement with whichever half happened to be
    written first, which is exactly what rule 2 refuses one level up.

    The alternation costs nothing and buys the drift check for free, because
    :func:`read_claim` collects into a **set**: two agreeing spellings are one
    element, and two disagreeing ones are the ``unknown`` rule 2 already
    knows how to report.
    """

    def test_either_spelling_alone_is_read(self):
        assert read_claim("| 🟢 **3780 collected** |", "tests") == ("3780", "")
        assert read_claim("| **3780 backend + tray** |", "tests") == ("3780", "")

    def test_the_two_agreeing_are_one_figure(self):
        row = "| Testing | 🟢 **3780 collected** | **3780 backend + tray** *(…)* |"
        assert read_claim(row, "tests") == ("3780", "")

    def test_the_two_drifting_are_unknown_and_both_are_named(self):
        """The failure a single-spelling pattern would have shipped green."""
        row = "| Testing | 🟢 **3780 collected** | **3752 backend + tray** *(…)* |"
        value, problem = read_claim(row, "tests")
        assert value is None
        assert "3752" in problem and "3780" in problem

    def test_the_history_the_same_cell_carries_is_not_read(self):
        """The bold is load-bearing here as much as for ``routes``.

        The cell carries every previous total in prose — 3752, 3733, 3651 —
        and none of them is emphasised.  A pattern without the ``**`` would
        read the lot and report drift for ever.
        """
        cell = "**3780 backend + tray** *(… Previously 3752 backend + tray (3733 + 19 …)*"
        assert read_claim(cell, "tests") == ("3780", "")


class TestTheSuiteSizeClaimIsWired:
    """The check runs, reports a stale document, and is in ``check_all``."""

    def test_a_stale_document_is_a_mismatch_that_names_both_sides(self):
        with patch("sysadmin.ops_claims.measure_tests", return_value=(3781, "")):
            claim = check_tests("| 🟢 **3780 collected** |", "")
        assert claim.verdict == "mismatch"
        assert claim.documented == "3780"
        assert claim.measured == "3781"
        assert "3781" in claim.note

    def test_an_unreadable_document_and_an_unmeasurable_tree_are_both_unknown(self):
        with patch("sysadmin.ops_claims.measure_tests", return_value=(3780, "")):
            assert check_tests("", "STATUS.md could not be read").verdict == "unknown"
        with patch("sysadmin.ops_claims.measure_tests", return_value=(None, "no pytest")):
            claim = check_tests("| 🟢 **3780 collected** |", "")
        assert claim.verdict == "unknown"
        assert "no pytest" in claim.note

    def test_it_is_a_claim_and_not_a_state_check(self):
        """Rule 3: a mismatch here means the *document* is stale.

        The remedy is to re-word the cell, never to restart or migrate
        anything — which is what separates this from ``deploy`` and
        ``schema``, whose mismatches mean the box is behind the checkout.
        """
        with patch("sysadmin.ops_claims.measure_tests", return_value=(3780, "")):
            assert check_tests("| 🟢 **3780 collected** |", "").kind == "claim"

    def test_check_all_runs_it(self):
        with patch("sysadmin.ops_claims.measure_tests", return_value=(3780, "")):
            keys = [claim.key for claim in check_all(Path("/nonexistent/STATUS.md"))]
        assert "tests" in keys


class TestTheCheckIsInsideItsOwnPopulation:
    """Adding a pattern adds a test, so the claim measures itself.

    :func:`test_each_pattern_requires_the_emphasis` is parametrised over
    :data:`CLAIM_PATTERNS`, so the commit that added the ``tests`` key took
    the suite 3780 → 3781 **before this file gained a line** — measured by
    collecting at ``HEAD`` and against the working tree and diffing the node
    ids, which named the one new id exactly.

    It is worth pinning rather than merely noting, because it is the one
    way this claim can be made stale by a change that touches no test: a
    future sitting adding a sixth claim moves the figure this cell states,
    and would otherwise have no reason to expect it.
    """

    def test_a_new_claim_pattern_adds_a_parametrised_test(self):
        """Driven, because the arithmetic is what a later sitting needs.

        Collecting the parametrised test alone shows one id per registry
        key, so the ``tests`` id exists because the key does — and the
        commit that added the key is the commit that added the test.
        """
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "--collect-only",
                "-q",
                "-p",
                "no:cacheprovider",
                "tests/test_ops_claims.py::test_each_pattern_requires_the_emphasis",
            ],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            timeout=COLLECT_TIMEOUT_SECONDS,
            check=False,
        )
        ids = {
            line.rsplit("[", 1)[1].rstrip("]")
            for line in result.stdout.splitlines()
            if "[" in line
        }
        assert ids == set(CLAIM_PATTERNS), ids
        assert "tests" in ids

    def test_the_registry_is_enumerated_by_a_parametrised_test(self):
        source = (REPO_ROOT / "tests" / "test_ops_claims.py").read_text(encoding="utf-8")
        assert "@pytest.mark.parametrize(\"key\", sorted(CLAIM_PATTERNS))" in source


def _testing_row(region: str) -> str:
    """The one table row the suite-size claim is about.

    **Bound to the row rather than to the region, and a mutation is why.**
    ``"check-vacuous-guards.sh" in region`` survived the mutation that took
    the phrase out of the cell, because the block mentions that script
    **7** times in prose about other sittings.  A substring test over an
    append-only document only ever gets truer, so it stops describing the
    sentence it was written for on the first paragraph that happens to
    reuse the word.
    """
    rows = [line for line in region.splitlines() if line.lstrip().startswith("| Testing |")]
    assert len(rows) == 1, f"expected one Testing row, found {len(rows)}"
    return rows[0]


class TestGreennessIsNotClaimedHere:
    """The refusal that decided the shape, pinned in the document.

    A sitting that re-words the cell back to "**N green**" rebuilds the
    defect this check was written around: the figure would be measured by
    collection and the sentence would assert a green run, and the two part
    the moment one test is skipped or fails.  The pattern would still read
    the number and still report ``match``.
    """

    def test_the_cell_does_not_claim_a_green_run_beside_a_collected_figure(self):
        region, problem = load_region()
        assert region is not None, problem
        assert re.search(r"\*\*\d+ green\*\*", _testing_row(region)) is None

    def test_the_close_is_named_as_the_owner_of_green(self):
        """``SNAG-ESTATE-012``'s shape answered as far as prose can.

        Greenness is a claim no pattern here reaches, so the only defence
        against it reading as an oversight is that the block names who
        does check it.  That is the cheapest form of the convention, and
        the same move the block already makes about port 8400.
        """
        region, problem = load_region()
        assert region is not None, problem
        row = _testing_row(region)
        assert "check-vacuous-guards.sh" in row, row


def _table(*rows: str) -> str:
    """A Quick Status table in the shape the real document writes one."""
    header = "## Quick Status\n\n| Area | Status | Notes |\n|------|--------|-------|\n"
    return header + "".join(f"{row}\n" for row in rows)


class TestRuleElevenTheStatusColumnIsTotal:
    """The figure with no pattern, which rule 7 is structurally blind to.

    Rule 7's ``unclaimed`` finding enumerates :data:`CLAIM_PATTERNS`, so
    it can only report a figure some pattern already reads.  That
    blindness had a member and it cost eleven sittings: the suite count
    sat in the Quick Status *Status* cell from 2026-08-27, inside the
    parsed region, and nothing could say it was unclaimed until a pattern
    was written for it on 2026-09-06.

    **The population is a column because the corpus refuses the table.**
    The 12 rows hold 20 bolded integers and 17 of them are prose emphasis
    in one Notes cell; the Status column holds one.  Rule 11 in the module
    docstring records the two candidates that were measured against 239
    revisions and why the row-granular one was refused.
    """

    FIGURE = "| Testing | 🟢 **3780 green** | the suite |"
    MARKED = "| Testing | 🟢 **3780 collected** | <!--check:tests-->the suite |"

    def test_a_bolded_status_figure_no_check_claims_is_reported(self):
        """The founding shape, in the world where no pattern reads it.

        Falsified by deleting the finding, and by narrowing it to rows
        whose figure some pattern already matches — which is rule 7, and
        is exactly the blindness this exists to remove.
        """
        findings = check_markers(_table(self.FIGURE), read_markers(_table(self.FIGURE)))
        assert [claim.key for claim in findings] == ["unclaimed:Testing"]
        assert findings[0].verdict == "unknown"
        assert "**3780**" in findings[0].note

    def test_a_check_anywhere_on_the_row_claims_the_status_figure(self):
        """Rule 7 makes a marker a *name*, so it carries no location.

        The live ``tests`` marker sits in the **Notes** column while the
        figure it claims is in **Status**.  Falsified by scoping the
        marker search to the Status cell, which reports the real document
        unclaimed on the day it was fixed.
        """
        assert check_markers(_table(self.MARKED), read_markers(_table(self.MARKED))) == []

    def test_a_row_naming_only_a_keyless_check_is_still_unclaimed(self):
        """:data:`KEYLESS_CHECKS` read no value by construction.

        ``schema`` and ``deploy`` compare the box against this checkout,
        ``open_titles`` reads a haystack and ``expires`` an instant off
        the marker — so none of them can be what stands behind a figure.
        Empty population today (all four markers in the live table are
        pattern-bearing); falsified by intersecting on
        :data:`CHECK_KEYS`, which accepts the row.
        """
        table = _table("| Testing | 🟢 **3780 green** | <!--check:deploy-->the box |")
        keys = [claim.key for claim in check_markers(table, read_markers(table))]
        assert keys == ["unclaimed:Testing"]

    def test_an_unbolded_status_integer_is_not_a_figure(self):
        """``🟢 Phase 3 Complete`` — live in the table since 2026-03-23.

        The emphasis is already the convention separating a measurement
        from a name (:data:`CLAIM_PATTERNS`' "the bold is load-bearing"),
        so this is the point rather than a gap: a rule that could not tell
        the two apart would demand a check for the tray app's phase
        number.  Falsified by keying on any digit in the cell.
        """
        row = "| KDE Tray App | 🟢 Phase 3 Complete | the tray |"
        assert check_markers(_table(row), read_markers(_table(row))) == []

    def test_a_figure_in_the_notes_column_is_rule_sevens_and_not_this_ones(self):
        """The division of labour, asserted from the silent side.

        Three of the four live markers claim figures in **Notes** —
        ``routes``, ``tables``, ``migration_head`` — and rule 7 reaches
        them wherever they sit because a pattern is matched against the
        flattened region.  This rule must not also report them, or the
        Notes column's deliberate history becomes its population and the
        finding is 17 rows of prose emphasis.
        """
        table = _table("| API | 🟢 Complete | **51 routes** across 8 routers |")
        keys = [claim.key for claim in check_markers(table, read_markers(table))]
        assert keys == ["unclaimed:routes"]

    def test_a_marker_quoted_on_the_row_does_not_claim_its_figure(self):
        """``SNAG-DOCS-005``'s rule, one container over.

        A marker inside backticks is a *quotation*.  Empty population —
        no row quotes a marker today — and kept because the Testing row's
        Notes cell is 29,810 characters of prose about this module's own
        conventions.  The control is the same row unquoted.
        """
        quoted = _table("| Testing | 🟢 **3780 green** | the `<!--check:tests-->` marker |")
        keys = [claim.key for claim in check_markers(quoted, read_markers(quoted))]
        assert keys == ["unclaimed:Testing"]
        control = _table(self.MARKED)
        assert check_markers(control, read_markers(control)) == []

    def test_one_bold_span_is_one_statement(self):
        """The live historical ``🟡 **3011 green, 6 red**``.

        A suite count qualified by a failure count is one claim, not two,
        so the leading figure alone is taken.  Falsified by returning
        every digit run inside the span, which reports the failure count
        as a second unclaimed figure — and by matching ``**`` followed by
        a digit, which cannot tell a span's closing fence from an opening
        one.
        """
        assert status_figures("🟡 **3011 green, 6 red**") == ["3011"]
        assert status_figures("🟢 **2730 of 2732 green — `SNAG-PORT-001`**") == ["2730"]
        assert status_figures("🟢 Complete") == []
        assert status_figures("🟢 **3,807 collected**") == ["3,807"]
        # The discriminating shape for "span, not fence": here the digits
        # follow a *closing* ``**`` and are therefore not bold at all, so
        # a rule keyed on the fence invents a figure markdown does not
        # render.  This is the assertion, not the prose above it.
        assert status_figures("🟢 **green**3807 collected") == []

    def test_a_table_that_is_not_there_yields_no_rows(self):
        """Zero-because-blind must not be spelled as zero-because-clean.

        A renamed heading makes this rule's population empty and its
        silence indistinguishable from a healthy table — which is why the
        live guard below asserts the table was *read* rather than only
        that it produced no findings.
        """
        assert quick_status_rows("> no table here") == []
        assert quick_status_rows("## Quick Status\n\n| Area |\n") == []
        # The header and its rule are skipped rather than parsed: a table
        # whose first data row is malformed must not promote the header
        # into the population, and a one-cell row is dropped rather than
        # read as an area with no status.
        rows = quick_status_rows(_table("| Testing | 🟢 **1 green** | x |", "| |"))
        assert [row.area for row in rows] == ["Testing"]


class TestTheTwoUnclaimedFamiliesShareOneNamespace:
    """One prefix, two routes to it — and a key they could collide on.

    Both findings say the same thing: the block states a figure and
    nothing claims it.  So both are keyed ``unclaimed:`` and one sweep
    finds both, which is what makes the live guard total over the pair
    rather than over whichever family was written first.
    """

    def test_a_row_name_can_never_collide_with_a_pattern_key(self):
        """The invariant that makes one namespace safe.

        :data:`CLAIM_PATTERNS`' keys are lowercase snake; the table's
        areas are display labels.  Two findings sharing a key would merge
        silently in a set, so the disjointness is asserted against the
        **live** table rather than assumed from the naming habit.
        """
        region, problem = load_region()
        assert region is not None, problem
        areas = {row.area for row in quick_status_rows(region)}
        assert areas, "no rows read — the guard below would be vacuous"
        assert not areas & set(CLAIM_PATTERNS), sorted(areas & set(CLAIM_PATTERNS))

    def test_deleting_the_live_marker_fires_both_families(self):
        """The additive property, driven rather than argued.

        The handoff framed this as *"total over the table rather than over
        ``CLAIM_PATTERNS``"*.  Replacement loses three quarters of the
        enforcement: the suite figure is the only one of the four in the
        Status column.  Here both fire, because the ``tests`` pattern
        exists **now** — which is precisely the state rule 11 does not
        depend on.
        """
        region, problem = load_region()
        assert region is not None, problem
        stripped = region.replace("<!--check:tests-->", "")
        keys = {claim.key for claim in check_markers(stripped, read_markers(stripped))}
        assert keys == {"unclaimed:tests", "unclaimed:Testing"}, sorted(keys)

    def test_rule_eleven_speaks_where_rule_seven_cannot(self):
        """The one measurement that says the rule earns its place.

        Driven at the world as it was before 2026-09-06: the suite figure
        in the Status cell, no marker, and **no pattern**.  Rule 7 is
        silent by construction — it enumerates :data:`CLAIM_PATTERNS` —
        and rule 11 names the row.  Without this the whole family is
        indistinguishable from a second spelling of rule 7.
        """
        table = _table("| Testing | 🟢 **3780 green** | the suite |")
        without_tests = {k: v for k, v in CLAIM_PATTERNS.items() if k != "tests"}
        with patch("sysadmin.ops_claims.CLAIM_PATTERNS", without_tests):
            keys = [claim.key for claim in check_markers(table, read_markers(table))]
        assert keys == ["unclaimed:Testing"]

    def test_a_thousands_separator_widens_this_rule_and_not_the_patterns(self):
        """The two families disagree about a figure's spelling, loudly.

        :func:`status_figures` admits ``3,807`` and every pattern in
        :data:`CLAIM_PATTERNS` is ``\\d+``, so a reformatted cell parts
        them.  Measured rather than reasoned, because the direction is
        what makes the disagreement acceptable: rule 11 still sees the
        figure, so an **unmarked** separator figure is still reported;
        and rule 7's claim goes ``unknown`` — "the block states no figure
        matching …" — which is rule 2 doing its job rather than a silent
        pass.  Both fail loud, so neither retires the other.

        Falsified by narrowing :data:`LEADING_FIGURE_RE` to ``\\d+``,
        which makes the marked case silent in *both* families and turns a
        reformatting into a retirement.
        """
        marked = _table("| Testing | 🟢 **3,807 collected** | <!--check:tests-->x |")
        assert status_figures("🟢 **3,807 collected**") == ["3,807"]
        assert read_claim(marked, "tests")[0] is None, "no pattern reads a separator"
        assert check_markers(marked, read_markers(marked)) == []

        bare = marked.replace("<!--check:tests-->", "")
        keys = [claim.key for claim in check_markers(bare, read_markers(bare))]
        assert keys == ["unclaimed:Testing"], "rule 11 still sees what no pattern reads"


def _reading(title: str, episodes: int = 10, fraction: float = 0.04) -> FlapReading:
    """One declared title's history, at a nominated duty cycle."""
    return FlapReading(title, episodes, fraction * FLAP_WINDOW_DAYS * 86400)


def _flap_facts(open_titles, declared=(), unresolved=None) -> DatabaseFacts:
    """Open rows, and which of their titles the block has declared."""
    return DatabaseFacts(
        tables=13,
        unresolved=len(open_titles) if unresolved is None else unresolved,
        open_titles=tuple(open_titles),
        flap_readings={title: _reading(title) for title in declared},
    )


class TestTheStableSetIsWhatIsPinned:
    """Rule 12 — ``SNAG-DOCS-015``.

    The pin used to be over every open row, which is right for a fault
    that opens once and stays open and has no satisfiable value for one
    that opens twenty-six times a week.  ``High VRAM usage on AMD Radeon
    RX 7900 XTX`` took this block from 4 to 5 and back inside one sitting
    and ``Unusual CPU usage`` made the checker read 4, 5, 6 and 4 again
    across one close.  These pin the *set aside* half; the judgement made
    of a declaration is :class:`TestTheThirdReading`.
    """

    FLAPPER = "warning: High VRAM usage on AMD Radeon RX 7900 XTX"
    STABLE = ("warning: High disk usage on /", "info: Project ImbaBots next action idle")
    TITLE = "High VRAM usage on AMD Radeon RX 7900 XTX"

    def test_a_declared_row_is_not_counted_against_the_pin(self):
        """The founding scenario, and the one the old check could not hold.

        Falsified by dropping the exclusion: the measured side reads 3 and
        the claim flips to ``mismatch``, which is precisely the ``no`` the
        entry was opened by.
        """
        facts = _flap_facts((self.FLAPPER, *self.STABLE), declared=(self.TITLE,))
        claim = check_alerts("holds **2** unresolved rows", "", facts)
        assert claim.verdict == "match"
        assert claim.measured == "2"

    def test_a_set_aside_row_is_named_with_the_evidence_that_earned_it(self):
        """Set aside, never dropped — ``known_noise`` rule 2's posture.

        A silent exclusion is the collapse ``ports_checked``'s rule keeps
        refusing, so the row stays in the detail and carries its own duty
        cycle beside it.
        """
        facts = _flap_facts((self.FLAPPER, *self.STABLE), declared=(self.TITLE,))
        claim = check_alerts("holds **2** unresolved rows", "", facts)
        aside = [line for line in claim.detail if "set aside" in line]
        assert len(aside) == 1
        assert self.TITLE in aside[0]
        assert "open 4.0 % of 7 days" in aside[0]
        assert "10 episode(s)" in aside[0]

    def test_a_stable_row_resolving_is_still_a_fall(self):
        """Rule 5's founding case has to survive its own exemption.

        ``SNAG-ESTATE-008`` exists because a row resolved and four
        documents went on asking for the remedy.  A mechanism that set
        rows aside and *also* stopped noticing a fall would have closed
        one entry by reopening an older one.
        """
        facts = _flap_facts((self.FLAPPER, self.STABLE[0]), declared=(self.TITLE,))
        claim = check_alerts("holds **2** unresolved rows", "", facts)
        assert claim.verdict == "mismatch"
        assert "1 fewer" in claim.note
        assert "already be done" in claim.note

    def test_the_note_says_how_many_it_set_aside(self):
        """A figure the reader cannot reconstruct is a figure they mistrust."""
        facts = _flap_facts((self.FLAPPER, self.STABLE[0]), declared=(self.TITLE,))
        note = check_alerts("holds **2** unresolved rows", "", facts).note
        assert "1 row(s) declared flapping and set aside" in note

    def test_an_undeclared_row_is_counted_however_it_behaves(self):
        """The document declares; the table only bounds what it may declare.

        Falsified by keying the exclusion on the row rather than on the
        declaration, which would set aside whatever happened to be open.
        """
        facts = _flap_facts((self.FLAPPER, *self.STABLE))
        claim = check_alerts("holds **2** unresolved rows", "", facts)
        assert claim.verdict == "mismatch"
        assert claim.measured == "3"
        assert not [line for line in claim.detail if "set aside" in line]

    def test_no_declaration_leaves_every_reading_where_it_was(self):
        """The population is empty on a block that declares nothing."""
        facts = _flap_facts(self.STABLE)
        claim = check_alerts("holds **2** unresolved rows", "", facts)
        assert claim.verdict == "match"
        assert claim.detail == self.STABLE
        assert "set aside" not in claim.note


class TestADeclarationNamesTheRow:
    """The membership sentence, and why the exemption has to reach it too.

    :func:`check_open_titles` asks the finer question the count cannot —
    a swap holds the total still while the sentence goes wrong.  Left
    alone it would have flapped in the count's place: the declared row is
    open for 4 % of the week, so the sentence would have to gain and lose
    it on exactly the cadence rule 12 exists to stop the figure moving on.
    """

    BLOCK = "> `Estate scan could not reach sources` is expected <!--check:open_titles-->."
    STABLE = "warning: Estate scan could not reach sources"
    FLAPPER = "warning: High VRAM usage on AMD Radeon RX 7900 XTX"
    TITLE = "High VRAM usage on AMD Radeon RX 7900 XTX"

    def test_a_declared_row_need_not_be_in_the_membership_sentence(self):
        """Falsified by removing the exclusion, which reports it unnamed."""
        facts = _flap_facts((self.STABLE, self.FLAPPER), declared=(self.TITLE,))
        claim = check_open_titles(self.BLOCK, "", facts)
        assert claim.verdict == "match"
        assert claim.documented == "1 named, 1 set aside"

    def test_it_is_reported_rather_than_dropped(self):
        facts = _flap_facts((self.STABLE, self.FLAPPER), declared=(self.TITLE,))
        claim = check_open_titles(self.BLOCK, "", facts)
        assert claim.detail == (f"set aside: {self.FLAPPER}",)

    def test_an_undeclared_row_nobody_wrote_about_is_still_unnamed(self):
        """The check's own direction survives the exemption."""
        facts = _flap_facts((self.STABLE, "critical: Disk full on /"), declared=(self.TITLE,))
        claim = check_open_titles(self.BLOCK, "", facts)
        assert claim.verdict == "mismatch"
        assert claim.detail == ("unnamed: critical: Disk full on /",)

    def test_a_declared_row_the_sentence_also_names_counts_as_named(self):
        """The two readings are not exclusive and *named* is the stronger.

        Falsified by testing the declaration first, which reports a row
        the block does name as merely set aside — true, and a worse
        account of a sentence that did the work.
        """
        block = f"> `{self.TITLE}` is open <!--check:open_titles-->."
        facts = _flap_facts((self.FLAPPER,), declared=(self.TITLE,))
        claim = check_open_titles(block, "", facts)
        assert claim.documented == "1 named"
        assert claim.detail == ()


class TestTheThirdReading:
    """``check_flapping`` — the answer ``ports_checked``'s rule asked for.

    A row the block names as flapping must be neither counted against the
    pin nor silently dropped from it.  :func:`check_alerts` does the
    first; this is the second, and it is what stops the exemption being a
    place to put anything inconvenient.
    """

    TITLE = "High VRAM usage on AMD Radeon RX 7900 XTX"

    def _marker(self, sentence: str) -> Marker:
        return Marker("flapping", "", sentence)

    def _facts(self, **readings) -> DatabaseFacts:
        return DatabaseFacts(13, 0, (), flap_readings=dict(readings))

    def test_a_title_below_the_flip_holds(self):
        facts = DatabaseFacts(
            13, 0, (), flap_readings={self.TITLE: _reading(self.TITLE, 26, 0.042)}
        )
        claims = check_flapping(self._marker(f"`{self.TITLE}` flaps."), facts)
        assert [claim.verdict for claim in claims] == ["match"]
        assert claims[0].measured == "26 episode(s), open 4.2 % of 7 days"

    def test_a_title_at_the_flip_is_refused(self):
        """The boundary itself, because a pin names the *majority* state.

        At exactly half the two readings are equally often wrong and the
        exemption stops paying for itself, so the comparison is ``<``
        rather than ``<=``.  Falsified by loosening it, which admits the
        one input the threshold exists to decide.
        """
        facts = DatabaseFacts(
            13, 0, (), flap_readings={self.TITLE: _reading(self.TITLE, 4, FLAP_PIN_FLIPS_AT)}
        )
        claims = check_flapping(self._marker(f"`{self.TITLE}` flaps."), facts)
        assert [claim.verdict for claim in claims] == ["mismatch"]
        assert "standing rather than flapping" in claims[0].note

    def test_the_window_is_short_enough_to_refuse_the_live_control(self):
        """The margin, and it is what sizes :data:`FLAP_WINDOW_DAYS`.

        ``High disk usage on /`` had been open continuously for **12
        days** when this was written and is a member of the pinned set.
        Measured 2026-09-11 it reads 100 % of a 7-day window, 84 % of a
        14-day one and **39 %** of a 30-day one — so a month-wide window
        would let this box's most durable standing fault be declared a
        flap.  This is that measurement as an assertion: widen the window
        past the control and the test says so.
        """
        standing = FlapReading("High disk usage on /", 1, 12 * 86400)
        assert standing.fraction >= FLAP_PIN_FLIPS_AT

    def test_a_sentence_naming_no_title_declares_nothing(self):
        """Advisory, and the reason is structural rather than lenient.

        A row that is **open** has an episode inside the window by
        construction and therefore always has a reading, so a declaration
        with no reading is one setting nothing aside.  Whatever it might
        have hidden is counted by :func:`check_alerts` and reported at
        ``mismatch``: the diagnosis is quiet because the consequence is
        not.
        """
        claims = check_flapping(self._marker("`some fault nobody has` flaps."), self._facts())
        assert [(claim.verdict, claim.kind) for claim in claims] == [("unknown", "convention")]
        assert "names no title" in claims[0].note

    def test_an_unreadable_database_is_unknown_not_an_accepted_declaration(self):
        """Falsified by returning ``match`` for want of a contradiction."""
        facts = DatabaseFacts(None, None, (), "the database did not answer (OperationalError)")
        claims = check_flapping(self._marker(f"`{self.TITLE}` flaps."), facts)
        assert [claim.verdict for claim in claims] == ["unknown"]
        assert "did not answer" in claims[0].note

    def test_two_titles_in_one_sentence_are_two_claims(self):
        facts = DatabaseFacts(
            13,
            0,
            (),
            flap_readings={
                self.TITLE: _reading(self.TITLE, 26, 0.042),
                "Unusual CPU usage": _reading("Unusual CPU usage", 12, 0.99),
            },
        )
        sentence = f"`{self.TITLE}` and `Unusual CPU usage` flap."
        claims = check_flapping(self._marker(sentence), facts)
        assert [claim.verdict for claim in claims] == ["match", "mismatch"]
        assert {claim.key for claim in claims} == {
            f"flapping:{self.TITLE}",
            "flapping:Unusual CPU usage",
        }


class TestTheDeclarationIsReadFromTheProse:
    """Rule 7 at its purest: the marker names a check and states no value.

    ``expires`` carries its instant in the argument and is excused because
    the prose has no room for a day; a sentence declaring a title has to
    quote the title to be worth reading, so the excuse does not transfer
    and the sentence stays the one statement of what is set aside.
    """

    TITLE = "High VRAM usage on AMD Radeon RX 7900 XTX"

    def test_only_a_marked_sentence_offers_candidates(self):
        """The append-only region was full of titles nobody is declaring.

        ``SNAG-ESTATE-016``'s measurement one check over: every past
        sitting's account accumulates below the current sentence, so a
        region-wide read would declare every fault this block has ever
        described.  Falsified by reading the whole region, which offers
        the neighbouring title too.
        """
        region = (
            f"> `{self.TITLE}` flaps <!--check:flapping-->.\n"
            "> Four sittings ago `Unusual RAM usage` did something else.\n"
        )
        assert flapping_candidates(region) == (self.TITLE,)

    def test_a_marked_sentence_offers_its_prose_citations_too(self):
        """A candidate is an *offer*; the table promotes it or ignores it.

        Most of what a declaration sentence quotes is the check that found
        the fault and the entry that records it, so the filter is the
        alert table rather than a guess about which span looks like a
        title — ``routes_by_prefix``' partition read from the document's
        end.
        """
        region = f"> `{self.TITLE}` flaps, see `SNAG-DOCS-015` <!--check:flapping-->."
        assert flapping_candidates(region) == (self.TITLE, "SNAG-DOCS-015")

    def test_two_markers_are_two_declarations_not_a_drifted_block(self):
        """``expires``' shape — the members are the document's, so two is fine.

        :func:`claim_sentence` refuses a key stated twice, which is right
        for every key naming one claim and exactly wrong here.  Falsified
        by routing this through it, which returns nothing and declares
        neither title.
        """
        region = (
            f"> `{self.TITLE}` flaps <!--check:flapping-->.\n"
            "> `Unusual CPU usage` flaps <!--check:flapping-->.\n"
        )
        assert flapping_candidates(region) == (self.TITLE, "Unusual CPU usage")
        assert claim_sentence(region, "flapping")[0] is None

    def test_a_quoted_marker_is_offered_as_nothing_at_all(self):
        """*What is inside backticks is quoted, not stated* — both halves.

        The rule is about markup inside a span not being **live**; the
        text is readable, and :func:`check_open_titles` has depended on
        that since it was written.  This block is the likeliest place on
        the box for a sentence quoting the convention it uses, so the two
        halves meet here — and they are enforced one layer apart, which is
        worth knowing before someone tidies either.  :func:`read_markers`
        veils code spans, so the quoted one is not a marker;
        :func:`_sentence_at` strips every marker *shape* out of the
        sentence it returns without veiling anything, for rule 9's pin,
        so the quoted one is not even a candidate.  Written after driving
        it: the expectation here was that the span would come back as an
        offer the table ignores, and the stronger behaviour was already
        in place for the pin's reasons.
        """
        region = f"> `{self.TITLE}` flaps, unlike `<!--check:flapping-->` <!--check:flapping-->."
        assert len(read_markers(region)) == 1, "a quoted marker is not a marker"
        assert flapping_candidates(region) == (self.TITLE,)

    def test_the_key_is_known_and_carries_no_pattern(self):
        assert "flapping" in CHECK_KEYS
        assert "flapping" in KEYLESS_CHECKS
        assert "flapping" not in CLAIM_PATTERNS

    def test_the_span_reader_keeps_a_doubled_fence_whole(self):
        """``CODE_SPAN_RE``'s run rule, read forwards rather than blanked."""
        assert code_spans("a `one` and ``two `x` here`` end") == ("one", "two `x` here")


@pytest.mark.box
class TestTheRealBlockDeclaresWhatItSetsAside:
    """The live half of rule 12 — the document against the table.

    :class:`TestTheStableSetIsWhatIsPinned` and its siblings drive the
    mechanism at facts this file wrote.  These two read
    ``docs/roadmap/STATUS.md`` and the ``alerts`` table as they stand, and
    they are what fire the day the declaration sentence is reworded, the
    marker is moved, or a declared title is renamed out from under it —
    which is the failure mode of the whole convention, since a sentence
    that has stopped being read fails silently in the direction that
    reads as health.

    **Neither asserts that a live declaration currently *holds*.**  That
    verdict belongs to ``scripts/check-ops-claims.sh``, which a sitting
    runs at both ends and which reports it at exit 1.  Asserting it here
    would make the suite red for a state of the box rather than a state
    of the tree — a commit refused because a GPU had a bad afternoon,
    which is ``SNAG-DB-005``'s trade made in the direction that teaches
    an operator to reach for ``--no-verify``.
    """

    @pytest.mark.premise
    def test_the_block_declares_a_title_the_table_has_seen(self):
        """The premise, and it is about the document *and* the box.

        Ordered so a failure names which half went: no region, then no
        marked sentence, then no database, then a sentence naming nothing
        the window knows.  The last is the reword the convention cannot
        survive — a declaration that resolves to no title sets nothing
        aside, which :func:`check_flapping` reports as ``unknown`` and a
        green suite would not.
        """
        region, problem = load_region()
        assert region is not None, problem
        candidates = flapping_candidates(region)
        assert candidates, "the block carries no <!--check:flapping--> sentence"
        facts = measure_database(candidates)
        assert not facts.problem, facts.problem
        declared = [name for name in candidates if name in facts.flap_readings]
        assert declared, f"no phrase the block offers names a title alerts has seen: {candidates}"

    def test_the_founding_scenario_holds_against_the_real_block(self):
        """``SNAG-DOCS-015``'s own specimen, with the flapping row open.

        The entry was opened by exactly this state: the checker ran while
        ``High VRAM usage on AMD Radeon RX 7900 XTX`` was open, reported
        ``no`` on both alert claims, the block was corrected from 4 to 5,
        and the row had resolved by the next run.  Here the row is opened
        by hand rather than waited for — the declaration is the real
        block's and the readings are the real table's, so what is
        synthetic is only *which minute* the fault is having.

        Both claims hold and both still name the row, which is the pair
        the entry asked for: neither counted against the pin nor silently
        dropped from it.

        **Stated as a differential, because the absolute form asserted a
        state of the box** (``SNAG-TEST-013``).  Until 2026-09-12 this
        read ``count.measured == str(facts.unresolved)`` and
        ``membership.verdict == "match"``, which hold only while no
        declared title is *genuinely* open — inject a second row for a
        title the table already has open and the checker correctly sets
        aside two, so the arithmetic the assertion assumed comes out one
        short.  Measured over the window: at least one of the two
        declared titles is open **3.66 %** of the time across 33 merged
        episodes, so the assertion was red about one run in 27 and
        blocking the commit when it fired — this class's own docstring
        forbidding exactly that, three paragraphs up.

        What replaces it says more rather than less: injecting a flapping
        row must move **neither** reading, which is *"neither counted
        against the pin nor silently dropped from it"* written as the
        equality it always was.  The verdicts are compared with each
        other rather than pinned to ``match`` for the same reason —
        whether the block's figure is currently right is
        ``check-ops-claims.sh``'s verdict to report, never the suite's.
        """
        region, problem = load_region()
        assert region is not None, problem
        facts = measure_database(flapping_candidates(region))
        assert not facts.problem, facts.problem
        title = next(iter(facts.flap_readings))
        entry = f"warning: {title}"
        storm = DatabaseFacts(
            facts.tables,
            (facts.unresolved or 0) + 1,
            (entry, *facts.open_titles),
            flap_readings=facts.flap_readings,
        )
        baseline_count = check_alerts(region, "", facts)
        count = check_alerts(region, "", storm)
        assert count.verdict == baseline_count.verdict
        assert count.measured == baseline_count.measured
        assert any(title in line and "set aside" in line for line in count.detail)

        baseline_membership = check_open_titles(region, "", facts)
        membership = check_open_titles(region, "", storm)
        assert membership.verdict == baseline_membership.verdict
        assert f"set aside: {entry}" in membership.detail


class TestAMarkedSentenceStatesNoFigure:
    """``SNAG-DOCS-025`` — rule 7's unstated other half, as a guard.

    Rule 7 is that a marker names a **check, never a value**.  Its other
    half is what the *sentence* may then say: ``check_flapping`` judges a
    predicate — this title's duty cycle is under
    :data:`FLAP_PIN_FLIPS_AT`, so ``check_alerts`` may set it aside — and
    reads no number out of the prose at all.  So a duty cycle written
    beside the marker is unread, and it does not read like unread prose:
    a marked sentence reads as *verified*, which ``check_markers``' own
    docstring names as worse than prose, because prose does not claim to
    have been checked.

    The population was live and one day old.  ``9467176`` wrote *"4.2 %
    of seven days across 26 episodes"* and *"0.8 % across 12 episodes"*
    on 2026-09-11 as ``SNAG-DOCS-015``'s fix; measured 2026-09-12 the box
    read 23/3.0 % and 10/0.6 % — **four figures, four wrong** — and the
    VRAM episode count moved from 22 to 23 inside the sitting that
    deleted them, which is the entry's *"correcting them buys a day"*
    observed rather than predicted.

    **Deleting rather than checking is the whole judgement, and
    ``SNAG-DOCS-015`` is why.**  A ``CLAIM_PATTERN`` for the duty cycle
    would pin a quantity that has no satisfiable pin — that entry's own
    refusal, rebuilt one sentence down, alternating between ``match`` and
    ``mismatch`` with the weather.  What the sentence has to carry is the
    judgement; the measurement reaches a reader fresher than any document
    can hold it, because ``scripts/check-ops-claims.sh`` prints the live
    reading per declared title at both ends of every sitting.

    **This outlives the entry** (``FROZEN_TABLES``' rule).  A
    ``check-snag-claims.sh`` check could not have held it: it would
    assert the *fix*, so its ``ok`` — which means *the bug is still real*
    — would report ``still holds`` over a landed closure, which is
    ``check_review_schedule_unread``'s defect.
    """

    def _sentences(self) -> list[str]:
        region, problem = load_region()
        assert region is not None, problem
        sentences = [m.sentence for m in read_markers(region) if m.key == "flapping"]
        assert sentences, "the block carries no <!--check:flapping--> sentence to judge"
        return sentences

    def _figures(self, sentence: str) -> str:
        """Every digit the sentence states **outside** a code span.

        A backtick is this document's own spelling of *this is an
        identifier*, and the exemption is load-bearing rather than
        cautious: the live declaration is ``High VRAM usage on AMD Radeon
        RX 7900 XTX``.  It is ``status_figures``' distinction — *"Phase 3"
        is a name and the emphasis is already doing something else* — and
        ``health_review``'s, which refuses to put a service name through
        the digit gate a signature goes through because a service called
        ``postgres15`` would be deleted by a gate that cannot tell a name
        from a measurement.

        :data:`CODE_SPAN_RE` rather than a second spelling of what a code
        span is: ``read_markers`` blanks spans with it to find these very
        markers, so the sentence and the exemption are read by one rule.
        """
        return "".join(c for c in CODE_SPAN_RE.sub(" ", sentence) if c.isdigit())

    def test_no_marked_sentence_states_a_figure(self):
        """The live document, which is the only place that can have the fault.

        A fixture cannot hold this property: what went wrong is that a
        real sentence was written with a real measurement in it and then
        the box moved.  Falsified by restoring either figure to
        ``STATUS.md``, and by :meth:`test_a_restated_duty_cycle_is_caught`
        against a planted one.
        """
        stated = {s: self._figures(s) for s in self._sentences() if self._figures(s)}
        assert not stated, (
            f"a <!--check:flapping--> sentence states a figure nothing reads: {stated}"
        )

    @pytest.mark.premise
    def test_the_code_span_exemption_is_exercised_by_the_live_block(self):
        """Why :meth:`_figures` blanks spans, said by the document itself.

        This asserts a **premise**, never the property — that is its
        sibling's job, and duplicating it here would report one fault
        twice.  What it holds is that the exemption is load-bearing
        rather than decorative: a declared title on this box carries a
        digit (``RX 7900 XTX``), so a guard without the exemption goes
        red on a sentence that is *correct*, and the obvious repair to
        that red is to reword the document to suit the guard.

        The day no declared title carries a digit, the exemption is
        untested and this says so instead of going quiet — the direction
        ``ports_checked``' rule asks for, since a guard whose one
        interesting branch has emptied looks exactly like a guard that
        works.
        """
        titles = [span for sentence in self._sentences() for span in code_spans(sentence)]
        assert titles, "no declaration quotes a title"
        numbered = [title for title in titles if re.search(r"\d", title)]
        assert numbered, (
            f"no declared title carries a digit ({titles}) — the code-span exemption in "
            "_figures is unexercised, and its sibling would pass with the exemption removed"
        )

    def test_a_restated_duty_cycle_is_caught(self):
        """The detector driven at what it exists to refuse.

        The two sentences ``9467176`` shipped, verbatim, so the guard is
        seen failing at the real defect rather than at a synthetic one —
        ``test_autogenerate_config.py``'s idiom, where the walker is run
        at its own owner because a detector nobody has watched fail is a
        detector nobody has tested.  It is the one test here that a gate
        reporting *nothing* reddens, which is the mutation the other
        three pass cleanly.

        The comparison is against the exact digits rather than merely
        non-empty, so it pins the exemption at the fixture as well: with
        :data:`CODE_SPAN_RE` dropped from :meth:`_figures` the title's own
        ``7900`` is prepended and this reddens beside its sibling.
        """
        shipped = (
            "`High VRAM usage on AMD Radeon RX 7900 XTX` is unresolved for 4.2 % of "
            "seven days across 26 episodes  .",
            "`Unusual CPU usage` is unresolved for 0.8 % across 12 episodes  .",
        )
        assert [self._figures(s) for s in shipped] == ["4226", "0812"]

    def test_an_unmarked_sentence_is_not_reached(self):
        """The scope, so a later widening is a decision rather than a drift.

        The same paragraph states the ``flapping`` check's **7-day**
        window in a sentence with no marker.  Until 2026-10-19 the
        specimen was ``venture-chat unreachable``'s **11.3 %**, which went
        to the archive with the old block.  Either figure carries no
        marker, so it reads as what it is — prose — and is
        ``SNAG-ESTATE-012``'s class, not this one.  A gate over the region
        would delete it, which is a different judgement nobody has taken.
        """
        region, problem = load_region()
        assert region is not None, problem
        assert "7-day window" in region
        assert all("7-day" not in s for s in self._sentences())


NUDGES = "Project % next action idle"


def _family_facts(open_titles, patterns=(NUDGES,)) -> DatabaseFacts:
    """Open rows, and which title patterns the block has declared."""
    return DatabaseFacts(
        tables=13,
        unresolved=len(open_titles),
        open_titles=tuple(open_titles),
        family_rows={pattern: 7 for pattern in patterns},
    )


class TestARotatingFamilyIsSetAside:
    """Rule 13 — ``SNAG-DOCS-035``.

    The idle-nudge rows turn over as a family most mornings, so a block
    pinning them by count and by name went stale daily.  On 2026-10-23
    ``Project clyde-automation-site next action idle`` resolved and the
    Athenaeum and portfolio rows opened in the same second.
    """

    STABLE = "warning: High disk usage on /"
    BEFORE = (STABLE, "info: Project clyde-automation-site next action idle")
    AFTER = (
        STABLE,
        "info: Project Athenaeum next action idle",
        "info: Project portfolio next action idle",
    )
    BLOCK = "> `High disk usage on /` is open <!--check:open_titles-->."

    def test_the_founding_turnover_moves_neither_claim(self):
        """Falsified by dropping the family from either check: 1 → 2 rows."""
        for rows in (self.BEFORE, self.AFTER):
            facts = _family_facts(rows)
            assert check_alerts("holds **1** unresolved rows", "", facts).verdict == "match"
            assert check_open_titles(self.BLOCK, "", facts).verdict == "match"

    def test_a_set_aside_member_is_named_with_its_pattern(self):
        facts = _family_facts(self.AFTER)
        claim = check_alerts("holds **1** unresolved rows", "", facts)
        aside = [line for line in claim.detail if "set aside" in line]
        assert len(aside) == 2
        assert all(f"`{NUDGES}`" in line for line in aside)
        membership = check_open_titles(self.BLOCK, "", facts)
        assert membership.documented == "1 named, 2 set aside"

    def test_a_stable_row_resolving_is_still_a_fall(self):
        facts = _family_facts(self.AFTER[1:])
        claim = check_alerts("holds **1** unresolved rows", "", facts)
        assert claim.verdict == "mismatch"
        assert "1 fewer" in claim.note
        assert "2 row(s) of a declared rotating family set aside" in claim.note

    def test_an_undeclared_family_is_counted(self):
        facts = _family_facts(self.AFTER, patterns=())
        assert check_alerts("holds **1** unresolved rows", "", facts).measured == "3"

    def test_a_pattern_matches_like_sql_does(self):
        """``like_matches`` mirrors ``LIKE … ESCAPE ''`` — the query's reading."""
        assert like_matches(NUDGES, "Project portfolio next action idle")
        assert not like_matches(NUDGES, "Estate project next actions idle")
        assert not like_matches(NUDGES, "Project portfolio next action idle!")
        assert like_matches("a_c", "abc") and not like_matches("a_c", "ac")
        assert like_matches("50% done", "50% done") and like_matches("a.c", "a.c")
        assert not like_matches("a.c", "abc")


class TestTheFamilyIsJudgedBySeverity:
    """``check_rotating`` — what stops the exemption hiding an escalation."""

    @staticmethod
    def _marker(sentence: str) -> Marker:
        return Marker("rotating", "", sentence)

    def test_an_all_info_family_holds(self):
        facts = _family_facts(("info: Project Athenaeum next action idle",))
        claims = check_rotating(self._marker(f"`{NUDGES}` rotates."), facts)
        assert [(c.key, c.verdict) for c in claims] == [(f"rotating:{NUDGES}", "match")]
        assert claims[0].measured == "1 open, 7 row(s) in 7 days"

    def test_an_empty_family_holds(self):
        """No idle repository today is health, not a stale declaration."""
        claims = check_rotating(self._marker(f"`{NUDGES}` rotates."), _family_facts(()))
        assert claims[0].verdict == "match"

    def test_an_escalated_member_withdraws_the_exemption(self):
        """Falsified by judging only the first member, or none."""
        loud = "warning: Project portfolio next action idle"
        facts = _family_facts(("info: Project Athenaeum next action idle", loud))
        claims = check_rotating(self._marker(f"`{NUDGES}` rotates."), facts)
        assert claims[0].verdict == "mismatch"
        assert claims[0].detail == (f"above info: {loud}",)

    def test_a_pattern_the_window_never_saw_sets_nothing_aside(self):
        claims = check_rotating(self._marker("`Projekt % idle` rotates."), _family_facts(()))
        assert [(c.key, c.kind, c.verdict) for c in claims] == [
            ("rotating:?", "convention", "unknown")
        ]

    def test_a_span_without_a_wildcard_is_not_a_pattern(self):
        region = f"> `{NUDGES}` rotates, see `SNAG-DOCS-035` <!--check:rotating-->."
        assert rotating_patterns(region) == (NUDGES,)

    def test_a_database_that_will_not_answer_is_unknown(self):
        facts = DatabaseFacts(None, None, (), "the database did not answer (X)")
        claims = check_rotating(self._marker(f"`{NUDGES}` rotates."), facts)
        assert claims[0].verdict == "unknown"

    def test_it_is_a_key_a_marker_may_carry(self):
        assert "rotating" in CHECK_KEYS
        assert "rotating" not in CLAIM_PATTERNS

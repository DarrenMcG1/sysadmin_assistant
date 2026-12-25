"""Phone item 4: the estate's scheduled sessions, judged off a recorded payload.

``GET :8400/api/estate/sessions/runs`` had served one row when this was
built, a firing that skipped, and ``by_outcome`` read 0 for ``failed``,
``hung`` and ``out_of_usage``: the timer is installed disabled until the
owner enables it.  So the payload the judge is built against is
``tests/fixtures/estate_session_runs.json``, whose ``nine_ended_runs``
scenario was made by the producer's own route function over rows held
in memory, every reason composed by the producer's own writer, and
whose ``live_2026_12_06`` scenario is the wire.  Its ``_provenance``
blocks say how.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import httpx
import pytest
import yaml

from sysadmin.estate.judgements import (
    JUDGED_SESSION_OUTCOMES,
    SURFACE_TITLE_PATTERNS,
    judge_session_runs,
    session_run_title,
)
from sysadmin.monitor.mqtt_alerts import ALERT_KIND_DETAIL, SCHEDULED_SESSION_KIND
from tests.test_estate_project_contracts import ESTATE_URL, _estate_available

FIXTURE = Path(__file__).parent / "fixtures" / "estate_session_runs.json"

#: The live value of ``agents.estate_judge.session_run_window_hours``,
#: passed explicitly for ``test_estate_surface_payloads.py``'s reason: a
#: window moved in ``config.yaml`` must not silently change what these
#: tests assert about a payload recorded against the old one.
WINDOW_HOURS = 22.0


def _doc() -> dict[str, Any]:
    return json.loads(FIXTURE.read_text())


def scenario(name: str) -> dict[str, Any]:
    return _doc()[name]


def _by_repo(judgements) -> dict[str | None, Any]:
    return {j.details["repo"]: j for j in judgements}


class TestTheFixtureSaysWhereItCameFrom:
    def test_every_block_names_its_box_its_time_and_that_nothing_was_written(self):
        blocks = [v for k, v in _doc().items() if k.startswith("_provenance")]
        assert len(blocks) == 2
        for block in blocks:
            assert block["box"] and block["captured_at"]
            assert "no write" in block["method"], block["method"]

    def test_every_scenario_is_claimed_by_exactly_one_block(self):
        doc = _doc()
        blocks = [v for k, v in doc.items() if k.startswith("_provenance")]
        claimed = [name for block in blocks for name in block["applies_to"]]
        assert sorted(claimed) == sorted(set(claimed))
        assert set(claimed) == {k for k in doc if not k.startswith("_provenance")}

    def test_the_recorded_rows_cover_all_seven_outcomes(self):
        """The four the judge leaves alone are in the payload on purpose:
        a judge that raised on ``waiting`` would page the owner for every
        pull request a run opened for him."""
        outcomes = {r["outcome"] for r in scenario("nine_ended_runs")["runs"]}
        assert outcomes == {
            "merged", "waiting", "no_change", "failed", "hung", "out_of_usage", "skipped",
        }


class TestTheRecordedPayload:
    def test_the_three_outcomes_inside_the_window_are_raised_one_row_per_run(self):
        out = judge_session_runs(scenario("nine_ended_runs"), WINDOW_HOURS)

        assert {(j.details["repo"], j.details["outcome"]) for j in out} == {
            ("home-manager", "failed"),
            ("imbabots", "hung"),
            ("cv", "out_of_usage"),
            ("alfred", "failed"),  # a tap: §8.4 excludes no kind
        }
        assert len({j.title for j in out}) == 4

    def test_a_run_ended_outside_the_window_is_not_raised(self):
        out = judge_session_runs(scenario("nine_ended_runs"), WINDOW_HOURS)
        assert "dotfiles" not in _by_repo(out)

    def test_every_row_is_critical_and_marked_for_the_phone(self):
        for judgement in judge_session_runs(scenario("nine_ended_runs"), WINDOW_HOURS):
            assert judgement.severity == "critical"
            assert judgement.surface == "session_runs"
            assert judgement.details[ALERT_KIND_DETAIL] == SCHEDULED_SESSION_KIND

    def test_the_title_and_message_say_what_happened_and_where(self):
        runs = {r["repo"]: r for r in scenario("nine_ended_runs")["runs"]}
        out = _by_repo(judge_session_runs(scenario("nine_ended_runs"), WINDOW_HOURS))

        hung = out["imbabots"]
        assert hung.title == f"Scheduled session hung: imbabots ({runs['imbabots']['id'][:8]})"
        assert "reached its wall clock" in hung.message
        assert hung.details["run_id"] == runs["imbabots"]["id"]

        assert out["cv"].title.startswith("Scheduled session ran out of usage: cv (")
        assert "weekly bar" in out["cv"].message
        assert "a scheduled tap session" in out["alfred"].message.lower()
        assert runs["home-manager"]["branch"] in out["home-manager"].message

    def test_the_wire_as_it_stood_judges_nothing(self):
        assert judge_session_runs(scenario("live_2026_12_06"), WINDOW_HOURS) == []

    def test_a_second_pull_of_the_same_runs_gives_the_same_rows(self):
        """The agent's dedup is by title, so a run raised at one poll is
        held, not raised again, at the next — one page per run.  That
        holds only if the title and the sentence do not move between two
        pulls of the same row, and nothing in either is an age."""
        payload = scenario("nine_ended_runs")
        an_hour_on = datetime.fromisoformat(payload["generated_at"]) + timedelta(hours=1)
        later = {**payload, "generated_at": an_hour_on.isoformat()}
        first = judge_session_runs(payload, WINDOW_HOURS)
        second = judge_session_runs(later, WINDOW_HOURS)
        assert [(j.title, j.message) for j in first] == [(j.title, j.message) for j in second]


def _one(outcome: str = "failed", ended_at: Any = "2026-12-06T11:00:00+00:00", **row):
    return {
        "id": "abcdef12-0000-4000-8000-000000000000",
        "kind": "coding",
        "repo": "home-manager",
        "outcome": outcome,
        "ended_at": ended_at,
        **row,
    }


def _payload(*runs, generated_at: Any = "2026-12-06T12:00:00+00:00"):
    return {"runs": list(runs), "generated_at": generated_at, "truncated": False}


class TestTheWindow:
    """Rule 1: an outcome is an event, held for a window and let go."""

    @pytest.mark.parametrize(
        ("ended_at", "judged"),
        [
            ("2026-12-05T14:00:00+00:00", True),  # exactly 22 h: still inside
            ("2026-12-05T13:59:59+00:00", False),
        ],
    )
    def test_the_edge(self, ended_at, judged):
        out = judge_session_runs(_payload(_one(ended_at=ended_at)), WINDOW_HOURS)
        assert bool(out) is judged

    @pytest.mark.parametrize("generated_at", [None, "", "yesterday", "2026-12-06T12:00:00"])
    def test_an_unreadable_payload_clock_judges_every_row(self, generated_at):
        """Rule 3: dropping the rows would empty ``current`` on a surface
        that was read, and the sweep would close every open session row
        as if it had cleared."""
        old = _one(ended_at="2026-11-01T00:00:00+00:00")
        out = judge_session_runs(_payload(old, generated_at=generated_at), WINDOW_HOURS)
        assert len(out) == 1

    @pytest.mark.parametrize("ended_at", [None, "", "soon", "2026-12-06T11:00:00"])
    def test_an_unreadable_row_clock_judges_the_row(self, ended_at):
        out = judge_session_runs(_payload(_one(ended_at=ended_at)), WINDOW_HOURS)
        assert len(out) == 1

    def test_truncated_is_not_a_fault(self):
        """Half-hourly ``skipped`` rows fill the 500-row cap; the cut
        list is still newest first, so the window is whole."""
        payload = {**_payload(_one()), "truncated": True}
        assert len(judge_session_runs(payload, WINDOW_HOURS)) == 1


class TestTheRowClosesBeforeTheDesksReminder:
    """The window exists so a failed run's row is gone before
    ``reminder_hours`` restates it.  At 24 it was not: the hourly pull
    drops the row at the first poll past the window, which was exactly
    24 hours after the raise, a dead heat with the reminder."""

    @staticmethod
    def _hours_held(window: float, raised_after_end_min: int, phase_min: int) -> float:
        """Hours from the raise to the first hourly poll that judges nothing.

        ``phase_min`` shifts every poll after the raise, as a daemon
        restart inside the day does (its first run comes 60 s after the
        start, then hourly)."""
        end = datetime(2026, 12, 6, 12, 0).astimezone()
        raised = end + timedelta(minutes=raised_after_end_min)
        run = _one(ended_at=end.isoformat())
        k = 0
        while True:
            k += 1
            poll = raised + timedelta(hours=k, minutes=phase_min)
            if not judge_session_runs(_payload(run, generated_at=poll.isoformat()), window):
                return (poll - raised).total_seconds() / 3600

    @pytest.mark.parametrize("raised_after_end_min", [0, 1, 30, 59])
    @pytest.mark.parametrize("phase_min", [0, 1, 30, 59])
    def test_at_the_shipped_window_the_row_closes_inside_23_hours(
        self, raised_after_end_min, phase_min
    ):
        held = self._hours_held(WINDOW_HOURS, raised_after_end_min, phase_min)
        assert held < 23 + 1e-9

    def test_at_24_it_was_a_dead_heat_with_the_reminder(self):
        """The defect, driven: kept so the reason for 22 is reproducible."""
        assert self._hours_held(24.0, 1, 0) == 24.0

    def test_the_shipped_files_keep_two_hours_between_them(self):
        config = yaml.safe_load(Path("config.yaml").read_text())
        window = config["agents"]["estate_judge"]["session_run_window_hours"]
        assert window == WINDOW_HOURS
        for speaker in ("desktop", "tray"):
            reminder = config["notifications"][speaker]["reminder_hours"]
            assert reminder == 0 or window + 2 <= reminder, speaker


class TestWhatIsNotJudged:
    @pytest.mark.parametrize("outcome", ["merged", "waiting", "no_change", "skipped", None])
    def test_the_other_outcomes_and_a_live_run(self, outcome):
        assert judge_session_runs(_payload(_one(outcome=outcome)), WINDOW_HOURS) == []

    def test_a_row_with_no_id_cannot_be_one_row_per_run(self):
        assert judge_session_runs(_payload(_one(id=None)), WINDOW_HOURS) == []

    @pytest.mark.parametrize("payload", [{}, {"runs": None}, {"runs": ["x", 3]}])
    def test_a_shape_it_does_not_know_raises_nothing(self, payload):
        assert judge_session_runs(payload, WINDOW_HOURS) == []

    def test_the_judged_set_is_the_owners_three(self):
        assert JUDGED_SESSION_OUTCOMES == ("failed", "hung", "out_of_usage")


class TestTheTitle:
    def test_a_run_with_no_repository_still_has_a_title(self):
        assert session_run_title("failed", None, "abcdef1234") == (
            "Scheduled session failed: no repository (abcdef12)"
        )

    def test_its_pattern_is_the_surfaces_own(self):
        assert SURFACE_TITLE_PATTERNS["session_runs"] == ("Scheduled session %",)


# ── The live half ────────────────────────────────────────────────────


@pytest.mark.box
@pytest.mark.skipif(
    not _estate_available(), reason=f"estate-manager ({ESTATE_URL}) unreachable"
)
class TestTheKeysTheJudgeReadsAreStillServed:
    """Producer drift, which the fixture cannot catch.  Every read in the
    judge is a ``.get()``, so a renamed key does not raise: it judges
    nothing, which is also the right answer on most days."""

    def _runs(self) -> dict[str, Any]:
        response = httpx.get(
            f"{ESTATE_URL}/api/estate/sessions/runs?live=false&limit=500", timeout=10.0
        )
        response.raise_for_status()
        return response.json()

    @pytest.mark.premise
    def test_the_route_serves_at_least_one_ended_run(self):
        """The row-key comparison below means something only with a row
        to compare.  The record held one on 2026-12-06, a manual firing
        that skipped; an empty record would make that test a loop with
        no body."""
        assert self._runs()["runs"], "the estate's session record holds no ended run"

    def test_the_route_serves_the_recorded_envelope_and_run_keys(self):
        live = self._runs()
        recorded = scenario("nine_ended_runs")

        assert set(live) == set(recorded)
        assert set(live["runs"][0]) == set(recorded["runs"][0])

    def test_the_invariants_still_count_the_three_outcomes(self):
        response = httpx.get(f"{ESTATE_URL}/api/estate/sessions/invariants", timeout=10.0)
        response.raise_for_status()
        assert set(JUDGED_SESSION_OUTCOMES) <= set(response.json()["by_outcome"])

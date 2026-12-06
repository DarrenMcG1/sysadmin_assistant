"""The judging swap's rules, exercised against literals.

The estate manager publishes and never acts (its ADR-0003, ADR-0004 §6);
this repository judges.  These tests cover
:mod:`sysadmin.estate.judgements`, which is pure by construction — no
database, no HTTP, no clock — precisely so the rules can be pinned
without 8400 running.

**That is not a convenience here, it is the only option for half of
them.**  ``GET /api/projects/attention`` has answered ``{"health": [],
"nudges": []}`` every time anyone has looked, and the estate's own suite
asserts exactly that (``test_nudges_are_published_not_stored``).  The
populated shape has never been observed on either side of the seam, so
the payloads below are built from the producer's dataclass fields
(``estate_service/projects/nudges.py``) rather than from a capture.
``Nudge`` carries fields only — its wording properties were deleted by
estate-manager's ADR-0217 on 2026-09-30 (``SNAG-ESTATE-002``) — so a
nudge's title and message are this repository's to build, from those
fields.

Live values used below, read from 8400 on 2026-08-13:

- ``/api/projects/invariants`` — 1 scan, manual, 10.2 h old,
  ``sources_unreachable: ["services endpoint unreachable: HTTPStatusError"]``
- ``/api/audit/invariants`` — 3 audits, 10 findings (2 ports, 8 collation),
  0 checks errored
- ``/api/queue/invariants`` — depth 0, ``dropped_total`` 1, ``grants_total`` 2
"""

import json
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from sysadmin.core.text import TRUNCATION_MARKER
from sysadmin.estate.judgements import (
    CHECK_ERROR_CHARS,
    DEFAULT_SEVERITY,
    ERRORED_REASONS_LISTED,
    FLOOR_OVER_THRESHOLD,
    FLOOR_UNREADABLE,
    FLOOR_UNSAMPLED,
    FLOOR_WOULD_GRANT,
    GPU_FLOOR_KEY,
    HEALTH_ROLLUP_TITLE,
    JUDGED_AUDIT_CHECKS,
    JUDGED_AUDIT_SEVERITY,
    MANIFEST_REASON_CHARS,
    MANIFEST_ROLLUP_TITLE,
    NEXT_ACTION_CHARS,
    NUDGE_ROLLUP_TITLE,
    PORTS_CHECK,
    SURFACE_TITLE_PATTERNS,
    TRANSIENT_HOLDER_SEVERITY,
    VRAM_CLEAR,
    VRAM_FLOOR_KEY,
    VRAM_HOLDS,
    VRAM_STATES,
    WIRING_CHECK,
    judge_attention,
    judge_audit_findings,
    judge_audit_invariants,
    judge_audit_wiring,
    judge_hook_wiring,
    judge_projects_invariants,
    judge_queue_invariants,
    judge_session_runs,
    judge_settings_path,
)

HOUR = 3600.0

#: The live default for ``agents.estate_judge.attention_max_rows``.  Most
#: rules below are about one row's wording and do not care, so they take
#: it through :func:`attention`; the tests that *are* about the cap pass
#: their own and say so.
MAX_ROWS = 5


def attention(payload, max_rows: int = MAX_ROWS):
    return judge_attention(payload, max_rows)


def _recorded_attention():
    """The populated payload, produced by the producer's own dataclass.

    Provenance and the two forced thresholds are documented on
    ``tests/test_estate_project_contracts.py::TestRecordedAttention``,
    which owns the recording; this file consumes it.
    """
    path = Path(__file__).parent / "fixtures" / "estate_projects_attention.json"
    return json.loads(path.read_text())


def _nudges(count: int, *, severity: str = "info", days: int = 9):
    return [
        {
            "project_name": f"project-{n}",
            "days": days,
            "threshold": 7,
            "severity": severity,
            "next_action": "x",
            "at_window_edge": False,
        }
        for n in range(count)
    ]


def _refused(count: int, *, cause: str = "invalid"):
    return [
        {"tree": f"apps/project-{n}", "cause": cause, "reason": "status: Field required"}
        for n in range(count)
    ]


def _recorded_refusals():
    """The producer's own ``refused_manifests``, one tree per cause.

    Provenance is on
    ``tests/test_estate_project_contracts.py::TestRecordedRefusedManifests``.
    """
    fixture = Path(__file__).parent / "fixtures" / "estate_projects_attention_refused.json"
    return json.loads(fixture.read_text())


def _breaches(count: int):
    return [
        {"project": f"project-{n}", "score": 10, "threshold": 60, "status": "active"}
        for n in range(count)
    ]



def _like(pattern: str, value: str) -> bool:
    """SQL ``LIKE`` for the ``%``-only patterns used here."""
    return re.fullmatch(re.escape(pattern).replace("%", ".*"), value) is not None


def _scan(**overrides):
    """A healthy scan payload, shaped like the live one."""
    last = {
        "run_type": "timer",
        "started_at": "2026-08-13T04:30:00+00:00",
        "finished_at": "2026-08-13T04:30:02+00:00",
        "age_seconds": 2 * HOUR,
        "projects_scanned": 26,
        "undeclared": 9,
        "parse_failures": 0,
        "repos_skipped": 0,
        "sources_unreachable": [],
        "estate_written": True,
        "error": None,
    }
    last.update(overrides)
    return {"scans_total": 12, "last_scan": last}


def _audit(**overrides):
    last = {
        "run_type": "timer",
        "verdict": "findings",
        "started_at": "2026-08-13T05:03:00+00:00",
        "finished_at": "2026-08-13T05:03:01+00:00",
        "age_seconds": 2 * HOUR,
        "checks_run": 4,
        "checks_errored": 0,
        "findings_total": 10,
        "checks": {
            "ports": {"error": None, "status": "findings", "findings": 2},
            "seams": {"error": None, "status": "ok", "findings": 0},
            "pointers": {"error": None, "status": "ok", "findings": 0},
            "collation": {"error": None, "status": "findings", "findings": 8},
        },
        "publish_error": None,
        "error": None,
    }
    last.update(overrides)
    return {"audits_total": 3, "last_audit": last}


def _queue(**overrides):
    """The shape 8400 serves **today** — ADR-0077, estate message
    ``d1939cf7``.  ``waiting_reason`` and
    ``oldest_unexplained_wait_seconds`` are present and ``None``, which
    is what an idle queue looks like: nothing waiting, so nothing to
    explain."""
    payload = {
        "depth": 0,
        "oldest_waiting_seconds": None,
        "dropped_total": 1,
        "expired_total": 0,
        "grants_total": 2,
        "waiting_reason": None,
        "oldest_unexplained_wait_seconds": None,
        "active_lease": None,
    }
    payload.update(overrides)
    return payload


def _legacy_queue(**overrides):
    """The shape 8400 served before 2026-08-30, and the reason the
    fallback exists at all.

    The two discriminating keys are **absent**, not ``None``.  Every
    test that uses this is about a producer that cannot answer "was this
    wait explained", which is a different fact from one that answered
    "no"."""
    payload = _queue(**overrides)
    del payload["waiting_reason"]
    del payload["oldest_unexplained_wait_seconds"]
    return payload


def _starving(seconds=1200.0, reason="nothing_granted", **overrides):
    """A wait the producer says nothing explains."""
    return _queue(
        **{
            "depth": 1,
            "oldest_waiting_seconds": seconds,
            "oldest_unexplained_wait_seconds": seconds,
            "waiting_reason": reason,
            **overrides,
        }
    )


def titles(judgements):
    return {j.title for j in judgements}


# ---------------------------------------------------------------------------
# The scan
# ---------------------------------------------------------------------------


class TestTheScan:
    def test_a_healthy_scan_judges_nothing(self):
        assert judge_projects_invariants(_scan(), 26.0) == []

    def test_no_scan_on_record_is_its_own_judgement(self):
        out = judge_projects_invariants({"scans_total": 0, "last_scan": None}, 26.0)
        assert titles(out) == {"Estate scan never ran"}

    def test_no_scan_on_record_judges_only_that(self):
        """Every other rule reads ``last_scan``; without one they would
        all fire at once off missing keys, so the empty case returns
        early. Nine alerts for one fault is the pile-up in miniature."""
        out = judge_projects_invariants({"scans_total": 0, "last_scan": None}, 26.0)
        assert len(out) == 1

    def test_age_is_judged_against_the_configured_window(self):
        assert judge_projects_invariants(_scan(age_seconds=25 * HOUR), 26.0) == []
        out = judge_projects_invariants(_scan(age_seconds=27 * HOUR), 26.0)
        assert "Estate scan stale" in titles(out)

    def test_undeclared_is_never_judged(self):
        """9 of 26 repositories carry no .project.yaml and the estate
        scores them exactly like ``active``. It is a standing description
        of the estate, not a breach — a rule on it opens a row that stays
        open until somebody declares nine repositories they have chosen
        not to declare."""
        out = judge_projects_invariants(_scan(undeclared=26), 26.0)
        assert out == []

    def test_a_skipped_repository_is_judged(self):
        """``repos_skipped`` counts repositories whose analysis *threw*.
        A skipped repository writes no snapshot, so it vanishes from
        every project surface without being reported as gone."""
        out = judge_projects_invariants(_scan(repos_skipped=2), 26.0)
        assert "Estate scan skipped repositories" in titles(out)

    def test_parse_failures_are_judged(self):
        out = judge_projects_invariants(_scan(parse_failures=1), 26.0)
        assert "Estate scan parse failures" in titles(out)

    def test_unreachable_sources_make_one_row_and_name_themselves(self):
        """Rule 2: variable text never enters a title.

        ``sources_unreachable`` is free text ending in an exception class
        name, so a per-source title would open a second row for the same
        dead seam the day it fails with ``ConnectError`` instead of
        ``HTTPStatusError`` — a family that never deduplicates. One row;
        ``details['sources']`` names them, the rule ``journal.py``
        already applies to ``truncated_sources``."""
        live = "services endpoint unreachable: HTTPStatusError"
        variant = "services endpoint unreachable: ConnectError"

        first = judge_projects_invariants(_scan(sources_unreachable=[live]), 26.0)
        second = judge_projects_invariants(_scan(sources_unreachable=[variant]), 26.0)

        assert titles(first) == titles(second) == {"Estate scan could not reach sources"}
        assert first[0].details["sources"] == [live]
        assert second[0].details["sources"] == [variant]

    def test_two_unreachable_sources_still_make_one_row(self):
        out = judge_projects_invariants(
            _scan(sources_unreachable=["a unreachable", "b unreachable"]), 26.0
        )
        assert len(out) == 1
        assert out[0].details["count"] == 2

    def test_a_scan_that_wrote_no_estate_json_is_judged(self):
        out = judge_projects_invariants(_scan(estate_written=False), 26.0)
        assert "Estate scan did not write estate.json" in titles(out)

    def test_a_recorded_error_is_judged(self):
        out = judge_projects_invariants(_scan(error="boom"), 26.0)
        assert "Estate scan failed" in titles(out)
        assert "boom" in [j for j in out if j.title == "Estate scan failed"][0].message

    def test_a_scan_with_no_finish_is_judged(self):
        out = judge_projects_invariants(_scan(finished_at=None), 26.0)
        assert "Estate scan did not finish" in titles(out)

    def test_everything_is_warning(self):
        out = judge_projects_invariants(
            _scan(age_seconds=99 * HOUR, parse_failures=3, error="x"), 26.0
        )
        assert out
        assert {j.severity for j in out} == {DEFAULT_SEVERITY} == {"warning"}


# ---------------------------------------------------------------------------
# Attention — the half where this repository is a delivery path
# ---------------------------------------------------------------------------


class TestAttention:
    def test_an_empty_payload_judges_nothing(self):
        """The live answer today, and the only one anyone has seen."""
        assert attention({"health": [], "nudges": []}) == []

    def test_a_health_breach_is_one_warning_row(self):
        out = attention(
            {
                "health": [
                    {
                        "project": "imbabots",
                        "score": 30,
                        "threshold": 40,
                        "status": "active",
                    }
                ],
                "nudges": [],
            }
        )
        assert titles(out) == {"Project imbabots health breach"}
        assert out[0].severity == "warning"
        assert out[0].details["score"] == 30

    def test_a_health_breach_never_reaches_critical(self):
        """``critical`` breaks through the DND windows by configuration
        and is the only severity the tray renders non-transient. A
        repository scoring low is a standing condition that can persist
        for weeks; it does not earn that."""
        out = attention(
            {"health": [{"project": "x", "score": 0, "threshold": 100}], "nudges": []}
        )
        assert out[0].severity != "critical"

    @pytest.mark.parametrize("severity", ["info", "warning", "critical"])
    def test_a_nudge_severity_is_taken_verbatim(self, severity):
        """The estate computed it on the ladder that was ported there
        with the domain. Re-deriving it here would be two
        implementations of one ladder in two repositories — the
        copy-drift the estate manager exists to remove."""
        out = attention(
            {
                "health": [],
                "nudges": [
                    {
                        "project_name": "alfred",
                        "days": 9,
                        "threshold": 7,
                        "severity": severity,
                        "next_action": "Wire the thing",
                        "at_window_edge": False,
                    }
                ],
            }
        )
        assert out[0].severity == severity
        assert out[0].details["severity_source"] == "estate"

    def test_an_unknown_severity_falls_back_rather_than_writing_it(self):
        """``alerts`` has a CHECK constraint on severity. A producer
        typo would otherwise be a CheckViolationError that takes the
        whole run's transaction with it."""
        out = attention(
            {
                "health": [],
                "nudges": [{"project_name": "a", "days": 9, "threshold": 7, "severity": "loud"}],
            }
        )
        assert out[0].severity == DEFAULT_SEVERITY

    def test_the_window_edge_hedge_is_kept(self):
        """A streak reaching the edge of the retention window has an
        unknown true length. Restating it as exact is the small
        dishonesty the producer's own docstring refuses to commit."""
        payload = {
            "health": [],
            "nudges": [
                {
                    "project_name": "a",
                    "days": 10,
                    "threshold": 7,
                    "severity": "info",
                    "at_window_edge": True,
                    "next_action": "x",
                }
            ],
        }
        assert "at least 10 days" in attention(payload)[0].message

    def test_a_nudge_without_the_hedge_states_the_figure(self):
        payload = {
            "health": [],
            "nudges": [
                {
                    "project_name": "a",
                    "days": 10,
                    "threshold": 7,
                    "severity": "info",
                    "at_window_edge": False,
                    "next_action": "x",
                }
            ],
        }
        message = attention(payload)[0].message
        assert "at least" not in message
        assert "10 days" in message

    def test_an_entry_with_no_project_name_is_dropped(self):
        """The producer's contract, not ours. A row titled
        ``Project None health breach`` deduplicates against every other
        malformed entry and names nothing."""
        out = attention({"health": [{"score": 1, "threshold": 2}], "nudges": [{"days": 1}]})
        assert out == []


class TestRefusedManifests:
    """The third attention family (``SNAG-SVC-007``, estate ADR-0201 §5).

    For the trees that have never had a session, this row is the only
    path to the owner that a broken ``.project.yaml`` has (their §13).
    """

    def test_one_refused_tree_is_one_warning_row_titled_by_the_tree(self):
        out = attention({"health": [], "nudges": [], "refused_manifests": [
            {"tree": "archive/bsl-translator", "cause": "invalid",
             "reason": "decisions.0.reason: Field required"}
        ]})
        assert titles(out) == {"Project manifest archive/bsl-translator refused"}
        assert out[0].severity == DEFAULT_SEVERITY == "warning"
        assert out[0].details["cause"] == "invalid"
        assert out[0].details["manifest"] == "archive/bsl-translator/.project.yaml"
        assert "decisions.0.reason: Field required." in out[0].message

    def test_the_title_does_not_move_with_the_reason(self):
        """Rule 5: the reason changes with the typo. A half-fix that moves
        the error from line 7 to line 9 is the same fault, and a title
        carrying the reason would open a second row and toast twice."""
        first, second = (
            attention({"refused_manifests": [{"tree": "t", "cause": c, "reason": r}]})[0]
            for c, r in [("invalid", "line 7"), ("duplicate_id", "line 9")]
        )
        assert first.title == second.title

    def test_every_recorded_refusal_is_one_row(self):
        """Driven over the producer's own payload: one row per tree, the
        two ``duplicate_id`` halves included, because each names its own
        tree and either edit fixes both."""
        payload = _recorded_refusals()
        trees = [e["tree"] for e in payload["refused_manifests"]]
        out = attention(payload)
        assert sorted(j.title for j in out) == sorted(
            f"Project manifest {t} refused" for t in trees
        )
        assert {j.details["cause"] for j in out} == {
            "invalid", "duplicate_id", "unknown_supersedes"
        }

    def test_a_multiline_reason_is_one_line_in_the_message_and_whole_in_details(self):
        """The YAML shape is four lines ending in a caret aligned under a
        column. A notification body keeps neither, so the message
        flattens it; ``details`` keeps the column, which is information."""
        [yaml] = [
            e for e in _recorded_refusals()["refused_manifests"]
            if e["reason"].startswith("unreadable YAML")
        ]
        [row] = attention({"refused_manifests": [yaml]})
        assert "\n" not in row.message
        assert "line 7, column 12: change: archived ^." in row.message
        assert row.details["reason"] == yaml["reason"]

    def test_a_long_reason_is_cut_with_a_marker_and_whole_in_details(self):
        reason = "frobnicate: " + "word " * 100
        [row] = attention({"refused_manifests": [
            {"tree": "t", "cause": "invalid", "reason": reason}
        ]})
        assert TRUNCATION_MARKER in row.message
        assert len(row.message) < len(reason)
        assert row.details["reason"] == reason
        assert MANIFEST_REASON_CHARS < len(reason)

    def test_an_absent_key_judges_nothing(self):
        """The 2026-08-16 recording's shape. Not health — the live half of
        the contract test is what makes the key's absence loud."""
        assert attention({"health": [], "nudges": []}) == []

    def test_an_entry_with_no_tree_is_dropped(self):
        """``Project manifest None refused`` would deduplicate every
        malformed entry into one row naming nothing."""
        assert attention({"refused_manifests": [{"cause": "invalid"}, "x", None]}) == []

    def test_one_past_the_cap_collapses_naming_every_tree(self):
        out = attention({"refused_manifests": _refused(MAX_ROWS + 1)})
        assert titles(out) == {MANIFEST_ROLLUP_TITLE}
        assert out[0].details["refused_count"] == MAX_ROWS + 1
        assert out[0].details["trees"] == sorted(
            f"apps/project-{n}" for n in range(MAX_ROWS + 1)
        )
        assert out[0].severity == DEFAULT_SEVERITY

    def test_at_the_cap_every_tree_keeps_its_own_row(self):
        out = attention({"refused_manifests": _refused(MAX_ROWS)})
        assert len(out) == MAX_ROWS
        assert MANIFEST_ROLLUP_TITLE not in titles(out)

    def test_the_three_families_collapse_independently(self):
        """Rule 1's reason, for a third producer: the partial load fails
        separately from the scorer and from the streak query."""
        out = attention({
            "health": _breaches(MAX_ROWS + 1),
            "nudges": _nudges(1),
            "refused_manifests": _refused(2),
        })
        assert titles(out) == {
            HEALTH_ROLLUP_TITLE,
            "Project project-0 next action idle",
            "Project manifest apps/project-0 refused",
            "Project manifest apps/project-1 refused",
        }


class TestAttentionAgainstAPopulatedPayload:
    """The first exercise of these rules against real data (Session 52).

    ``SNAG-ESTATE-002``'s closing paragraph: every rule in ``TestAttention``
    above is pinned against a dict literal written by the same hand that
    wrote the consumer, because ``/api/projects/attention`` has answered
    ``{"health": [], "nudges": []}`` on all four occasions anyone has
    looked.  A literal cannot express volume or length, and both turned
    out to be wrong.
    """

    def test_the_recording_lands_on_both_sides_of_the_cap(self):
        """31 rows and 31 tray fingerprints from one hourly poll, before
        the cap existed — and the recording splits them without being
        made to.  26 breaches is the estate's whole scored population
        arriving at once, which is the arithmetic being wrong; 5 nudges
        is its whole *eligible* population, which is a fortnight away
        from the box.  One collapses and the other does not, in the same
        payload, which is the independence rule as data rather than as
        an argument."""
        payload = _recorded_attention()
        assert len(payload["health"]) == 26
        assert len(payload["nudges"]) == 5

        out = attention(payload)
        assert len(out) == 1 + 5
        assert HEALTH_ROLLUP_TITLE in titles(out)
        assert NUDGE_ROLLUP_TITLE not in titles(out)
        assert "Project sysadmin_assistant next action idle" in titles(out)

    def test_every_project_is_still_named_in_details(self):
        """A roll-up is only defensible because nothing is lost — it
        moves the names out of the titles, it does not drop them."""
        rows = {j.title: j for j in attention(_recorded_attention())}
        rollup = rows[HEALTH_ROLLUP_TITLE]
        assert len(rollup.details["projects"]) == 26
        assert "sysadmin_assistant" in rollup.details["projects"]
        # Scalars per project, so two runs can be diffed — the block is
        # evidence for the count, not a copy of the rows it replaced.
        assert rollup.details["scores"]["PersonalAssistant-auto"] == 50

    def test_no_recorded_message_runs_past_a_notification(self):
        """Measured before the cut: the live actions on this estate reach
        469 characters, and ``sysadmin_tray.notifications`` appends
        ``alert.message`` to a notification body verbatim."""
        out = attention(_recorded_attention(), max_rows=99)
        longest = max(len(j.message) for j in out)
        assert longest < 250, longest

    def test_a_cut_action_is_marked_and_kept_whole_in_details(self):
        """``SNAG-BRIEF-002``'s rule, which this family was not applying:
        a cut nothing marks is indistinguishable from a sentence that
        happened to end there."""
        payload = _recorded_attention()
        action = payload["nudges"][2]["next_action"]
        assert len(action) > NEXT_ACTION_CHARS

        row = next(j for j in attention(payload, max_rows=99) if "idle" in j.title)
        assert TRUNCATION_MARKER in row.message
        assert row.details["next_action"] in {n["next_action"] for n in payload["nudges"]}
        assert len(row.details["next_action"]) > NEXT_ACTION_CHARS

    def test_a_short_action_is_not_marked(self):
        row = attention({"health": [], "nudges": _nudges(1)})[0]
        assert TRUNCATION_MARKER not in row.message
        assert row.message.endswith(": x")


class TestTheAttentionCap:
    """A shape guard, not a tolerance — ``judge_audit_findings`` rule 2
    one surface over.  Twenty-six repositories do not go bad between two
    hourly polls; a threshold moved in the estate's config.yaml does
    exactly that to all of them at once."""

    def test_at_the_cap_every_project_keeps_its_own_row(self):
        """A roll-up cannot name anything (Session 46), so the individual
        rows survive for as long as there are few enough of them."""
        out = attention({"health": _breaches(MAX_ROWS), "nudges": []})
        assert len(out) == MAX_ROWS
        assert HEALTH_ROLLUP_TITLE not in titles(out)

    def test_one_past_the_cap_collapses(self):
        out = attention({"health": _breaches(MAX_ROWS + 1), "nudges": []})
        assert titles(out) == {HEALTH_ROLLUP_TITLE}
        assert out[0].details["breach_count"] == MAX_ROWS + 1
        assert out[0].details["max_rows"] == MAX_ROWS

    def test_the_two_families_collapse_independently(self):
        """Separate producers inside the estate — a score against a
        threshold, and a streak against a schedule.  They fail
        separately, and collapsing the working half because the other
        one broke would hide the half that still names its projects."""
        out = attention({"health": _breaches(MAX_ROWS + 1), "nudges": _nudges(2)})
        assert titles(out) == {
            HEALTH_ROLLUP_TITLE,
            "Project project-0 next action idle",
            "Project project-1 next action idle",
        }

    def test_a_rollup_takes_the_loudest_rung_it_swallows(self):
        """Collapsing rows must not also quieten them.  ``info`` is below
        ``tray.notify_min_severity`` on this box, so an escalated nudge
        folded into an ``info`` row would make the fix for noise the
        reason the one entry that earned a toast never got one."""
        nudges = _nudges(MAX_ROWS, severity="info") + _nudges(1, severity="warning")
        out = attention({"health": [], "nudges": nudges})
        assert titles(out) == {NUDGE_ROLLUP_TITLE}
        assert out[0].severity == "warning"

    def test_a_rollup_of_quiet_nudges_stays_quiet(self):
        """The other half of the same rule: loudest-it-swallows, not
        loud-because-there-are-many.  Volume is not severity."""
        out = attention({"health": [], "nudges": _nudges(MAX_ROWS + 1, severity="info")})
        assert out[0].severity == "info"

    def test_the_health_rollup_is_one_rung_like_the_rows_it_replaces(self):
        out = attention({"health": _breaches(MAX_ROWS + 1), "nudges": []})
        assert out[0].severity == DEFAULT_SEVERITY != "critical"

    def test_a_malformed_entry_is_dropped_before_the_count(self):
        """Otherwise the producer serving one broken row is what tips a
        family into collapsing — the count would be measuring the
        payload's length rather than the number of faults."""
        health = _breaches(MAX_ROWS) + [{"score": 1, "threshold": 2}]
        out = attention({"health": health, "nudges": []})
        assert len(out) == MAX_ROWS
        assert HEALTH_ROLLUP_TITLE not in titles(out)


# ---------------------------------------------------------------------------
# The audit — its invariants, never its findings
# ---------------------------------------------------------------------------


class TestTheAudit:
    def test_a_healthy_audit_judges_nothing(self):
        assert judge_audit_invariants(_audit(), 26.0) == []

    def test_findings_are_never_judged(self):
        """Rule 3, and the concrete reason: 8 of today's 10 findings are
        stale collation versions, which ``monitor/collation.py`` already
        holds eight open rows for. A rule on the total would announce
        this service's own alerts a second time through another
        producer — and the rest are conformance breaches in other
        repositories, which the estate rules send to those repositories'
        own ADR processes."""
        assert judge_audit_invariants(_audit(findings_total=500), 26.0) == []

    def test_a_stale_audit_reports_findings_without_alerting_on_them(self):
        out = judge_audit_invariants(_audit(age_seconds=30 * HOUR), 26.0)
        assert titles(out) == {"Estate audit stale"}
        assert out[0].details["findings_total"] == 10

    def test_an_errored_check_is_judged_and_named(self):
        """A check that errored produced no finding, so the audit's
        clean-looking result for that dimension is unjudged rather than
        clear — ``_resolve_recovered``'s ``error``-versus-``skipped``
        distinction."""
        checks = _audit()["last_audit"]["checks"]
        checks["ports"] = {"error": "boom", "status": "error", "findings": 0}
        out = judge_audit_invariants(
            _audit(checks_errored=1, checks=checks, findings_total=8), 26.0
        )
        assert titles(out) == {"Estate audit checks errored"}
        assert out[0].details["errored_checks"] == ["ports"]

    def test_the_row_no_longer_says_why_a_check_errored(self):
        """The message named a **cause** until 2026-09-09 and the payload
        carries none.

        Estate ADR-0140 made a ``settings.json`` that is present,
        readable and broken set ``CheckResult.error``, so *"nothing
        looked"* became false for exactly that case — and this family
        fires at ``tray.notify_min_severity``, so the wrong sentence
        would have become audible the morning their commit landed.
        Falsified against the retired wording, which the fixture below
        reproduces verbatim.
        """
        checks = _audit()["last_audit"]["checks"]
        checks["wiring"] = {
            "status": "error",
            "findings": 0,
            "error": (
                "~/.claude/settings.json is present and readable but is not "
                "valid JSON (Unterminated string starting at: line 671), so "
                "the declarations below cannot be compared against anything"
            ),
            "inputs": {"settings_file": {"path": "/home/gaddi/.claude/settings.json"}},
        }
        out = judge_audit_invariants(_audit(checks_errored=1, checks=checks), 26.0)

        assert "nothing looked" not in out[0].message
        assert "did not complete" in out[0].message

    def test_the_producers_own_reason_is_named_rather_than_classified(self):
        """The reason was fetched here for its truthiness and thrown
        away — ``SNAG-UNITS-004``'s defect, and
        :func:`judge_queue_invariants` rule 4's remedy."""
        checks = _audit()["last_audit"]["checks"]
        checks["ports"] = {
            "status": "error",
            "findings": 0,
            "error": "could not read the port registry document",
        }
        out = judge_audit_invariants(_audit(checks_errored=1, checks=checks), 26.0)

        assert "ports reported: could not read the port registry document." in out[0].message
        assert out[0].details["check_errors"] == {
            "ports": "could not read the port registry document"
        }

    def test_above_the_cap_the_message_stops_naming_reasons(self):
        """:func:`judge_attention` rule 1 a third time: **most of the
        audit's checks can error**, so a mass of them at once is *the
        audit failing* rather than that many dimensions each with
        something to say.  Every reason is still in ``details``, whole —
        the caps are about a notification body and ``details`` is not
        one.  The figures are retired rather than refreshed: this test
        drives the cap, which is a property of the message and not of the
        audit's cardinality (``SNAG-DOCS-030``)."""
        checks = _audit()["last_audit"]["checks"]
        for name in list(checks)[: ERRORED_REASONS_LISTED + 1]:
            checks[name] = {"status": "error", "findings": 0, "error": f"{name} broke"}
        errored = ERRORED_REASONS_LISTED + 1
        out = judge_audit_invariants(_audit(checks_errored=errored, checks=checks), 26.0)

        assert "reported:" not in out[0].message
        assert "details.check_errors" in out[0].message
        assert len(out[0].details["check_errors"]) == errored
        for name, text in out[0].details["check_errors"].items():
            assert text == f"{name} broke"

    def test_a_long_reason_is_cut_in_the_message_and_whole_in_details(self):
        """The cap is a **backstop**, not a reading budget, and the cut
        it makes is the wrong-shaped one — a reason opens with the path
        and closes with the cause, so a head-truncation keeps the file
        and drops the fault.  That is why ``details`` is the authority
        and why :data:`CHECK_ERROR_CHARS` sits above everything the
        producer can be seen to compose."""
        reason = "~/.claude/settings.json is broken because " + "reasons " * 80
        checks = _audit()["last_audit"]["checks"]
        checks["ports"] = {"status": "error", "findings": 0, "error": reason}
        out = judge_audit_invariants(_audit(checks_errored=1, checks=checks), 26.0)

        assert len(reason) > CHECK_ERROR_CHARS
        assert TRUNCATION_MARKER in out[0].message
        assert reason not in out[0].message
        assert out[0].details["check_errors"]["ports"] == reason

    def test_a_check_counted_errored_with_no_reason_is_still_counted(self):
        """``checks_errored`` is the producer's own integer and the
        reasons are read from a second field, so the two can disagree —
        an older stored row, or a producer that stops publishing the
        prose.  Zero-because-blind must not read as zero-because-clean,
        so the count leads and ``unnamed`` says the payload named
        nobody."""
        out = judge_audit_invariants(_audit(checks_errored=2, checks={}), 26.0)

        assert "2 of 4 audit checks errored" in out[0].message
        assert "(unnamed)" in out[0].message
        assert out[0].details["errored_checks"] == []
        assert out[0].details["check_errors"] == {}

    def test_a_publish_failure_is_judged_separately_from_a_run_failure(self):
        """Findings computed but not published is a different fault from
        an audit that did not run: the findings are still served at
        /api/audit/findings, so the remedy differs."""
        out = judge_audit_invariants(_audit(publish_error="mqtt down"), 26.0)
        assert titles(out) == {"Estate audit publish failed"}

    def test_no_audit_on_record_is_its_own_judgement(self):
        out = judge_audit_invariants({"audits_total": 0, "last_audit": None}, 26.0)
        assert titles(out) == {"Estate audit never ran"}
        assert len(out) == 1


# ---------------------------------------------------------------------------
# The queue — gauges only
# ---------------------------------------------------------------------------


class TestTheQueue:
    def test_an_idle_queue_judges_nothing(self):
        """The live payload today: depth 0, one historical drop."""
        assert judge_queue_invariants(_queue(), 3, 900.0) == []

    @pytest.mark.parametrize("field", ["dropped_total", "expired_total", "grants_total"])
    def test_a_cumulative_total_is_never_judged(self, field):
        """Rule 1, and the most important test in this file.

        These are ``count(*)`` over the whole ``gpu_leases`` table —
        lifetime values that only ever rise. A ``> 0`` rule raises a row
        no future state can clear, which is ``redis unreachable``'s
        6,283 rows, ``Critical disk usage on /``'s 13,971 and the
        Bluetooth storm's 598,091 arriving by a fourth route.
        ``dropped_total`` is already 1 on the live queue, so the naive
        rule would have raised an immortal row on its first run."""
        assert judge_queue_invariants(_queue(**{field: 10_000}), 3, 900.0) == []

    def test_depth_is_judged(self):
        out = judge_queue_invariants(_queue(depth=5), 3, 900.0)
        assert titles(out) == {"Estate queue backlog"}

    def test_depth_at_the_threshold_is_not_a_breach(self):
        assert judge_queue_invariants(_queue(depth=3), 3, 900.0) == []

    def test_the_oldest_unexplained_wait_is_judged(self):
        out = judge_queue_invariants(_starving(1200.0), 3, 900.0)
        assert titles(out) == {"Estate queue starved"}
        assert out[0].details["wait_gauge"] == "unexplained"

    def test_a_null_wait_is_not_a_breach(self):
        """``NULL`` is what the producer's ``min(...) FILTER`` returns
        when nothing is waiting — an empty queue, not an unknown one."""
        assert judge_queue_invariants(_queue(oldest_waiting_seconds=None), 3, 0.0) == []

    def test_the_totals_are_carried_as_evidence(self):
        """Not judged, but not discarded either: a human comparing two
        runs can see a change this module cannot."""
        out = judge_queue_invariants(_queue(depth=9), 3, 900.0)
        assert out[0].details["dropped_total"] == 1
        assert out[0].details["grants_total"] == 2


class TestTheWaitThatIsExplained:
    """Estate message ``d1939cf7`` / their ADR-0076 and ADR-0077.

    Their weekly review now takes a GPU lease instead of sampling a
    counter, so it queues behind ``venture-enrich-nightly`` every Monday
    05:30 and waits 915-1038 s — over this repository's 900 s threshold
    every time, for a cause the "Estate queue starved" message does not
    name and cannot: the queue working exactly as designed.
    """

    def test_the_monday_wait_is_not_starvation(self):
        """The founding case, at the top of the measured band.

        ``oldest_waiting_seconds`` is 1038 and over threshold; the
        producer says a declared holder explains it, and this judges
        nothing. Before 2026-08-30 it judged a row every Monday."""
        payload = _queue(
            depth=1,
            oldest_waiting_seconds=1038.0,
            oldest_unexplained_wait_seconds=None,
            waiting_reason="behind_holder",
        )
        assert payload["oldest_waiting_seconds"] > 900.0
        assert judge_queue_invariants(payload, 3, 900.0) == []

    def test_the_threshold_did_not_move(self):
        """Raising 900 was the other candidate and is refused in the
        docstring: at a bigger number the gauge still cannot tell a
        normal Monday from a stuck queue. So the same 900 that swallows
        the Monday must still catch an unexplained wait one second over
        it."""
        assert judge_queue_invariants(_starving(900.5), 3, 900.0)
        assert judge_queue_invariants(_starving(900.0), 3, 900.0) == []

    def test_the_mask_is_read_and_never_recomputed(self):
        """``waiting_reason == "behind_holder"`` plus the raw gauge
        reconstructs the masked number, and reconstructing it here would
        be a second implementation of the producer's derivation —
        ``SNAG-DB-003``'s shape.

        So an inconsistent payload is judged on the **field**, not on
        the reason: this one says ``behind_holder`` and still publishes
        an unexplained wait, and the row is raised. The estate owns that
        derivation; disagreeing with it silently is how two statements
        of one fact drift."""
        payload = _queue(
            depth=1,
            oldest_waiting_seconds=1200.0,
            oldest_unexplained_wait_seconds=1200.0,
            waiting_reason="behind_holder",
        )
        assert titles(judge_queue_invariants(payload, 3, 900.0)) == {
            "Estate queue starved"
        }

    def test_a_masked_wait_and_an_unpublished_one_are_not_the_same_fact(self):
        """``ports_checked``'s rule, and the whole of the fallback.

        Two payloads carrying the *same* ``oldest_waiting_seconds``.
        One has the discriminator and says the wait is explained; the
        other has no discriminator at all. ``payload.get(...)`` answers
        ``None`` for both. Masked means looked-at-and-explained; absent
        means not asked, and answering it with silence retires this
        family the day the estate rolls back."""
        masked = _queue(
            depth=1,
            oldest_waiting_seconds=1038.0,
            oldest_unexplained_wait_seconds=None,
            waiting_reason="behind_holder",
        )
        absent = _legacy_queue(depth=1, oldest_waiting_seconds=1038.0)
        assert masked["oldest_waiting_seconds"] == absent["oldest_waiting_seconds"]
        assert masked.get("oldest_unexplained_wait_seconds") is None
        assert absent.get("oldest_unexplained_wait_seconds") is None

        assert judge_queue_invariants(masked, 3, 900.0) == []
        out = judge_queue_invariants(absent, 3, 900.0)
        assert titles(out) == {"Estate queue starved"}

    def test_the_fallback_row_says_which_gauge_it_read(self):
        """A row that fell back must not claim a discrimination the
        producer did not supply — in ``details`` for a machine and in
        the message for the human the toast reaches."""
        out = judge_queue_invariants(
            _legacy_queue(depth=1, oldest_waiting_seconds=1038.0), 3, 900.0
        )
        assert out[0].details["wait_gauge"] == "total"
        assert "oldest_unexplained_wait_seconds" in out[0].message
        assert "cannot be ruled out" in out[0].message

    @pytest.mark.parametrize(
        "reason,phrase",
        [
            ("holder_overdue", "past its hold deadline"),
            ("nothing_granted", "Nothing holds a lease"),
        ],
    )
    def test_the_reason_is_named_because_the_producer_names_it(self, reason, phrase):
        """The old message posed a disjunction. ``waiting_reason``
        answers it, and leaving it unread is ``SNAG-UNITS-004``'s defect
        — under-reading a field the producer had already filled in.

        These two are exactly the disjunction's two limbs, which is why
        the sentence stays true: they are the only reasons that can
        still reach a row."""
        out = judge_queue_invariants(_starving(1200.0, reason=reason), 3, 900.0)
        assert phrase in out[0].message
        assert "Either a holder never released" not in out[0].message
        assert out[0].details["waiting_reason"] == reason

    def test_an_unrecognised_reason_is_not_rendered(self):
        """The vocabulary is the estate's. A fourth value means the
        producer has moved, and naming it from a guess is the
        ``subject`` fallback ``_port_of`` refuses. It falls back to the
        disjunction, which is true of anything."""
        out = judge_queue_invariants(_starving(1200.0, reason="quota_exhausted"), 3, 900.0)
        assert "Either a holder never released" in out[0].message
        assert out[0].details["waiting_reason"] == "quota_exhausted"
        assert out[0].details["wait_gauge"] == "unexplained"

    def test_both_wait_numbers_are_carried_as_evidence(self):
        """The raw gauge is no longer judged and is still reported: it
        is how long the request had actually been queued, which is the
        figure a human takes to the arbiter."""
        details = judge_queue_invariants(_starving(1200.0), 3, 900.0)[0].details
        assert details["oldest_waiting_seconds"] == 1200.0
        assert details["oldest_unexplained_wait_seconds"] == 1200.0

    def test_the_title_did_not_move(self):
        """Rule 2 of the module docstring. The title is the identity key
        — dedup, the resolve and the tray's ``{severity}:{title}``
        fingerprint all read it — so changing the gauge behind it must
        not change it. A standing row raised before this sitting stays
        the same row."""
        out = judge_queue_invariants(_starving(1200.0), 3, 900.0)
        assert out[0].title == "Estate queue starved"

    def test_the_backlog_gauge_is_untouched(self):
        """``depth`` was not part of the change and must not have moved
        with it: a Monday wait behind a declared holder still backs the
        queue up, and that is still worth a row."""
        payload = _queue(
            depth=9,
            oldest_waiting_seconds=1038.0,
            oldest_unexplained_wait_seconds=None,
            waiting_reason="behind_holder",
        )
        assert titles(judge_queue_invariants(payload, 3, 900.0)) == {
            "Estate queue backlog"
        }


# ---------------------------------------------------------------------------
def _breach(port=8888, **overrides):
    """One ``breach`` finding in the shape 8400 actually serves.

    Field-for-field from a live capture on 2026-08-14, which matters
    because two of the keys this module reads (``standing_days``,
    ``age_truncated``) are not in estate-manager's ``Finding`` dataclass
    — its router computes them per response — so a payload built from
    the dataclass would silently omit them.
    """
    finding = {
        "check": "ports",
        "severity": "breach",
        "subject": f"port {port}",
        "summary": (
            f"port {port} is listening inside the registry's range but no row "
            "claims it; the next project to pick a port cannot see that this "
            "one is taken"
        ),
        "fingerprint": f"ports:port {port}:unclaimed_listener",
        "code": "unclaimed_listener",
        "detail": {"port": port},
        "observed_at": "2026-08-14T11:26:09.810417+00:00",
        "first_seen_at": "2026-08-12T14:18:12.245695+00:00",
        "standing_days": 2.0,
        "runs_observed": 12,
        "age_truncated": False,
    }
    finding.update(overrides)
    return finding


#: The live payload on 2026-08-14: one ``warn``, no breach.
_LIVE_WARN = {
    "check": "ports",
    "severity": "warn",
    "subject": "port 3300",
    "summary": (
        "port 3300 is claimed by venture-assistant but nothing is listening; "
        "the service is stopped, or the row should say dormant"
    ),
    "fingerprint": "ports:port 3300:claimed_but_silent",
    "code": "claimed_but_silent",
    "detail": {"port": 3300, "project": "venture-assistant", "role": "frontend"},
    "standing_days": 1.3,
    "runs_observed": 8,
    "age_truncated": True,
}



# The arbiter's reading as 8400 served it, 2026-09-22 15:31:46 +01:00, off
# the wire with no write.  Only ``percent`` and ``reading`` are varied
# below; the instant and the comparand are the producer's.
_FLOOR_READ_AT = "2026-09-22T15:31:46.422097+01:00"
_FLOOR_NOW = datetime(2026, 9, 22, 14, 32, 16, 422097, tzinfo=UTC)  # 30 s later


def _floor(percent=13, reading="sampled", threshold=25, read_at=_FLOOR_READ_AT):
    return {
        "percent": percent,
        "read_at": read_at,
        "threshold_percent": threshold,
        "reading": reading,
    }


def _judge_floor(payload):
    return judge_queue_invariants(payload, 3, 900.0, now=_FLOOR_NOW)


class TestTheFloorNamesTheLimb:
    """``nothing_granted`` had two causes and the message named both.

    estate message ``a3923a29`` (their ADR-0189) publishes the reading
    that decided it, with both operands and no verdict.  The verdict is
    made here, against the producer's own ``threshold_percent``, with
    the producer's own operator.
    """

    def test_a_reading_over_the_threshold_puts_the_fault_on_the_card(self):
        out = _judge_floor(_starving(gpu_floor=_floor(percent=39)))
        assert out[0].details["floor_verdict"] == FLOOR_OVER_THRESHOLD
        assert "39% against its own threshold of 25%" in out[0].message
        assert "declining on GPU load no lease declares" in out[0].message
        assert "tick loop has stopped" not in out[0].message

    def test_a_reading_under_the_threshold_puts_it_on_the_tick_loop(self):
        """The live reading of the sitting this was written in: 13 %
        against 25.  The arbiter grants on it, so a waiter nothing is
        granting to cannot be the card's doing."""
        out = _judge_floor(_starving(gpu_floor=_floor(percent=13)))
        assert out[0].details["floor_verdict"] == FLOOR_WOULD_GRANT
        assert "tick loop has stopped granting" in out[0].message
        assert "no lease declares" not in out[0].message

    def test_the_boundary_grants_because_the_arbiter_is_strictly_greater(self):
        """``Arbiter.tick`` refuses on ``busy > threshold``.  ``>=`` is
        the operator anyone types and it names the wrong limb here."""
        out = _judge_floor(_starving(gpu_floor=_floor(percent=25)))
        assert out[0].details["floor_verdict"] == FLOOR_WOULD_GRANT

    def test_the_comparand_is_the_producers_not_ours(self):
        """Same percent, the producer's threshold moved: the verdict
        follows the published number, whatever ``llm.gpu_busy_threshold``
        says on this side."""
        out = _judge_floor(_starving(gpu_floor=_floor(percent=39, threshold=40)))
        assert out[0].details["floor_verdict"] == FLOOR_WOULD_GRANT

    def test_an_unreadable_counter_is_one_the_arbiter_grants_on(self):
        out = _judge_floor(
            _starving(gpu_floor=_floor(percent=None, reading="unreadable"))
        )
        assert out[0].details["floor_verdict"] == FLOOR_UNREADABLE
        assert "counter unreadable" in out[0].message
        assert "tick loop has stopped granting" in out[0].message

    def test_a_null_reading_is_evidence_and_an_absent_key_is_not(self):
        """``ports_checked``'s rule at the size of a dict key.  ``reading:
        null`` is a producer that looked and has sampled nothing; no
        ``gpu_floor`` at all is a producer that does not publish it."""
        unsampled = _judge_floor(
            _starving(gpu_floor=_floor(percent=None, reading=None, read_at=None))
        )
        assert unsampled[0].details["floor_verdict"] == FLOOR_UNSAMPLED
        assert "no GPU floor reading since it started" in unsampled[0].message

        absent = _judge_floor(_starving())
        assert GPU_FLOOR_KEY not in _starving()
        assert absent[0].details["floor_verdict"] is None
        assert "or its GPU sampler is pinned" in absent[0].message

    @pytest.mark.parametrize(
        "floor",
        [
            "sampled",
            {},
            _floor(reading="cached"),
            _floor(percent=None),
            _floor(percent=True),
            _floor(threshold="25"),
        ],
    )
    def test_a_shape_it_does_not_recognise_keeps_the_disjunction(self, floor):
        out = _judge_floor(_starving(gpu_floor=floor))
        assert out[0].details["floor_verdict"] is None
        assert "or its GPU sampler is pinned" in out[0].message

    def test_the_age_is_stated_and_never_judged(self):
        """A live loop refreshes ``read_at`` every tick, so an old reading
        is news — but the cadence is not published, so no threshold is
        applied to it.  The verdict is the same at 30 s and at 3 h."""
        fresh = _judge_floor(_starving(gpu_floor=_floor(percent=39)))[0]
        stale = judge_queue_invariants(
            _starving(gpu_floor=_floor(percent=39)),
            3,
            900.0,
            now=_FLOOR_NOW + timedelta(hours=3),
        )[0]
        assert "taken 30 seconds ago" in fresh.message
        assert "taken 3.0 hours ago" in stale.message
        assert fresh.details["floor_verdict"] == stale.details["floor_verdict"]

    def test_the_title_does_not_move_with_the_limb(self):
        """The row's identity is the fault.  Which limb is live can change
        hour to hour and must not fork the row."""
        over = _judge_floor(_starving(gpu_floor=_floor(percent=39)))[0]
        under = _judge_floor(_starving(gpu_floor=_floor(percent=13)))[0]
        assert over.title == under.title == "Estate queue starved"

    def test_the_floor_is_not_read_beside_an_overdue_holder(self):
        """With a lease active the tick never samples, so the reading is
        older than the state and explains nothing about it."""
        out = _judge_floor(
            _starving(reason="holder_overdue", gpu_floor=_floor(percent=39))
        )
        assert out[0].details["floor_verdict"] is None
        assert "past its hold deadline" in out[0].message
        assert out[0].details[GPU_FLOOR_KEY] == _floor(percent=39)

    def test_the_object_is_carried_verbatim(self):
        floor = _floor(percent=39)
        out = _judge_floor(_starving(gpu_floor=floor))
        assert out[0].details[GPU_FLOOR_KEY] == floor



# The arbiter's VRAM reading as 8400 served it, 2026-09-26 00:01:00 +01:00,
# off the wire with no write (a reading it grants on: 13,432 MiB free
# against 8,704 + 1,024).  ``free_mib`` is varied below; the profile,
# need, headroom and instant are the producer's.
_VRAM_READ_AT = "2026-09-26T00:01:00.459483+01:00"


def _vram(free=13432, need=8704, headroom=1024, state="sampled", **extra):
    return {
        "profile": "venture-nightly-24b",
        "free_mib": free,
        "need_mib": need,
        "headroom_mib": headroom,
        "read_at": _VRAM_READ_AT,
        "state": state,
        **extra,
    }


# 30 s after the VRAM reading, and after the busy reading too.
_VRAM_NOW = datetime(2026, 9, 25, 23, 1, 30, 459483, tzinfo=UTC)


def _judge_vram(payload):
    return judge_queue_invariants(payload, 3, 900.0, now=_VRAM_NOW)


def _both(percent=13, **vram):
    """A starving payload carrying both floors, busy under threshold."""
    return _starving(
        gpu_floor=_floor(percent=percent, read_at=_VRAM_READ_AT), vram_floor=_vram(**vram)
    )


class TestTheVramFloorNamesItsOwnLimb:
    """``SNAG-GPU-006``: since estate ADR-0202 the arbiter holds a waiter
    for want of room on the card as well as for load on it, and the busy
    floor alone blamed that wait on a stopped tick loop.

    The predicate is the producer's ``VramReading.holds`` —
    ``need_mib > 0 and free_mib < need_mib + headroom_mib`` — applied to
    the producer's own operands.  No verdict is published; the
    comparison is ours, for ADR-0189's reason.
    """

    def test_a_short_card_names_the_vram_limb_and_not_the_tick_loop(self):
        out = _judge_vram(_both(free=6000))[0]
        assert out.details["vram_verdict"] == VRAM_HOLDS
        # The busy floor still says what it said; it is not the cause.
        assert out.details["floor_verdict"] == FLOOR_WOULD_GRANT
        assert (
            "VRAM floor reading for venture-nightly-24b, taken 30 seconds ago, "
            "found 6,000 MiB free against a need of 8,704 MiB plus 1,024 MiB "
            "headroom, so it is waiting for room on the card."
        ) in out.message
        assert "tick loop" not in out.message

    def test_the_live_reading_has_room_so_the_tick_loop_is_blamed_as_before(self):
        """The specimen as served: room on the card excludes the third
        limb, which is what makes the busy-floor sentence true again —
        so it is reproduced exactly, not re-worded."""
        both = _judge_vram(_both())[0]
        busy_only = _judge_vram(
            _starving(gpu_floor=_floor(percent=13, read_at=_VRAM_READ_AT))
        )[0]
        assert both.details["vram_verdict"] == VRAM_CLEAR
        assert both.message == busy_only.message
        assert "tick loop has stopped granting" in both.message

    def test_the_operator_is_strictly_less_than(self):
        """At ``free == need + headroom`` the arbiter grants."""
        at = _judge_vram(_both(free=8704 + 1024))[0]
        under = _judge_vram(_both(free=8704 + 1024 - 1))[0]
        assert at.details["vram_verdict"] == VRAM_CLEAR
        assert under.details["vram_verdict"] == VRAM_HOLDS

    @pytest.mark.parametrize("need", [0, -2048])
    def test_a_net_need_of_nothing_holds_nothing(self, need):
        """``need_mib`` is net of what the grant stops, so it can be zero
        or negative — and then an empty card still has room for it."""
        out = _judge_vram(_both(free=0, need=need))[0]
        assert out.details["vram_verdict"] == VRAM_CLEAR

    def test_the_headroom_is_the_producers_not_ours(self):
        """9,000 MiB free covers the need alone and not the need plus the
        published headroom; move the published headroom and the verdict
        follows it."""
        assert _judge_vram(_both(free=9000))[0].details["vram_verdict"] == VRAM_HOLDS
        assert (
            _judge_vram(_both(free=9000, headroom=0))[0].details["vram_verdict"]
            == VRAM_CLEAR
        )

    def test_a_busy_card_is_named_first_because_the_tick_asks_it_first(self):
        """``Arbiter.tick`` returns on the busy floor before it consults
        the VRAM floor, so that is the limb the arbiter logged.  Both
        verdicts are still recorded."""
        out = _judge_vram(_both(percent=39, free=6000))[0]
        assert out.details["floor_verdict"] == FLOOR_OVER_THRESHOLD
        assert out.details["vram_verdict"] == VRAM_HOLDS
        assert "declining on GPU load no lease declares" in out.message
        assert "waiting for room" not in out.message

    @pytest.mark.parametrize(
        "gpu_floor",
        [
            _floor(percent=None, reading="unreadable"),
            _floor(percent=None, reading=None, read_at=None),
            None,
            _floor(reading="cached"),
        ],
        ids=["unreadable", "unsampled", "absent", "unrecognised"],
    )
    def test_a_holding_vram_floor_suffices_whatever_the_busy_floor_read(
        self, gpu_floor
    ):
        """Either floor holds a lease on its own, so a holding VRAM floor
        explains the wait without the busy reading's help."""
        payload = _starving(vram_floor=_vram(free=6000))
        if gpu_floor is not None:
            payload[GPU_FLOOR_KEY] = gpu_floor
        out = _judge_vram(payload)[0]
        assert out.details["vram_verdict"] == VRAM_HOLDS
        assert "waiting for room on the card" in out.message
        assert "tick loop" not in out.message

    @pytest.mark.parametrize(
        "vram_floor",
        [
            _vram(free=13432, need=0, state="nothing_to_start"),
            _vram(free=None, need=None, state="unreadable"),
            _vram(need=None, state="undeclared"),
            _vram(need=None, state="table_unreadable"),
            _vram(free=None, need=None, state=None, profile=None, read_at=None),
        ],
        ids=lambda v: str(v["state"]),
    )
    def test_the_open_states_and_the_null_state_do_not_hold(self, vram_floor):
        """Four states the arbiter grants open on, and ``null`` — nothing
        read in this process, so nothing held.  None of them changes the
        busy-floor sentence."""
        out = _judge_vram(_both() | {VRAM_FLOOR_KEY: vram_floor})[0]
        busy_only = _judge_vram(
            _starving(gpu_floor=_floor(percent=13, read_at=_VRAM_READ_AT))
        )[0]
        assert out.details["vram_verdict"] == VRAM_CLEAR
        assert out.message == busy_only.message

    def test_the_vocabulary_is_the_five_published_states_and_null(self):
        assert VRAM_STATES == {
            None,
            "sampled",
            "nothing_to_start",
            "unreadable",
            "undeclared",
            "table_unreadable",
        }

    def test_an_absent_key_keeps_the_sentence_a_pre_adr_0202_producer_earned(self):
        """``_floor_verdict`` rule 3.  No ``vram_floor`` is a producer
        whose only floor was the busy one, so the tick-loop sentence was
        right for it and stays — with no caveat appended."""
        out = _judge_vram(
            _starving(gpu_floor=_floor(percent=13, read_at=_VRAM_READ_AT))
        )[0]
        assert VRAM_FLOOR_KEY not in _starving()
        assert out.details["vram_verdict"] is None
        assert out.details[VRAM_FLOOR_KEY] is None
        assert "tick loop has stopped granting" in out.message
        assert "VRAM" not in out.message

    @pytest.mark.parametrize(
        "vram_floor",
        [
            None,
            "sampled",
            {},
            _vram(state="cached"),
            _vram(free=None),
            _vram(need=True),
            _vram(headroom="1024"),
        ],
        ids=["null", "string", "empty", "state", "free", "bool-need", "str-headroom"],
    )
    def test_a_published_shape_it_cannot_read_is_not_guessed_at(self, vram_floor):
        """``_floor_verdict`` rule 4 — and the busy-floor conclusion is no
        longer one this side can support on its own, so it says so."""
        out = _judge_vram(_both() | {VRAM_FLOOR_KEY: vram_floor})[0]
        assert out.details["vram_verdict"] is None
        assert "tick loop has stopped granting" in out.message
        assert "VRAM floor reading was not one this monitor recognises" in out.message

    def test_no_caveat_where_the_busy_floor_already_names_the_card(self):
        out = _judge_vram(_both(percent=39) | {VRAM_FLOOR_KEY: _vram(state="cached")})[0]
        assert out.details["floor_verdict"] == FLOOR_OVER_THRESHOLD
        assert "recognises" not in out.message

    def test_the_title_does_not_move_with_the_limb(self):
        vram = _judge_vram(_both(free=6000))[0]
        busy = _judge_vram(_both(percent=39))[0]
        loop = _judge_vram(_both())[0]
        assert vram.title == busy.title == loop.title == "Estate queue starved"

    def test_neither_floor_is_read_beside_an_overdue_holder(self):
        payload = _both(free=6000) | {"waiting_reason": "holder_overdue"}
        out = _judge_vram(payload)[0]
        assert out.details["vram_verdict"] is None
        assert "past its hold deadline" in out.message
        assert "VRAM" not in out.message
        assert out.details[VRAM_FLOOR_KEY] == _vram(free=6000)

    def test_the_object_is_carried_verbatim(self):
        vram = _vram(free=6000)
        out = _judge_vram(_both() | {VRAM_FLOOR_KEY: vram})[0]
        assert out.details[VRAM_FLOOR_KEY] == vram

    def test_the_age_is_stated_and_never_judged(self):
        fresh = _judge_vram(_both(free=6000))[0]
        stale = judge_queue_invariants(
            _both(free=6000), 3, 900.0, now=_VRAM_NOW + timedelta(hours=3)
        )[0]
        assert "taken 30 seconds ago" in fresh.message
        assert "taken 3.0 hours ago" in stale.message
        assert fresh.details["vram_verdict"] == stale.details["vram_verdict"]

class TestAuditFindings:
    """Rule 3's one exception: the ``ports`` check, judged per finding."""

    def test_the_live_payload_judges_nothing(self):
        """The payload as served on 2026-08-14 — one ``warn`` — is silent.

        Pinned deliberately rather than left implicit. This family ships
        with **zero live rows**, which is the same starting position
        ``SNAG-ESTATE-002`` files against ``judge_attention``, and a test
        that only ever ran against a synthesised breach would hide the
        fact that the quiet case is the observed one.
        """
        assert judge_audit_findings({"findings": [_LIVE_WARN]}, 5) == []

    def test_a_breach_is_one_row_naming_the_port(self):
        [judgement] = judge_audit_findings({"findings": [_breach(port=8888)]}, 5)
        assert judgement.surface == "audit_findings"
        assert judgement.title == "Estate port 8888 registry breach"
        assert judgement.severity == DEFAULT_SEVERITY
        assert judgement.details["port"] == 8888
        assert judgement.details["code"] == "unclaimed_listener"

    def test_two_breaches_are_two_rows(self):
        """Session 46's rule. A shared title means one fault masks the
        next behind the tray's ``{severity}:{title}`` fingerprint, which
        is how ``Unmonitored systemd units: 17 findings`` stayed open,
        accurate and unread for five days."""
        judged = judge_audit_findings({"findings": [_breach(port=8888), _breach(port=9999)]}, 5)
        assert [j.title for j in judged] == [
            "Estate port 8888 registry breach",
            "Estate port 9999 registry breach",
        ]

    def test_rows_are_ordered_by_port(self):
        """Not for tidiness: the sweep keys on title, so a stable order
        keeps two runs of the same estate comparable in ``agent_runs``."""
        judged = judge_audit_findings({"findings": [_breach(port=9999), _breach(port=8888)]}, 5)
        assert [j.details["port"] for j in judged] == [8888, 9999]

    def test_above_the_cap_it_collapses_to_one_row(self):
        judged = judge_audit_findings({"findings": [_breach(port=8880 + n) for n in range(6)]}, 5)
        assert len(judged) == 1
        assert judged[0].title == "Estate port registry breach"
        assert judged[0].details["breach_count"] == 6

    def test_the_roll_up_names_the_ports_it_did_not_title(self):
        """The roll-up is allowed only because it still names them.
        ``ALERT_TITLE``'s failure was a count with nothing behind it."""
        judged = judge_audit_findings({"findings": [_breach(port=8880 + n) for n in range(6)]}, 5)
        assert judged[0].details["ports"] == [8880, 8881, 8882, 8883, 8884, 8885]

    def test_exactly_at_the_cap_is_still_per_port(self):
        judged = judge_audit_findings({"findings": [_breach(port=8880 + n) for n in range(5)]}, 5)
        assert len(judged) == 5

    # ── Session 57: the holder decides how loud, never who ───────────

    def test_a_dev_servers_breach_is_quietened_and_still_recorded(self):
        """The first two live rows this family ever produced.

        3110 and 8110 on 2026-08-16, both Alfred dev servers inside
        ``app-code-oss-26348.scope``. The estate's finding is literally
        correct — no registry row claims either port — and its remedy is
        the half that does not apply. Dropping the row was the obvious
        implementation and rebuilds this family's founding defect: a
        ports breach detected, correct, machine-readable and never said
        out loud.
        """
        [judgement] = judge_audit_findings(
            {"findings": [_breach(port=3110)]}, 5, _attribution(3110, transient=True)
        )
        assert judgement.severity == TRANSIENT_HOLDER_SEVERITY
        assert judgement.title == "Estate port 3110 registry breach"
        assert judgement.details["holder"]["unit"] == "app-code-oss-26348.scope"

    def test_the_quiet_rung_changes_nothing_a_reader_keys_on(self):
        """Severity moves; identity does not.

        The scope number changes on every login, which is why
        ``Listener.transient`` exists at all, so nothing derived from the
        holder may reach the title or the message.
        """
        [quiet] = judge_audit_findings(
            {"findings": [_breach(port=3110)]}, 5, _attribution(3110, transient=True)
        )
        [loud] = judge_audit_findings({"findings": [_breach(port=3110)]}, 5)
        assert quiet.title == loud.title
        assert quiet.message == loud.message
        assert "code-oss" not in quiet.title
        assert "code-oss" not in quiet.message

    def test_a_real_unit_holding_the_port_still_speaks(self):
        """A holder that is a service is not a reason to be quiet — the
        annotation only ever changes the rung for a *transient* one."""
        [judgement] = judge_audit_findings(
            {"findings": [_breach(port=8888)]}, 5, _attribution(8888, transient=False)
        )
        assert judgement.severity == DEFAULT_SEVERITY

    def test_an_unattributed_breach_is_unchanged(self):
        """The six-hourly sweep against this agent's hourly poll: a dev
        server started inside a sweep window has no attribution, reads as
        an ordinary breach, and is raised at ``warning``. Accepted and
        named rather than fixed by a second ``ss`` call — SNAG-ESTATE-009.
        """
        [judgement] = judge_audit_findings({"findings": [_breach(port=3110)]}, 5)
        assert judgement.severity == DEFAULT_SEVERITY
        assert judgement.details["holder"] is None

    # -- what the sweep knew, beside who it named (SNAG-ESTATE-009) ------

    def test_every_row_says_what_the_sweep_knew(self):
        """The annotation is on **every** breach, not only the odd one.

        A key present only sometimes is ``ports_checked``'s collapse one
        level down — absent-because-clean served as absent-because-blind
        — so the reading is uniform and its *value* carries the news.
        """
        attribution = _MixedAttribution(transient={3110}, real={8100}, seen={5432})
        judged = judge_audit_findings(
            {"findings": [_breach(port=p) for p in (3110, 5432, 8100, 8110)]}, 5, attribution
        )
        assert {j.details["port"]: j.details["attribution"]["reading"] for j in judged} == {
            3110: "transient",
            5432: "unattributed",
            8100: "held",
            8110: "unswept",
        }

    def test_the_two_rows_holder_cannot_separate_are_separated(self):
        """The entry's claim is indistinguishability, and this is it.

        A port the sweep *looked straight at* and a port it ran before
        both carry ``holder: None`` and the same rung.  Until
        2026-08-29 nothing else on the row told them apart.
        """
        attribution = _MixedAttribution(transient=set(), real=set(), seen={5432})
        seen, unswept = judge_audit_findings(
            {"findings": [_breach(port=5432), _breach(port=8110)]}, 5, attribution
        )
        assert seen.details["holder"] is None and unswept.details["holder"] is None
        assert seen.severity == unswept.severity == DEFAULT_SEVERITY
        assert seen.details["attribution"] != unswept.details["attribution"]

    def test_the_annotation_moves_no_rung(self):
        """Deliberately not a fix for the loud rung — refused on
        correctness, not cost. ``_attribution`` fails **open** in
        writing, so quietening on absent evidence would drop the whole
        family below the tray's threshold the day ``ss`` fails."""
        attribution = _MixedAttribution(transient=set(), real=set(), seen=set())
        [judgement] = judge_audit_findings({"findings": [_breach(port=8110)]}, 5, attribution)
        assert judgement.details["attribution"]["reading"] == "unswept"
        assert judgement.severity == DEFAULT_SEVERITY

    def test_the_roll_up_carries_a_reading_for_every_port(self):
        """Unlike ``holders``, which is filtered to the ones it named.

        Filtering a reading would be the collapse it exists to remove,
        one branch over: an absent entry would mean both "no holder" and
        "no evidence".
        """
        findings = [_breach(port=8880 + n) for n in range(6)]
        attribution = _MixedAttribution(transient={8880}, real=set(), seen={8881})
        [judgement] = judge_audit_findings({"findings": findings}, 5, attribution)
        assert set(judgement.details["attribution"]) == {str(8880 + n) for n in range(6)}
        assert set(judgement.details["holders"]) == {"8880"}
        assert judgement.details["attribution"]["8881"]["reading"] == "unattributed"
        assert judgement.details["attribution"]["8882"]["reading"] == "unswept"

    def test_no_attribution_at_all_is_unknown_not_unswept(self):
        """The duck-typed fallback, answered by an empty attribution
        rather than by a string spelled a second time here."""
        [judgement] = judge_audit_findings({"findings": [_breach(port=8110)]}, 5)
        assert judgement.details["attribution"] == {"reading": "unknown", "observed_at": None}

    def test_the_roll_up_takes_the_loudest_rung_it_swallows(self):
        """Session 52's rule. Six dev servers and one genuine unclaimed
        listener is one row that still has to be heard; collapsing rows
        must not also quieten them."""
        findings = [_breach(port=8880 + n) for n in range(6)]
        attribution = _MixedAttribution(
            transient={8880, 8881, 8882, 8883, 8884}, real={8885}
        )
        [judgement] = judge_audit_findings({"findings": findings}, 5, attribution)
        assert judgement.severity == DEFAULT_SEVERITY

    def test_a_roll_up_of_only_dev_servers_stays_quiet(self):
        """Volume is not severity in the other direction either."""
        findings = [_breach(port=8880 + n) for n in range(6)]
        attribution = _MixedAttribution(transient=set(range(8880, 8886)), real=set())
        [judgement] = judge_audit_findings({"findings": findings}, 5, attribution)
        assert judgement.severity == TRANSIENT_HOLDER_SEVERITY
        assert set(judgement.details["holders"]) == {
            str(port) for port in range(8880, 8886)
        }

    def test_the_quiet_rung_is_derived_from_the_trays_threshold(self):
        """Not picked. The requirement is "stays in
        ``GET /api/sysadmin/alerts``, leaves the notification path", and
        ``tray.notify_min_severity`` is the only thing on this box that
        decides the second half. A number chosen independently of it
        would be a threshold nothing obeys — ``SNAG-CFG-001``'s shape.
        """
        import yaml

        from sysadmin.core.escalation import SEVERITY_ORDER

        live = yaml.safe_load(Path("config.yaml").read_text())
        # Top-level ``tray:``, not ``notifications.tray:`` — the latter is
        # ``mute_services`` and nothing else. Read from the live file so
        # the day the owner raises the threshold this test says so.
        threshold = live["tray"]["notify_min_severity"]
        assert SEVERITY_ORDER[TRANSIENT_HOLDER_SEVERITY] < SEVERITY_ORDER[threshold]

    @pytest.mark.parametrize("check", ["collation", "pointers", "seams"])
    def test_other_checks_are_never_judged_even_at_breach(self, check):
        """The reason ``JUDGED_AUDIT_CHECK`` is a check name and not a
        severity: ``ports`` does not have ``breach`` to itself, so the
        rung cannot discriminate. Collation is the family
        ``sysadmin.monitor.collation`` already raises here, so judging it
        double-counts this service's own alerts through a second
        producer; pointers and seams are other repositories'
        conformance — and all three parametrised here still emit
        ``breach``, re-read off their ``audit/checks/`` on 2026-09-13.

        **This read "all four checks emit ``breach``" until 2026-09-13**
        (``SNAG-DOCS-029``). The count is retired rather than refreshed:
        it is another repository's cardinality, it went stale once
        already, and a guard's reason restating it ages every time the
        estate adds a check while the guard itself is unaffected. It is
        not restated here; the figure's home is ``JUDGED_AUDIT_CHECKS``,
        which dates it and sources it to ``checks_run`` on
        ``GET :8400/api/audit/invariants`` — and being its home is not yet
        being its only copy, which is ``SNAG-DOCS-030``.
        """
        assert judge_audit_findings({"findings": [_breach(check=check)]}, 5) == []

    @pytest.mark.parametrize("severity", ["warn", "info"])
    def test_only_breaches_are_judged(self, severity):
        """The ``warn`` rung carries ``claimed_but_silent`` —
        availability, which ``services.yaml`` plus the sysadmin agent's
        ``% unreachable`` family already owns. A second owner closes a
        row while the first still holds it true.

        **This read "``warn`` is ``claimed_but_silent``" until
        2026-09-13** (``SNAG-DOCS-029``). The rung gained
        ``claimed_by_more_than_one_row`` (estate ADR-0168), which is not
        an availability finding and is excluded for its own reason —
        this repository already serves its subject as ``duplicate_claim``
        under ``GET /api/units/actions``. The parametrisation is on the
        **rung**, which is what the filter reads, so the guard is
        unmoved; what was wrong was a reason naming one code as if the
        rung held only it. Which codes sit where is enumerated once, in
        ``JUDGED_AUDIT_SEVERITY``."""
        assert judge_audit_findings({"findings": [_breach(severity=severity)]}, 5) == []

    def test_a_finding_with_no_usable_port_is_skipped(self):
        """Rule 3: the port comes from ``detail['port']``, never from
        ``subject``. Falling back to the sentence is what would produce a
        title that forks when the producer rewords it."""
        assert judge_audit_findings({"findings": [_breach(detail={})]}, 5) == []
        assert judge_audit_findings({"findings": [_breach(detail=None)]}, 5) == []
        assert judge_audit_findings({"findings": [_breach(detail={"port": "eight"})]}, 5) == []

    def test_a_digit_string_port_is_accepted(self):
        [judgement] = judge_audit_findings({"findings": [_breach(detail={"port": "8888"})]}, 5)
        assert judgement.details["port"] == 8888

    def test_a_bool_is_not_a_port(self):
        """``isinstance(True, int)`` is ``True`` in Python, so this is a
        real hole rather than a hypothetical one."""
        assert judge_audit_findings({"findings": [_breach(detail={"port": True})]}, 5) == []

    def test_the_title_carries_no_code(self):
        """A title built from the code forks the row the day a second
        one lands for the same port — the producer owns that vocabulary,
        not us.

        **This opened "``unclaimed_listener`` is the only ports breach
        today" until 2026-09-13** (``SNAG-DOCS-029``), and the correction
        is the opposite of the obvious one. A second breach code has
        landed — ``claimed_by_an_unregistered_tree``, estate ADR-0166 —
        and the fork is **still** unreachable by code: their check files
        the first only for a port no registry row claims and the second
        only for a port some row does, so the two partition the ports
        between them. That partition is what the count was standing in
        for, and unlike a count it does not age. The reachable path is
        two registry **rows**; see ``test_estate_judge_agent.py``."""
        [judgement] = judge_audit_findings({"findings": [_breach(code="some_future_code")]}, 5)
        assert judgement.title == "Estate port 8888 registry breach"
        assert judgement.details["code"] == "some_future_code"

    def test_the_message_is_the_producers_summary(self):
        [judgement] = judge_audit_findings({"findings": [_breach()]}, 5)
        assert judgement.message.startswith("port 8888 is listening inside")
        assert "Standing 2 days." in judgement.message

    def test_a_truncated_age_is_reported_as_a_lower_bound(self):
        """``at_window_edge``'s rule on ``/api/projects/next``: a
        first-seen at the retention edge makes the standing time a lower
        bound, and rendering it as exact invents precision."""
        [judgement] = judge_audit_findings({"findings": [_breach(age_truncated=True)]}, 5)
        assert "Standing at least 2 days." in judgement.message

    def test_a_first_sighting_drops_the_clause(self):
        """Caught by the live run, not by design. The estate stamps a
        brand-new finding ``standing_days: 0.0``, and "Standing 0 days"
        reads as a rounding artefact rather than a fact — the row's own
        ``created_at`` already says when it appeared."""
        [judgement] = judge_audit_findings({"findings": [_breach(standing_days=0.0)]}, 5)
        assert judgement.message.endswith("this one is taken")
        assert "Standing" not in judgement.message

    def test_a_missing_standing_time_drops_the_clause(self):
        [judgement] = judge_audit_findings({"findings": [_breach(standing_days=None)]}, 5)
        assert "Standing" not in judgement.message

    @pytest.mark.parametrize("payload", [{}, {"findings": None}, {"findings": []}])
    def test_a_malformed_or_empty_payload_judges_nothing(self, payload):
        """Defensive for ``core/contracts.py``'s reason: the producer is
        another repository on its own release cycle."""
        assert judge_audit_findings(payload, 5) == []

    def test_non_dict_entries_are_ignored(self):
        assert judge_audit_findings({"findings": ["nonsense", 7, None]}, 5) == []


# The partition the resolve depends on
# ---------------------------------------------------------------------------


def _every_title():
    """Every title these rules can produce, from maximally-broken input."""
    out = []
    out += judge_projects_invariants(
        _scan(
            age_seconds=99 * HOUR,
            finished_at=None,
            parse_failures=3,
            repos_skipped=2,
            sources_unreachable=["x unreachable"],
            estate_written=False,
            error="boom",
        ),
        26.0,
    )
    out += judge_projects_invariants({"scans_total": 0, "last_scan": None}, 26.0)
    out += attention(
        {
            "health": [{"project": "some-project", "score": 1, "threshold": 40}],
            "nudges": [
                {
                    "project_name": "another_project",
                    "days": 9,
                    "threshold": 7,
                    "severity": "info",
                    "next_action": "x",
                }
            ],
        }
    )
    out += judge_audit_invariants(
        _audit(
            age_seconds=99 * HOUR,
            checks_errored=1,
            publish_error="mqtt down",
            error="boom",
        ),
        26.0,
    )
    out += judge_audit_invariants({"audits_total": 0, "last_audit": None}, 26.0)
    out += judge_queue_invariants(_starving(9999.0, depth=9), 3, 900.0)
    # Both shapes of the ports family: one row per port, and the roll-up
    # that replaces them above `port_breach_max_rows`. The roll-up has a
    # title of its own and would otherwise never reach the partition
    # guard, which is exactly how a stray pattern gets shipped.
    # Both shapes of the attention families too, for the same reason:
    # the two roll-up titles are fixed strings that no `Project % …`
    # pattern matches, so a missing pattern would go unnoticed until a
    # roll-up row sat unresolvable in the table.
    out += attention(
        {"health": _breaches(MAX_ROWS + 1), "nudges": _nudges(MAX_ROWS + 1)}
    )
    # And the third family's two shapes (``SNAG-SVC-007``): a tree is a
    # path, so its title carries a `/` and, here, an `_` — which is a
    # LIKE wildcard in a *pattern* and a literal in a title.
    out += attention({"health": [], "nudges": [], "refused_manifests": [
        {"tree": "archive/bsl_translator", "cause": "invalid", "reason": "x"}
    ]})
    out += attention({"refused_manifests": _refused(MAX_ROWS + 1)})
    out += judge_audit_findings({"findings": [_breach(port=8888)]}, 5)
    out += judge_audit_findings({"findings": [_breach(port=8880 + n) for n in range(6)]}, 5)
    # Both shapes of the wiring family, which shares the ports family's
    # surface: the per-hook row and the fixed-title file-level one. The
    # second has no `%` anywhere in it, so a missing pattern would leave
    # a row about *every hook on the box being down* sitting in the table
    # with nothing able to resolve it.
    out += judge_audit_wiring({"findings": _recorded_wiring("misplaced")})
    out += judge_audit_wiring({"findings": _recorded_wiring("truncated")})
    # The sixth surface, whose one title is a fixed string with no `%` in
    # it — so a missing pattern would leave a row saying *every hook on
    # this box is down* sitting in the table with nothing able to resolve
    # it. It is read locally rather than pulled, which is what makes its
    # partition against `Estate hook % not wired for %` load-bearing
    # rather than tidy: those two surfaces fail independently now.
    out += judge_hook_wiring(
        {"path": "~/.claude/settings.json", "kind": "unparseable", "fault": "boom"}
    )
    # The derived seventh (SNAG-CFG-007): a fixed title with no `%`, read
    # only when two others were — so a pattern that let either of them
    # reach it would sweep a disagreement on half its evidence.
    out += judge_settings_path(
        {"ours_target": "/a/settings.json", "theirs_target": "/b/settings.json",
         "same_file": False}
    )
    # Phone item 4 (ADR-0264 §8.4): one row per run, the run's id in the
    # title, so the three judged outcomes are three titles under one
    # `Scheduled session %` pattern.
    out += judge_session_runs(
        {
            "generated_at": "2026-12-06T12:00:00+00:00",
            "runs": [
                {"id": f"{n}0000000-0000-4000-8000-000000000000",
                 "outcome": outcome, "repo": "some_repo", "kind": "coding",
                 "ended_at": "2026-12-06T11:00:00+00:00"}
                for n, outcome in enumerate(("failed", "hung", "out_of_usage"))
            ],
        },
        24.0,
    )
    return out


class TestTheSurfacePartition:
    """The sweep is scoped to the surfaces a run read.

    If one surface's patterns matched another's titles, a successful
    pull of one surface could close rows belonging to one that failed —
    announcing a recovery from a payload nobody received. That is
    ``_resolve_recovered``'s "resolving on unknown" rule, and here it
    depends on the titles partitioning cleanly.
    """

    def test_every_title_matches_its_own_surface(self):
        for judgement in _every_title():
            patterns = SURFACE_TITLE_PATTERNS[judgement.surface]
            assert any(_like(p, judgement.title) for p in patterns), judgement.title

    def test_no_title_matches_another_surface(self):
        for judgement in _every_title():
            for surface, patterns in SURFACE_TITLE_PATTERNS.items():
                if surface == judgement.surface:
                    continue
                assert not any(_like(p, judgement.title) for p in patterns), (
                    f"{judgement.title!r} ({judgement.surface}) also matches {surface}"
                )

    def test_every_surface_is_covered(self):
        assert {j.surface for j in _every_title()} == set(SURFACE_TITLE_PATTERNS)

    def test_no_title_collides_with_the_sysadmin_agents_sweep(self):
        """Belt and braces. ``_resolve_recovered`` scopes on
        ``Alert.agent == self.name``, so ``estate_judge`` rows are
        already unreachable from it — but a title that *looks* like a
        service alert is a trap for whoever reads the table next."""
        from sysadmin.monitor.agent import RESOLVABLE_TITLE_PATTERNS

        for judgement in _every_title():
            for pattern in RESOLVABLE_TITLE_PATTERNS:
                assert not _like(pattern, judgement.title), judgement.title


class _MixedAttribution:
    """Stands in for ``PortAttribution`` where a run holds both kinds.

    Deliberately not the real class: the roll-up rule is about what
    ``judge_audit_findings`` does with a mixture, and building the
    mixture out of a stored blob would test ``attribution_from_blob``
    again — which ``tests/test_unit_ports.py`` already drives end to end
    from real ``ss`` output.
    """

    def __init__(self, transient: set[int], real: set[int], seen: set[int] | None = None):
        self._transient = transient
        self._real = real
        self._seen = seen

    def of(self, port: int):
        if port in self._transient:
            return _holder("app-code-oss-26348.scope", transient=True)
        if port in self._real:
            return _holder("alfred-backend.service", transient=False)
        return None

    def reading(self, port: int):
        """Delegated to the real value rather than re-implemented here.

        The mixture stays hand-built, which is what this stand-in is
        for; the *vocabulary* is the producer's, because a second
        spelling of ``unswept`` in a test file is ``SNAG-DB-003``'s
        shape and would agree with this module while disagreeing with
        the box.
        """
        from sysadmin.units.ports import PortAttribution

        return PortAttribution(
            holders={p: "user:alfred-backend.service" for p in self._real},
            transient_holders={p: "user:app-code-oss-26348.scope" for p in self._transient},
            observed_at=OBSERVED_AT,
            unattributed=None if self._seen is None else frozenset(self._seen),
        ).reading(port)


#: The sweep's own stamp, stated once so ``_holder`` and ``reading``
#: cannot disagree about the age of one observation.
OBSERVED_AT = "2026-08-17T06:07:11+01:00"


def _holder(unit: str, *, transient: bool):
    return {
        "unit": unit,
        "scope": "user",
        "transient": transient,
        "observed_at": OBSERVED_AT,
    }


def _attribution(port: int, *, transient: bool, seen: set[int] | None = None):
    return _MixedAttribution(
        transient={port} if transient else set(),
        real=set() if transient else {port},
        seen=seen,
    )


# ---------------------------------------------------------------------------
# The wiring family — the audit's second judged check (ADR-0006)
# ---------------------------------------------------------------------------


def _recorded_wiring(specimen: str) -> list[dict]:
    """Findings from a real run of estate-manager's ``wiring`` check.

    **Recorded, not written.**  ``tests/fixtures/estate_audit_wiring.json``
    was produced on 2026-08-30 by driving their
    ``estate_service.audit.checks.wiring.run_check`` in their own venv
    (repository at commit ``003f3bc``, clean tree) against four
    specimens built from this box's live ``~/.claude/settings.json``:

    - ``clean`` — the live file, unmutated.  **Zero findings**, which is
      the family's live population and the reason the other three exist.
    - ``misplaced`` — the 2026-08-25 paste's first shape: a well-formed
      hooks block at the **top level**.  It parses, wires nothing, and
      files **one finding per declared hook** — four.
    - ``truncated`` — that paste's other shape, a missing ``]``.  The
      producer short-circuited to **one** ``settings_unparseable``
      finding rather than one per hook, which is why this family needs
      no roll-up of its own.  **It files no finding for this specimen
      at all since 2026-09-08**: their ADR-0140 took this repository's
      ``docs/adr/0008`` recommendation, so a present-but-broken file
      sets ``CheckResult.error`` and returns before filing anything,
      reaching ``checks_errored`` on ``/api/audit/invariants`` rather
      than ``/api/audit/findings``.  Measured rather than read — their
      ``run_check`` driven at ``b080ab1`` against the same 40-byte
      truncation of the live file returns ``findings: 0``,
      ``status: error``.

      **Kept, and deliberately not re-recorded.**  Re-recording is the
      obvious tidy-up and it writes ``"findings": []`` here, which
      ``test_a_file_level_finding_is_no_longer_judged_here`` refuses in
      its own premise — so it would turn a guard into a test that
      announces it asserts nothing and goes on passing.  The branch is
      reachable synthetically as well (the ``code``/``detail``
      parametrisation below pairs a live code with this exact ``detail``
      shape); what only the recording holds is the producer's own
      serialisation of a file-level row, whose ``subject`` is a **path**
      rather than a hook — the case
      ``test_the_subject_key_names_the_producers_field_not_a_hook`` says
      it can no longer witness.
    - ``one_unwired`` — ``SessionStart`` removed, the single-row case
      and the exact failure estate-manager's ADR-0068 §4 asks about.

    Only **public** symbols were driven (``run_check``, ``WiringConfig``,
    ``Finding.as_payload``): a private helper's name is what their next
    fix renames.  The projection models the **HTTP** wire rather than
    the MQTT one — ``code`` is dropped, because ``AuditFinding`` has no
    column for it (``SNAG-ESTATE-006``, re-verified against the live
    endpoint the same day) — so a judge that came to depend on ``code``
    would fail here rather than in production.
    """
    path = Path(__file__).parent / "fixtures" / "estate_audit_wiring.json"
    return json.loads(path.read_text())[specimen]["findings"]


def _wiring(**overrides) -> dict:
    """One recorded ``hook_not_wired`` finding, with fields overridden."""
    finding = dict(_recorded_wiring("one_unwired")[0])
    detail = overrides.pop("detail", ...)
    finding.update(overrides)
    if detail is not ...:
        finding["detail"] = detail
    return finding


class TestTheWiringFamilyIsAdmitted:
    """``wiring`` joins ``ports`` — ADR-0006, answering estate-manager's
    message ``8462bcc5`` and their ADR-0068 §4.

    The subject is ``~/.claude/settings.json``: in no repository at all,
    estate-wide by construction, repairable only by the owner (their
    ADR-0024), and measured on 2026-08-29 to have no consumer anywhere.
    Every clause of :data:`JUDGED_AUDIT_CHECKS`' ownership test
    transfers, so the alternative to judging it here is that nobody ever
    says it.
    """

    def test_the_live_specimen_judges_nothing(self):
        """The family ships with an empty population, like ``ports``
        before it. Recorded from the real file rather than asserted, so
        the day the box's wiring breaks this fixture stops being clean
        and says so."""
        assert judge_audit_wiring({"findings": _recorded_wiring("clean")}) == []

    def test_the_2026_08_25_paste_gives_one_row_per_hook(self):
        """The uncollapsed shape, and the reason rule 4 needs no
        threshold: four declared hooks, four rows, each naming a hook a
        human can act on."""
        judged = judge_audit_wiring({"findings": _recorded_wiring("misplaced")})
        assert [j.title for j in judged] == [
            "Estate hook foreign-repo-write-notice.sh not wired for PreToolUse",
            "Estate hook inbox-notice.sh not wired for SessionStart",
            "Estate hook require-handoff.sh not wired for Stop",
            "Estate hook session-notice-observe.sh not wired for Notification",
        ]

    def test_the_failure_the_estate_asked_about_is_spoken(self):
        """Their ADR-0068 §4's whole condition: a dead ``SessionStart``
        entry raises a judgement at the owner. Before this it was
        detected, correct, machine-readable and said to nobody."""
        [judged] = judge_audit_wiring({"findings": _recorded_wiring("one_unwired")})
        assert judged.title == "Estate hook inbox-notice.sh not wired for SessionStart"
        assert judged.surface == "audit_findings"
        assert judged.details["event"] == "SessionStart"
        assert judged.details["subject"] == "inbox-notice.sh"

    def test_a_file_level_finding_is_no_longer_judged_here(self):
        """Since 2026-09-08 this fault is read locally and judged by
        :func:`judge_hook_wiring` — ``docs/adr/0008``. Judging it here as
        well would put two owners on one lifecycle: both rows carry
        :data:`WIRING_FILE_TITLE`, so dedup keeps it to one row and the
        two surfaces' sweeps would then disagree about when to close it.

        The premise is asserted first, because a specimen that had gone
        empty would make the claim below true and vacuous."""
        findings = _recorded_wiring("truncated")
        assert findings, "the recorded specimen is empty; this asserts nothing"
        assert judge_audit_wiring({"findings": findings}) == []

    def test_the_subject_key_names_the_producers_field_not_a_hook(self):
        """Found by the live drive rather than by reading: the key was
        written as ``hook`` and is right on three specimens; on the
        unparseable one the producer's subject is the config file's path,
        so the name would have promised a hook and delivered a file —
        ``UnitFinding.enabled``'s trap, one dict key wide.

        **This test is weaker than it was and says so.** The specimen
        that discriminated between the two names left this family on
        2026-09-08, so what is left cannot witness the *path* case. It
        still refuses the rename, which is the half that can be
        falsified: a judge writing ``hook`` fails it."""
        [judged] = judge_audit_wiring({"findings": _recorded_wiring("one_unwired")})
        assert judged.details["subject"] == "inbox-notice.sh"
        assert "hook" not in judged.details

    def test_every_row_carries_an_event_key(self):
        """Present on both shapes, ``None`` on the file-level one, never
        omitted. A key that appears only sometimes makes "the estate did
        not say" and "this row is not about one hook" one observation —
        ``ports_checked``'s rule at the size of a dict key."""
        produced = 0
        for specimen in ("misplaced", "one_unwired"):
            for judged in judge_audit_wiring({"findings": _recorded_wiring(specimen)}):
                assert "event" in judged.details
                assert isinstance(judged.details["event"], str)
                produced += 1
        # Anti-vacuity, and it is not theoretical here: ``truncated``
        # produces no rows at all since the split, so a loop that still
        # named it would assert nothing for a third of its specimens and
        # go on passing.
        assert produced, "no rows were produced; the loop asserted nothing"

    def test_the_wire_carries_no_code_at_all(self):
        """The premise of rule 2, measured rather than assumed. ``code``
        is computed by the producer and folded into ``fingerprint``, and
        ``AuditFinding`` has no column for it (``SNAG-ESTATE-006``) — so
        a judge that discriminated on it would read ``None`` on every
        row the estate can serve and put every finding on one branch."""
        for specimen in ("misplaced", "truncated", "one_unwired"):
            for finding in _recorded_wiring(specimen):
                assert "code" not in finding

    @pytest.mark.parametrize(
        ("code", "detail", "expected_event"),
        [
            # The witness: `code` and the shape of `detail` disagree, so
            # the two implementations part company. Without a specimen
            # like this the test is a constant observation — the recorded
            # findings carry no `code`, so a code-reading judge agrees
            # with a detail-reading one by accident and the mutation
            # survives. It did, on the first drive.
            #
            # **The two `code` strings are labels, not recordings, and
            # their ADR-0140 does not reach them.** `settings_unparseable`
            # left the producer on 2026-09-08, and both rows were
            # unemittable before that as well as after: each pairs a code
            # with a `detail` shape that contradicts it, which is the
            # whole point. The contradiction is what discriminates, so
            # swapping in a live code would weaken this —
            # `hook_wired_undeclared` genuinely carries
            # `detail={"event": ...}`, and the pairing would stop being
            # one.
            ("settings_unparseable", {"event": "Stop"}, "Stop"),
            ("hook_not_wired", {"error": "Expecting ','", "line": 657}, None),
        ],
    )
    def test_the_kind_is_read_from_detail_and_never_from_code(
        self, code, detail, expected_event
    ):
        """Rule 2. ``detail``'s shape is a fact this module can read on
        the live wire; ``code`` is a field it would have to invent a
        source for.

        Still the witness after the split, and in a stronger form: a
        code-reading judge produces a row on the second case and none on
        the first, which is the exact opposite of both assertions."""
        judged = judge_audit_wiring({"findings": [_wiring(code=code, detail=detail)]})
        if expected_event is None:
            assert judged == []
        else:
            assert [j.details["event"] for j in judged] == [expected_event]


class TestTheWiringFamilyIsNarrow:
    """What the admission deliberately does not reach."""

    def test_nothing_is_judged_at_info(self):
        """``hook_wired_undeclared`` is the check's one ``info`` code,
        and the estate says in writing that "an extra event is the
        owner's prerogative over their own config, and the estate
        records it rather than judging it". A consumer that judged it
        would be a second opinion on a policy the producer declined to
        hold — ``claimed_tool_default``'s treatment one check over.

        Constructed rather than recorded: the estate's own check notes
        that no live instance exists."""
        undeclared = _wiring(
            severity="info",
            summary="inbox-notice.sh is wired behind Stop, which it does not declare",
            detail={"event": "Stop", "declares": ["SessionStart"]},
        )
        assert judge_audit_wiring({"findings": [undeclared]}) == []

    def test_a_wiring_finding_at_breach_is_not_judged(self):
        """The mapping is a filter in both directions. ``wiring`` emits
        no ``breach`` at any code — their ADR-0067 §4 refuses one — so a
        breach arriving here means the producer's contract moved, and
        the honest response is silence plus a suite that says so."""
        assert judge_audit_wiring({"findings": [_wiring(severity="breach")]}) == []

    def test_a_ports_finding_at_warn_is_still_not_judged(self):
        """**The reason the constant had to become a mapping.** Widening
        a single severity to admit ``wiring``'s ``warn`` would have
        re-imported ``ports``' ``claimed_but_silent``, which is
        availability — owned here by ``services.yaml`` plus the sysadmin
        agent's ``% unreachable`` family. A second owner closes a row
        while the first still holds it true."""
        assert judge_audit_findings({"findings": [_breach(severity="warn")]}, 5) == []

    def test_neither_family_reads_the_others_findings(self):
        """One payload, one surface, two families. Each filters on its
        own check name, so a wiring payload cannot produce a port row and
        the reverse."""
        wiring_payload = {"findings": _recorded_wiring("misplaced")}
        assert judge_audit_findings(wiring_payload, 5) == []
        assert judge_audit_wiring({"findings": [_breach()]}) == []

    def test_a_finding_with_no_usable_subject_is_skipped(self):
        """Rule 1 makes ``subject`` half the identity, so an unusable one
        is skipped rather than titled from the summary — the forkable
        title ``_port_of`` refuses one field over."""
        for subject in (None, "", "   ", 42, ["inbox-notice.sh"]):
            assert judge_audit_wiring({"findings": [_wiring(subject=subject)]}) == []

    @pytest.mark.parametrize("event", [None, "", "   ", 5, ["Stop"], {"a": 1}, True])
    def test_an_unusable_event_is_skipped(self, event):
        """Never formatted into a title. ``detail`` arrives through JSONB,
        so an ``event`` that came back as a number or a list would
        otherwise become ``Estate hook x not wired for ['Stop']`` — a
        title that forks on the producer's serialisation.

        **It fell back to a file-level row until 2026-09-08 and is
        skipped now**, which reverses a fail-open posture deliberately:
        the two things that reach here are indistinguishable on the wire
        (``code`` has no column — ``SNAG-ESTATE-006``), so one rule must
        cover both, and the per-hook half is empty by the *producer's*
        construction — ``declared_hooks`` drops empty tokens and
        ``hook_not_wired`` is emitted inside ``for event in hook.events``."""
        assert judge_audit_wiring({"findings": [_wiring(detail={"event": event})]}) == []

    def test_a_finding_with_no_detail_at_all_is_skipped(self):
        """The same rule with the whole blob missing rather than one key,
        which is the shape a producer change would most likely take."""
        assert judge_audit_wiring({"findings": [_wiring(detail=None)]}) == []

    def test_there_is_no_rollup(self):
        """Rule 4. The population is bounded by the estate's own
        ``hooks/`` directory rather than by what is listening on the box,
        so many-at-once is not a different fault — and a threshold here
        would be invented against a population that has never exceeded
        four."""
        many = [
            _wiring(subject=f"hook-{n}.sh", detail={"event": f"Event{n}"})
            for n in range(20)
        ]
        assert len(judge_audit_wiring({"findings": many})) == 20

    def test_nothing_reaches_critical(self):
        """Rule 5. An unparseable ``settings.json`` does take the
        blocking ``Stop`` hook down — the one genuine this-box fault on
        these surfaces — and still gets ``warning``: ``critical`` breaks
        the DND windows and is what the tray leaves on screen, reserved
        for a fault costing something *now*, and a dead hook costs the
        *next* session. The estate refused ``breach`` for this check on
        the same shape of argument."""
        for specimen in ("misplaced", "truncated", "one_unwired"):
            for judged in judge_audit_wiring({"findings": _recorded_wiring(specimen)}):
                assert judged.severity == DEFAULT_SEVERITY

    def test_a_bad_payload_judges_nothing(self):
        for payload in ({}, {"findings": None}, {"findings": "x"}, {"findings": [None, 7]}):
            assert judge_audit_wiring(payload) == []


class TestWiringStandingDays:
    """``standing_days`` is carried as evidence, never as identity."""

    def test_a_first_sighting_says_nothing_about_standing(self):
        """The recorded specimens are all first sightings, stamped
        ``0.0``. "Standing 0 days" is true, reads as a rounding artefact,
        and says nothing ``created_at`` does not."""
        [judged] = judge_audit_wiring({"findings": _recorded_wiring("one_unwired")})
        assert "Standing" not in judged.message

    def test_a_standing_fault_says_how_long(self):
        [judged] = judge_audit_wiring({"findings": [_wiring(standing_days=3.0)]})
        assert judged.message.endswith("Standing 3 days.")

    def test_a_truncated_age_is_marked_a_lower_bound(self):
        [judged] = judge_audit_wiring(
            {"findings": [_wiring(standing_days=3.0, age_truncated=True)]}
        )
        assert judged.message.endswith("Standing at least 3 days.")

    def test_the_producers_sentence_is_taken_verbatim(self):
        """The estate owns the ``wiring`` contract and its wording
        explains the fault better than a paraphrase kept in step with
        it."""
        finding = _recorded_wiring("one_unwired")[0]
        [judged] = judge_audit_wiring({"findings": [finding]})
        assert judged.message == finding["summary"]


class TestTheJudgedCheckMapping:
    """:data:`JUDGED_AUDIT_CHECKS` — what admits a check, and its shape."""

    def test_exactly_two_checks_are_judged(self):
        """**Every other check the audit runs is still excluded**, and each
        admission needed an ADR. A third arriving without one is the
        widening rule 3 exists to prevent.  The excluded count is not
        stated: it is another repository's cardinality less two, and this
        assertion does not read it — which is why retiring it costs the
        test nothing (``SNAG-DOCS-030``)."""
        assert JUDGED_AUDIT_CHECKS == {PORTS_CHECK: "breach", WIRING_CHECK: "warn"}

    def test_the_ports_severity_is_derived_rather_than_retyped(self):
        """**Provenance, not value.** ``JUDGED_AUDIT_SEVERITY == "breach"``
        is true whether the constant is derived from the mapping or
        written beside it, and CPython interns the string either way — so
        the only instrument that can tell them apart is the source.
        ``max_priority_for`` against ``PRIORITY_MAP``'s rule, pinned the
        way that rule has to be pinned."""
        import ast

        source = Path("sysadmin/estate/judgements.py").read_text()
        assigned = [
            node
            for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.Assign)
            and any(
                isinstance(t, ast.Name) and t.id == "JUDGED_AUDIT_SEVERITY"
                for t in node.targets
            )
        ]
        assert len(assigned) == 1, "one statement, or this test is measuring the wrong one"
        value = assigned[0].value
        assert isinstance(value, ast.Subscript), ast.dump(value)
        assert isinstance(value.value, ast.Name)
        assert value.value.id == "JUDGED_AUDIT_CHECKS"
        # And the derivation still yields the rung the ports paragraph
        # argues for, which the AST alone cannot say.
        assert JUDGED_AUDIT_SEVERITY == "breach"

    def test_every_recorded_finding_carries_the_rung_the_mapping_admits(self):
        """The producer's own evidence rather than a pin against their
        source: every finding a real run of their check produced is at
        the rung this repository speaks for."""
        recorded = [
            finding
            for specimen in ("misplaced", "truncated", "one_unwired")
            for finding in _recorded_wiring(specimen)
        ]
        assert recorded
        assert {f["severity"] for f in recorded} == {JUDGED_AUDIT_CHECKS[WIRING_CHECK]}
        assert {f["check"] for f in recorded} == {WIRING_CHECK}


class TestEveryJudgeFunctionReachesThePartitionGuard:
    """``_every_title`` is hand-maintained, and that is how a stray
    pattern ships.

    The wiring family passed all four partition tests before it was
    added here — because nothing produced its titles, so ``Estate hook %``
    could have been missing from :data:`SURFACE_TITLE_PATTERNS` and the
    suite would have stayed green while a row about every hook on the box
    being down sat unresolvable in ``alerts``. Enumerating the rule
    functions is what makes the omission an error rather than a silence.
    """

    def test_every_public_judge_function_is_driven(self):
        import ast

        from sysadmin.estate import judgements

        rules = {
            name
            for name in dir(judgements)
            if name.startswith("judge_") and callable(getattr(judgements, name))
        }
        source = Path(__file__).read_text()
        driver = next(
            node
            for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.FunctionDef) and node.name == "_every_title"
        )
        called = {
            node.func.id
            for node in ast.walk(driver)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        # One alias exists and is named rather than resolved: `attention`
        # wraps `judge_attention` to supply the live `max_rows`. A second
        # alias would leave its rule uncovered and fail here, which is
        # the behaviour wanted — an alias is a way to hide a call.
        aliases = {"attention": "judge_attention"}
        covered = called | {aliases[name] for name in called & set(aliases)}
        assert rules - covered == set(), f"not driven by _every_title: {rules - covered}"

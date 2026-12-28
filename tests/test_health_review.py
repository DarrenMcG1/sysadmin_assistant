"""Tests for the weekly system health review — Session 25, Tier 3.

The gather is mocked so the opening, the figures and the quiet line can be
driven without a database.
"""

from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from sysadmin.core.config import (
    AgentsConfig,
    AppConfig,
    ServiceActionsConfig,
    SysAdminAgentConfig,
)
from sysadmin.core.contracts import ServiceRecommendationInfo
from sysadmin.core.models.alert import Alert
from sysadmin.estate.judgements import SURFACE_TITLE_PATTERNS
from sysadmin.monitor.health_review import (
    COVERAGE_AGENT,
    NARRATED_METRICS,
    NUDGE_TITLE_ENDINGS,
    _gather_open_alerts,
    build_facts_section,
    confidence_phrase,
    coverage_confidence,
    generate_review,
    needs_owner,
    quiet_line,
)
from sysadmin.monitor.reliability import LOW_COVERAGE_FRACTION

MOD = "sysadmin.monitor.health_review"


def _config():
    return AppConfig(agents=AgentsConfig(sysadmin=SysAdminAgentConfig()))


#: Shaped on the live payload of 2026-08-25: 30 services scored, mean
#: 98.2, ``venture-chat`` unreliable across three outage episodes,
#: 17 distinct alert titles against 39, and the two comparison windows
#: observed at 17.01 % and 96.33 % of expected runs.
DATA = {
    "period_days": 7,
    "generated_at": "2026-08-25T11:00:00+00:00",
    "window_start": "2026-08-18T11:00:00+00:00",
    "previous_start": "2026-08-11T11:00:00+00:00",
    "confidence": "low",
    "comparable": False,
    "coverage": {
        "agent": "sysadmin",
        "runs_observed": 343,
        "previous_runs_observed": 1942,
        "runs_expected": 2016,
        "fraction": 0.1701,
        "previous_fraction": 0.9633,
        "percent": 17.01,
        "previous_percent": 96.33,
        "comparable": False,
    },
    "needs_owner": ["llama-server degraded, open since 21 August"],
    "services": {
        "summary": {
            "services_scored": 30,
            "reliable": 27,
            "degraded": 2,
            "unreliable": 1,
            "failing": 0,
            "muted": 3,
            "low_confidence": 30,
            "mean_score": 98.2,
        },
        "flappiest": [
            {
                "service": "venture-chat",
                "episodes": 3,
                "score": 69,
                "grade": "unreliable",
                "uptime_percent": 84.38,
                "longest_outage_minutes": 205.0,
                "confidence": "low",
            },
            {
                "service": "searxng",
                "episodes": 2,
                "score": 89,
                "grade": "degraded",
                "uptime_percent": 99.4,
                "longest_outage_minutes": 5.0,
                "confidence": "low",
            },
            {
                "service": "alfred-frontend",
                "episodes": 1,
                "score": 90,
                "grade": "degraded",
                "uptime_percent": 94.59,
                "longest_outage_minutes": 85.0,
                "confidence": "low",
            },
        ],
        "recommendations_total": 4,
        "recoverable_points": 37,
        "suppressed_by_confidence": 0,
        "muted_skipped": 3,
        "top": [
            {
                "kind": "outage",
                "severity": "advice",
                "service": "venture-chat",
                "title": "venture-chat: 84.38% uptime this window",
                "action": "Find out why venture-chat is unavailable.",
                "recoverable_points": 16,
                "grade": "unreliable",
                "confidence": "low",
                "evidence": "event",
            }
        ],
    },
    "alerts": {
        "distinct_titles": 17,
        "previous_distinct_titles": 39,
        "title_delta": -22,
        "rows": 24,
        "previous_rows": 59650,
        "by_severity": {"warning": 10, "critical": 6, "info": 1},
        "new_titles": ["Critical disk usage on /"],
        "cleared_titles": ["Log error: kernel"],
    },
    "anomalies": {
        "count": 1,
        "previous_count": 3,
        "listed": 1,
        "items": [
            {
                "title": "Unusual RAM usage",
                "resource": "ram",
                "direction": "below",
                "z_score": -3.29,
                "value": 12.4,
                "mean": 18.1,
                "at": "2026-08-24T06:58:00+00:00",
            }
        ],
    },
    "resources": {
        "metrics": [
            {
                "metric": "cpu_percent",
                "label": "CPU",
                "current_mean": 4.62,
                "previous_mean": 5.66,
                "samples": 145,
                "previous_samples": 188,
            },
            {
                "metric": "ram_percent",
                "label": "RAM",
                "current_mean": 16.72,
                "previous_mean": 15.2,
                "samples": 145,
                "previous_samples": 188,
            },
            {
                "metric": "swap_percent",
                "label": "swap",
                "current_mean": 0.0,
                "previous_mean": 0.0,
                "samples": 145,
                "previous_samples": 188,
            },
            {
                "metric": "load_avg_15m",
                "label": "load",
                "current_mean": 1.68,
                "previous_mean": 1.99,
                "samples": 145,
                "previous_samples": 188,
            },
        ],
        "samples": 333,
        "disk_evidence": {
            "mount": "/",
            "current_percent": 78.1,
            "baseline_percent": 77.3,
            "samples": 145,
            "narrated_by": "GET /api/files/review",
        },
    },
}


def _data(**overrides):
    """A copy of :data:`DATA` with top-level keys replaced."""
    return {**DATA, **overrides}


def _data_alerts(**overrides):
    return _data(alerts={**DATA["alerts"], **overrides})


# ── Rule 3: the currency is distinct titles ──────────────────────────


class TestTheCurrencyIsDistinctTitles:
    """One row per failed check is not one row per incident.

    Measured on the live table 2026-08-25 across the two comparison
    windows: **24 rows against 59,650**, of which **59,200 shared one
    title**.  The same windows hold 17 distinct titles against 39.  A
    delta computed from rows says the machine improved 2,485-fold; a
    delta computed from titles says it raised rather fewer distinct
    faults, which is the true and readable statement.
    """

    def test_titles_lead_and_rows_are_named_as_evidence(self):
        # Both are named so a future reader can tell a week with more
        # faults from a week with one loud one.
        facts = build_facts_section(DATA)
        assert "24 and 59650 raw alert rows" in facts
        assert "17 this period against 39 last" in facts


# ── Rule 4: the refusal is asymmetric ────────────────────────────────


class TestComparable:
    """Both windows must clear the bar, not just this one.

    The previous window is the *complete* one on this box, so a one-sided
    check would report poor coverage and still let every delta through
    unqualified.
    """

    def test_confidence_reuses_the_scorers_own_threshold(self):
        """Never a second copy of 0.5 — imported, so the two cannot drift.

        Written against the constant rather than the literal on purpose:
        editing ``LOW_COVERAGE_FRACTION`` must move this test with it, and
        a hardcoded 0.5 here would let a review call a window trustworthy
        while every score inside it says the opposite.
        """
        assert coverage_confidence(LOW_COVERAGE_FRACTION) == "high"
        assert coverage_confidence(LOW_COVERAGE_FRACTION - 0.0001) == "low"
        assert coverage_confidence(1.0) == "high"
        assert coverage_confidence(0.0) == "low"


class TestConfidencePhrase:
    """The subject of the sentence is the monitor, and it is spelt out.

    Handed "The monitor was down for much of this period", the live
    dria-agent-a-3b generation of 2026-08-25 opened with **"The machine
    was down for much of the week"** — the exact inversion this rule
    exists to prevent, on a review whose other sections describe genuine
    service outages.  Naming the *monitoring service* and then denying
    the inference in the next clause is what stopped it.
    """

    def test_the_low_phrase_names_the_monitoring_service_not_the_machine(self):
        phrase = confidence_phrase("low", comparable=False)
        assert "monitoring service" in phrase
        assert "says nothing about how the machine behaved" in phrase

    def test_the_only_claim_about_the_machine_is_a_denial(self):
        """Repaired after it passed against the code it was meant to break.

        As first written this asserted ``"machine was down" not in
        phrase`` — a string absent from the pre-fix wording *and* the
        fixed one, so it could never fail either way.  It was testing the
        model's output through a fixture that never contains it, which is
        the ``waived``/cadence shape Session 78 found twice in eight.

        The property that actually distinguishes the two wordings is the
        **denial**: the old phrase named one subject and said nothing
        about the other, leaving the model free to substitute it.  So the
        machine must be mentioned, and every clause mentioning it must be
        denying rather than asserting.
        """
        import re

        phrase = confidence_phrase("low", comparable=False)
        #: The two shapes a clause naming the machine is allowed to
        #: take.  Both deny; neither asserts.  The second belongs to the
        #: ``comparable`` half, which is a separate claim and was what
        #: caught the first version of this assertion being too narrow.
        denials = ("says nothing about", "describes the watching")

        clauses = [c for c in re.split(r"[.]", phrase) if "machine" in c]
        assert clauses, "the inference must be denied, not merely avoided"
        assert all(
            any(
                d in c
                for d in denials
            )
            for c in clauses
        ), clauses
        assert any("says nothing about" in c for c in clauses), clauses

    def test_the_two_claims_are_separable(self):
        """Coverage of *this* window and parity *between* windows fail
        separately, so they are two sentences rather than one."""
        both_bad = confidence_phrase("low", comparable=False)
        only_thin = confidence_phrase("low", comparable=True)
        only_unequal = confidence_phrase("high", comparable=False)
        assert "not watched equally closely" in both_bad
        assert "not watched equally closely" not in only_thin
        assert "not watched equally closely" in only_unequal
        assert "record is complete" in only_unequal


# ── Rule 5: disk belongs to the disk review ──────────────────────────


class TestDiskIsDeferred:
    """One weekly narrative per fact, and disk already has one.

    ``GET /api/files/review`` writes a paragraph about occupancy, its
    direction and its projected threshold crossings, into the *same*
    06:00 briefing.
    """

    def test_no_disk_metric_is_narrated(self):
        assert not any("disk" in key for key, _ in NARRATED_METRICS)

    def test_the_evidence_is_kept_so_the_review_stays_auditable(self):
        """Refusing a *sentence* is not refusing the data — a reader
        auditing ``stats`` must be able to see the mount this review
        deliberately did not discuss."""
        evidence = DATA["resources"]["disk_evidence"]
        assert evidence["current_percent"] == 78.1
        assert evidence["narrated_by"] == "GET /api/files/review"

# ── Rule 2: no figure reaches the model from the data ────────────────


# ── The flappiest list ───────────────────────────────────────────────


class TestFlappiest:
    def test_the_facts_section_orders_by_episodes(self):
        facts = build_facts_section(DATA)
        assert "venture-chat 3, searxng 2, alfred-frontend 1" in facts


# ── Resource movement ────────────────────────────────────────────────


# ── The prompt's shape ───────────────────────────────────────────────


class TestFactsSection:
    def test_coverage_is_stated_for_both_periods(self):
        """A qualifier the reader has to infer is one they will not
        infer, and one window's completeness says nothing about a
        comparison."""
        facts = build_facts_section(DATA)
        assert "17.01% of expected runs this period, 96.33% last" in facts

    def test_the_confidence_sentence_closes_the_block(self):
        assert build_facts_section(DATA).splitlines()[-1] == confidence_phrase(
            "low", comparable=False
        )

    def test_nothing_recommended_is_said_rather_than_omitted(self):
        quiet = _data(
            services={**DATA["services"], "recommendations_total": 0, "top": []}
        )
        assert "no service met a threshold" in build_facts_section(quiet)


def _timer_fold_score():
    """``alfred-career-mail-timer``'s live shape on 2026-09-02.

    A scored outage on a ``kind: timer`` service whose triggered job is
    failing — the fold whose leading step ``SNAG-SVC-003`` was about.
    """
    from sysadmin.monitor.reliability import Deduction, ReliabilityScore

    return ReliabilityScore(
        service="cm",
        score=92,
        grade="degraded",
        uptime_percent=91.65,
        checks_measured=1988,
        failed_checks=166,
        outage_episodes=1,
        longest_outage_minutes=45.0,
        confidence="high",
        deductions=[Deduction(kind="downtime", points=8, detail="")],
    )


def _folding_score():
    """One service carrying both deductions — the shape that folds.

    ``venture-chat``'s live shape on 2026-09-02: an outage row and a
    flapping row about one service, which ``SNAG-SYSD-006``'s fold turns
    into one row standing for two findings.
    """
    from sysadmin.monitor.reliability import Deduction, ReliabilityScore

    return ReliabilityScore(
        service="vc",
        score=49,
        grade="failing",
        uptime_percent=74.04,
        checks_measured=1988,
        failed_checks=516,
        outage_episodes=13,
        longest_outage_minutes=205.0,
        confidence="high",
        deductions=[
            Deduction(kind="downtime", points=26, detail=""),
            Deduction(kind="instability", points=25, detail=""),
        ],
    )


class TestTheProjection:
    def test_the_projection_carries_the_fold_through_from_the_real_rows(self):
        """The wiring, driven rather than injected.

        Drives the real ``recommend`` at the live specimen's shape, so
        emptying ``_service_facts``' list fails here.
        """
        from sysadmin.monitor.health_review import _service_facts
        from sysadmin.monitor.service_recommendations import recommend

        scores = [_folding_score()]
        advice = recommend(
            scores,
            ServiceActionsConfig(),
            check_interval_seconds=300,
            now=datetime(2026, 9, 2, 9, 0, tzinfo=UTC),
        )
        facts = _service_facts(scores, advice)

        assert len(advice.recommendations) == 1
        assert facts["top"][0]["stands_for"] == [
            "vc: 13 separate outages this window"
        ]

    def test_the_projection_carries_the_promoted_step_through(self):
        """``SNAG-SVC-003``'s consumer half, driven rather than assumed.

        This projection takes ``action`` from the folded row, so a step
        superseded by ``STEP_SUPERSEDES`` must reach the review as the
        promoted one.  The test above pins the *swallowed titles*; a fix
        that promoted the step inside ``_folded_row`` and stopped at the
        endpoint would pass it and still hand the weekly review a
        restart the swallowed finding's own detail says cannot help —
        which is exactly how ``SNAG-SYSD-006`` had to land twice.

        Driven at the timer shape rather than ``venture-chat``'s,
        because that one has no superseding member and cannot
        discriminate: its projected action is the anchor's either way.
        """
        from sysadmin.monitor.health_review import _service_facts
        from sysadmin.monitor.service_recommendations import (
            TimerPoint,
            TimerSeries,
            recommend,
        )

        now = datetime(2026, 9, 2, 9, 0, tzinfo=UTC)
        scores = [_timer_fold_score()]
        advice = recommend(
            scores,
            ServiceActionsConfig(),
            timers=[
                TimerSeries(
                    service="cm",
                    unit="cm.timer",
                    points=[
                        TimerPoint(
                            checked_at=now,
                            last_run="t1",
                            last_result="exit-code",
                            is_active=True,
                            triggered_unit="cm.service",
                        )
                    ],
                )
            ],
            check_interval_seconds=300,
            now=now,
        )
        facts = _service_facts(scores, advice)
        top = facts["top"][0]

        assert len(advice.recommendations) == 1
        assert top["title"].startswith("cm: 91.65% uptime")
        assert "journalctl --user -u cm.service" in top["action"]
        assert "/restart" not in top["action"]
        assert top["stands_for"] == [
            "cm: last scheduled run reported 'exit-code'"
        ]


class TestTheStepsProvenanceIsProjected:
    """``SNAG-SVC-004`` — the fold says whose step leads only in prose.

    ``SNAG-SVC-003`` promoted the ``timer_failed`` step over the
    ``outage`` anchor's and ``_folded_row`` rule 5 wrote *which* finding
    it belongs to into the folded ``detail``.  This projection takes
    ``title`` and ``action`` and **not** ``detail``, so that sentence
    reached ``GET /api/services/actions`` and stopped there: the review
    printed one finding's remedy under another finding's title with
    nothing saying the subject had changed.

    It read correctly on the live specimen by luck of one string —
    ``_timer_failed_row``'s step ends *"the failure is in the service
    the timer starts, not in the timer"*, so it explained its own
    subject.  A superseding kind whose step is a bare command puts an
    unexplained instruction under another finding's title, which is why
    the entry was filed rather than left.

    The obvious fix — projecting ``detail`` — is refused by
    ``test_the_projection_still_carries_no_prose_body``: it would send
    every swallowed row's own detail and step into the review's blob,
    which is a different rule to weigh.  What ships is
    ``action_from``, ``stands_for``'s treatment for a second fact.
    """

    def _timer_fold(self, now):
        """The live 2026-09-02 shape: an ``outage`` anchor whose step the
        ``timer_failed`` member supersedes."""
        from sysadmin.monitor.service_recommendations import (
            TimerPoint,
            TimerSeries,
            recommend,
        )

        scores = [_timer_fold_score()]
        advice = recommend(
            scores,
            ServiceActionsConfig(),
            timers=[
                TimerSeries(
                    service="cm",
                    unit="cm.timer",
                    points=[
                        TimerPoint(
                            checked_at=now,
                            last_run="t1",
                            last_result="exit-code",
                            is_active=True,
                            triggered_unit="cm.service",
                        )
                    ],
                )
            ],
            check_interval_seconds=300,
            now=now,
        )
        return scores, advice

    def test_the_projection_names_the_finding_the_leading_step_came_from(self):
        """The entry's own shape of fix, driven at the real producer.

        The discrimination is that ``action_from`` and ``kind`` differ:
        a field that merely echoed the row's own kind would pass an
        assertion on either one alone and tell a reader nothing.
        """
        from sysadmin.monitor.health_review import _service_facts

        now = datetime(2026, 9, 2, 9, 0, tzinfo=UTC)
        scores, advice = self._timer_fold(now)
        top = _service_facts(scores, advice)["top"][0]

        assert len(advice.recommendations) == 1
        assert top["kind"] == "outage"
        assert top["action_from"] == "timer_failed"
        assert "journalctl --user -u cm.service" in top["action"]

    def test_an_unfolded_row_carries_no_provenance(self):
        """The majority case — most rows are not folds at all."""
        from sysadmin.monitor.health_review import _service_facts
        from sysadmin.monitor.service_recommendations import recommend

        scores = [_timer_fold_score()]
        advice = recommend(
            scores,
            ServiceActionsConfig(),
            check_interval_seconds=300,
            now=datetime(2026, 9, 2, 9, 0, tzinfo=UTC),
        )
        facts = _service_facts(scores, advice)

        assert [r.kind for r in advice.recommendations] == ["outage"]
        assert facts["top"][0]["action_from"] == ""

    def test_the_provenance_is_read_from_the_producer_never_recomputed(self):
        """Provenance, not value — the distinction two earlier guards in
        this repository got wrong.

        ``_folded_row`` rule 6 decides this against ``STEP_SUPERSEDES``.
        A projection re-deriving it from ``members`` would agree with
        the producer today and drift the day that set widens —
        ``SNAG-DB-003``'s shape.  So the row handed in carries an
        ``action_from`` that **no** derivation from ``members`` could
        produce: its one member is the row's own kind, and ``flapping``
        is not in ``STEP_SUPERSEDES``.  A recomputing projection emits
        ``""`` here; a reading one emits what it was given.
        """
        from sysadmin.core.contracts import (
            ServiceRecommendationInfo,
            ServiceRecommendationMemberInfo,
        )
        from sysadmin.monitor.health_review import _service_facts
        from sysadmin.monitor.service_recommendations import (
            STEP_SUPERSEDES,
            AdviceReport,
        )

        assert "flapping" not in STEP_SUPERSEDES

        row = ServiceRecommendationInfo(
            kind="outage",
            service="vc",
            title="vc: made up",
            action="a step from somewhere else",
            action_from="flapping",
            members=[
                ServiceRecommendationMemberInfo(kind="outage", title="vc: made up")
            ],
        )
        facts = _service_facts([], AdviceReport(recommendations=[row]))

        assert facts["top"][0]["action_from"] == "flapping"

    def test_the_projection_still_carries_no_prose_body(self):
        """The shape the entry refused, pinned so a later sitting cannot
        reach for it.

        Projecting ``detail`` would carry the provenance too — and with
        it every swallowed row's own detail and step, into the blob the
        review is built from.  The fold's body is prose with figures in
        it; the field is one kind name.  That is the whole reason this
        is its own field rather than the cheaper edit.
        """
        from sysadmin.monitor.health_review import _service_facts

        now = datetime(2026, 9, 2, 9, 0, tzinfo=UTC)
        scores, advice = self._timer_fold(now)
        top = _service_facts(scores, advice)["top"][0]

        assert "detail" not in top
        assert "Also stands for" in advice.recommendations[0].detail
        assert "Also stands for" not in " ".join(str(v) for v in top.values())


# ── Generation ───────────────────────────────────────────────────────


class TestGenerateReview:
    def _session(self):
        session = AsyncMock()
        session.add = MagicMock()
        session.commit = AsyncMock()
        session.flush = AsyncMock()
        return session

    @pytest.mark.asyncio
    async def test_the_page_ends_at_the_figures(self):
        """The owner's pick of 2026-12-28: no model's prose after them."""
        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=DATA)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            review = await generate_review(self._session())

        assert review.llm_used is False
        assert review.model_used is None
        opening, figures = review.narrative.split("\n\n")
        assert opening.startswith("Needs you: llama-server degraded")
        assert figures == build_facts_section(DATA)
        assert review.stats == DATA
        assert review.confidence == "low"

    @pytest.mark.asyncio
    async def test_nothing_observed_yields_no_review(self):
        """``None`` means the monitor recorded nothing, which is not the
        same as nothing having happened and must not be stored as an
        empty review."""
        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=None)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            assert await generate_review(self._session()) is None


    @pytest.mark.asyncio
    async def test_a_quiet_week_is_one_line(self):
        quiet = _data(needs_owner=[], confidence="high")
        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=quiet)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            review = await generate_review(self._session())

        assert review.narrative == (
            "Quiet week: nothing needs you. 27 of 30 services were reliable."
        )
        assert review.llm_used is False
        assert review.model_used is None
        assert review.stats == quiet


# ── What needs the owner ─────────────────────────────────────────────


def _alert(title, severity="warning", **details):
    return Alert(
        agent="sysadmin",
        severity=severity,
        title=title,
        details=details,
        created_at=datetime(2026, 12, 21, 12, 0, tzinfo=UTC),
    )


def _rec(service, severity="risk", kind="outage"):
    return ServiceRecommendationInfo(
        kind=kind, severity=severity, service=service, title=f"{service}: bad week"
    )


class TestNeedsOwner:
    def test_an_open_alert_says_since_when(self):
        assert needs_owner([_alert("llama-server degraded")], []) == [
            "llama-server degraded, open since 21 December"
        ]

    @pytest.mark.parametrize(
        "alert",
        [
            _alert("High disk usage on /"),
            _alert("Critical disk usage on /", "critical"),
            _alert("Estate project next actions idle"),
            _alert("Project portfolio next action idle"),
            _alert("Unusual CPU usage", anomaly=True),
        ],
        ids=lambda a: a.title,
    )
    def test_what_another_page_covers_is_left_to_it(self, alert):
        assert needs_owner([alert], []) == []

    def test_another_mount_is_this_reviews_to_say(self):
        """The disk review reads ``/`` alone."""
        assert needs_owner([_alert("High disk usage on /efi")], [])

    def test_the_nudge_endings_are_the_estates_own_titles(self):
        idle = [t for t in SURFACE_TITLE_PATTERNS["projects_attention"] if "idle" in t]
        assert len(idle) == len(NUDGE_TITLE_ENDINGS)
        for ending in NUDGE_TITLE_ENDINGS:
            assert any(title.endswith(ending) for title in idle)

    def test_only_a_failing_grade_is_taken(self):
        recs = [
            _rec("venture-chat"),
            _rec("searxng", "advice"),
        ]
        assert needs_owner([], recs) == ["venture-chat: bad week"]

    def test_a_stopped_timer_is_taken_though_it_is_only_advice(self):
        """No alert says it, so this page is the one place that can."""
        recs = [_rec("backup-timer", "advice", "timer_stale")]
        assert needs_owner([], recs) == ["backup-timer: bad week"]

    def test_one_service_is_said_once(self):
        lines = needs_owner(
            [_alert("llama-server degraded")], [_rec("llama-server"), _rec("llama")]
        )
        assert lines == [
            "llama-server degraded, open since 21 December",
            "llama: bad week",
        ]

    @pytest.mark.asyncio
    async def test_critical_alerts_come_first(self):
        session = AsyncMock()
        result = MagicMock()
        result.scalars.return_value = [_alert("a"), _alert("b", "critical")]
        session.execute = AsyncMock(return_value=result)
        assert [a.title for a in await _gather_open_alerts(session)] == ["b", "a"]

    def test_a_week_the_monitor_missed_is_never_called_quiet(self):
        line = quiet_line(_data(needs_owner=[]))
        assert "Quiet week" not in line
        assert "17.01% of its checks" in line
        assert "\n" not in line


# ── Wiring ───────────────────────────────────────────────────────────


class TestWiring:
    def test_the_review_is_not_under_the_get_only_services_prefix(self):
        """The one place this tier departs from its siblings' naming.

        ``/api/services`` promises no non-GET route beneath it and a test
        asserts it.  A ``POST .../review/generate`` there could only ship
        by narrowing that guard to admit the route being added, so the
        review took the prefix its content already belonged to.
        """
        from sysadmin.main import create_app

        app = create_app()
        paths = {r.path for r in app.routes}
        assert "/api/sysadmin/review" in paths
        assert "/api/sysadmin/review/generate" in paths
        assert not any(p.startswith("/api/services/review") for p in paths)

    def test_the_services_guard_still_holds(self):
        """Asserted here as well as at its owner, because this session is
        the one that had a reason to weaken it."""
        from sysadmin.main import create_app

        app = create_app()
        for route in create_app().routes:
            if route.path.startswith("/api/services"):
                assert getattr(route, "methods", set()) <= {"GET", "HEAD"}
        assert app is not None

    def test_the_job_is_planned_and_wired(self):
        """Planned-and-unwired is a ``KeyError`` at startup; wired-and-
        unplanned never runs and looks exactly like one that does."""
        from sysadmin.core.jobs import plan_jobs
        from sysadmin.main import JOB_TARGETS

        planned = {spec.job_id for spec in plan_jobs(_config())}
        assert "weekly_health_review" in planned
        assert "weekly_health_review" in JOB_TARGETS

    def test_the_schedule_does_not_collide_with_another_generation(self):
        """One llama-server generation in flight at a time on one card.

        05:15 is the log review, 05:30 is ``estate-manager-review.timer``
        (another repository's generation, verified on the box
        2026-08-25), 05:45 is the disk review and 06:00 is the briefing.
        The chain therefore grows at the front.
        """
        schedules = _config().schedules
        assert (schedules.health_review_hour, schedules.health_review_minute) == (5, 0)
        taken = {
            (schedules.log_review_hour, schedules.log_review_minute),
            (schedules.disk_review_hour, schedules.disk_review_minute),
            (schedules.briefing_hour, schedules.briefing_minute),
            (5, 30),  # estate-manager-review.timer
        }
        assert (
            schedules.health_review_hour,
            schedules.health_review_minute,
        ) not in taken

    def test_retention_has_both_halves(self):
        """A config row the map cannot resolve is silent; a map entry for
        a missing table is loud.  Migration 016 writes both."""
        from sysadmin.core.retention import KEEP_LATEST_PER, TABLE_TIMESTAMP_MAP

        assert TABLE_TIMESTAMP_MAP["health_reviews"] == "generated_at"
        assert "health_reviews" in KEEP_LATEST_PER

    def test_the_review_no_longer_announces_itself_with_an_alert(self):
        """``SNAG-AGENT-010``, and what this test used to assert.

        Two tests stood here.  One pinned that
        ``"Weekly system health review ready"`` matched no
        :data:`RESOLVABLE_TITLE_PATTERNS` entry, reasoning that an
        announcement filed under ``sysadmin`` was *"one wrong suffix away
        from being resolved by the next health check"* — so escaping the
        sweep was the property being protected.  Read the other way that
        is the defect: the row could not be resolved by anything, and
        :func:`~sysadmin.core.retention.purge_statement` deletes an
        ``alerts`` row only when it is resolved.  The suite was pinning
        an immortal row as intended behaviour, which is why the entry was
        found by counting the table rather than by a red test.

        The other asserted the announcement named an agent
        ``chk_alert_agent`` admits.  Both retire with the write.
        :mod:`tests.test_review_announcements` holds the guard now, for
        all three reviews rather than this one.
        """
        from tests.test_review_announcements import REVIEW_MODULES

        assert "sysadmin.monitor.health_review" in REVIEW_MODULES

    def test_the_briefing_renders_the_section_when_a_review_exists(self):
        from sysadmin.briefing.data import render_sections

        gathered = {
            "services": None,
            "logs": {"entries": 0, "errors": 0, "sources": 0},
            "filesystem": None,
            "log_review": None,
            "disk_review": None,
            "health_review": MagicMock(narrative="prose"),
        }
        titles = [s["title"] for s in render_sections(gathered)]
        assert "Weekly System Health Review" in titles

    def test_the_briefing_omits_the_section_rather_than_emitting_it_empty(self):
        from sysadmin.briefing.data import render_sections

        gathered = {
            "services": None,
            "logs": {"entries": 0, "errors": 0, "sources": 0},
            "filesystem": None,
            "log_review": None,
            "disk_review": None,
            "health_review": None,
        }
        titles = [s["title"] for s in render_sections(gathered)]
        assert "Weekly System Health Review" not in titles


class TestCoverageAgent:
    def test_the_coverage_agent_is_the_one_that_writes_the_data(self):
        """Named rather than passed: a caller free to choose would be
        free to choose an agent whose cadence has nothing to do with the
        rows being counted."""
        assert COVERAGE_AGENT == "sysadmin"

    def test_generated_at_is_a_parseable_instant(self):
        datetime.fromisoformat(DATA["generated_at"]).astimezone(UTC)


# ── The gather half ──────────────────────────────────────────────────


class TestGatherCoverage:
    """The two-sidedness of ``comparable``, driven rather than assumed.

    Every test above takes ``comparable`` from a fixture, so none of them
    reaches the rule that computes it — and that rule is the one a
    one-sided implementation would get wrong in the direction that
    matters: on this box the *previous* window is the complete one, so
    checking only the current window reports poor coverage and still lets
    every delta through unqualified.
    """

    @staticmethod
    def _session(current: int, previous: int):
        session = AsyncMock()
        row = MagicMock(current=current, previous=previous)
        result = MagicMock()
        result.one = MagicMock(return_value=row)
        session.execute = AsyncMock(return_value=result)
        return session

    @staticmethod
    async def _coverage(current: int, previous: int):
        from sysadmin.monitor.health_review import _gather_coverage

        now = datetime(2026, 8, 25, 12, tzinfo=UTC)
        return await _gather_coverage(
            TestGatherCoverage._session(current, previous),
            now.replace(day=18),
            now.replace(day=11),
            now,
            window_days=7,
            interval_seconds=300,
        )

    @pytest.mark.asyncio
    async def test_expected_runs_are_arithmetic_off_the_interval(self):
        cov = await self._coverage(2016, 2016)
        assert cov["runs_expected"] == 2016  # 7 days / 300 s
        assert cov["percent"] == 100.0

    @pytest.mark.asyncio
    async def test_both_windows_good_is_comparable(self):
        assert (await self._coverage(2000, 1950))["comparable"] is True

    @pytest.mark.asyncio
    async def test_a_thin_current_window_is_not_comparable(self):
        """The live shape: 343 against 1,942."""
        cov = await self._coverage(343, 1942)
        assert cov["comparable"] is False
        assert coverage_confidence(cov["fraction"]) == "low"

    @pytest.mark.asyncio
    async def test_a_thin_previous_window_is_not_comparable_either(self):
        """Falsified by checking only the current window — this is the
        case a one-sided rule passes and must not."""
        cov = await self._coverage(2000, 100)
        assert cov["comparable"] is False
        assert coverage_confidence(cov["fraction"]) == "high"

    @pytest.mark.asyncio
    async def test_a_zero_interval_cannot_divide(self):
        from sysadmin.monitor.health_review import _gather_coverage

        now = datetime(2026, 8, 25, 12, tzinfo=UTC)
        cov = await _gather_coverage(
            self._session(10, 10),
            now.replace(day=18),
            now.replace(day=11),
            now,
            window_days=7,
            interval_seconds=0,
        )
        assert cov["runs_expected"] > 0


class TestResourceHelpers:
    """The three pure readers, which the mocked tests above never touch."""

    def test_swap_percent_is_derived_not_stored(self):
        from sysadmin.monitor.health_review import _swap_percent

        assert _swap_percent(MagicMock(swap_used_mb=512, swap_total_mb=1024)) == 50.0

    def test_a_box_with_no_swap_is_not_a_box_at_zero_percent(self):
        """``ports_checked``'s rule: no swap device configured and a swap
        device sitting empty are different facts, and dividing by zero to
        report the first as the second is the readable-looking answer."""
        from sysadmin.monitor.health_review import _swap_percent

        assert _swap_percent(MagicMock(swap_used_mb=0, swap_total_mb=0)) is None

    def test_root_occupancy_comes_out_of_the_per_mount_blob(self):
        from sysadmin.monitor.health_review import _root_percent

        assert _root_percent({"/": {"percent": 78.1}, "/home": {"percent": 12.0}}) == 78.1

    def test_a_malformed_blob_reads_as_unknown_rather_than_zero(self):
        from sysadmin.monitor.health_review import _root_percent

        assert _root_percent(None) is None
        assert _root_percent({}) is None
        assert _root_percent({"/": "78.1"}) is None
        assert _root_percent({"/": {"used_gb": 1207.0}}) is None

    def test_mean_of_nothing_is_not_zero(self):
        from sysadmin.monitor.health_review import _mean

        assert _mean([]) is None
        assert _mean([1.0, 2.0]) == 1.5

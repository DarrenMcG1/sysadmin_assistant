"""Tests for the weekly log review — Session 27, Tier 3.

The gather is mocked so the opening, the figures and the quiet line can be
driven without a database.
"""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from sysadmin.core.config import AgentsConfig, AppConfig, LogAggregatorConfig
from sysadmin.core.review_opening import build_opening
from sysadmin.monitor.log_actions import (
    RecommendationKind,
)
from sysadmin.monitor.log_review import (
    _errors_in,
    _need_line,
    build_facts_section,
    confidence_phrase,
    gather_review_data,
    generate_review,
    quiet_line,
)
from sysadmin.monitor.log_trends import (
    ChangeKind,
    Confidence,
    LogTrendReport,
    SignatureTrend,
)

MOD = "sysadmin.monitor.log_review"


def _config():
    return AppConfig(agents=AgentsConfig(log_aggregator=LogAggregatorConfig()))


#: Shaped on the live payload of 2026-08-18 — 11 recommendations, one of
#: them the mosquitto incident carrying six signatures, and the two
#: kernel Bluetooth rows at 39,885 apiece.
DATA = {
    "period_days": 7,
    "generated_at": "2026-08-18T09:00:00+00:00",
    "window_start": "2026-08-11T09:00:00+00:00",
    "confidence": "medium",
    "truncated": False,
    "declared_noise": 0,
    "needs_owner": [
        "mosquitto, new, 6 times across 6 signatures: Main process exited"
    ],
    "actions": {
        "total": 11,
        "by_kind": {"new_signature": 8, "surge": 1, "noise": 2},
        "risk_count": 9,
        "top": [
            {
                "kind": "new_signature",
                "severity": "risk",
                "title": "New incident: mosquitto.service then estate-broker-provision.service",
                "action": "Read the journal around the first sighting.",
                "source": "mosquitto.service",
                "signature": "Main process exited, code=dumped, status=N/ABRT",
                "alert_title": "Log error: mosquitto.service — Main process exited",
                "occurrences": 6,
                "member_count": 6,
                "members": ["Failed with result 'core-dump'."],
            },
            {
                "kind": "surge",
                "severity": "risk",
                "title": "venture-assistant-backend.service fault up 2.6x",
                "action": "Read the journal for this unit.",
                "source": "venture-assistant-backend.service",
                "signature": "Task exception was never retrieved",
                "alert_title": "Log warning: venture-assistant-backend.service",
                "occurrences": 26,
                "member_count": 0,
                "members": [],
            },
            {
                "kind": "noise",
                "severity": "advice",
                "title": "kernel: 39885 occurrences, unchanged",
                "action": "Add the block below to config.yaml, then reload.",
                "source": "kernel",
                "signature": "Bluetooth: hciN: Failed to set up firmware (-N)",
                "alert_title": "Log error: kernel — Bluetooth: hciN",
                "occurrences": 39885,
                "member_count": 0,
                "members": [],
            },
        ],
    },
    "signatures": {
        "distinct": 46,
        "by_change": {"new": 8, "returned": 2, "steady": 36},
        "new": 8,
        "groups_read": 56,
    },
    "sources": [
        {
            "source": "kernel",
            "current_errors": 79771,
            "previous_errors": 66,
            "error_delta": 79705,
            "current_warnings": 0,
            "previous_warnings": 0,
            "warning_delta": 0,
            "new_signatures": 1,
        },
        {
            "source": "sportsanalyser-frontend.service",
            "current_errors": 1,
            "previous_errors": 3,
            "error_delta": -2,
            "current_warnings": 5,
            "previous_warnings": 12,
            "warning_delta": -7,
            "new_signatures": 0,
        },
    ],
    "coverage": {
        "runs_observed": 7006,
        "runs_expected": 20160,
        "runs_truncated": 120,
        "runs_instrumented": 7006,
    },
}


class TestFactsSection:
    """Every real number lives here, computed and prepended deterministically."""

    def test_it_carries_the_counts_the_prompt_was_denied(self):
        facts = build_facts_section(DATA)
        assert "46 distinct fault signatures" in facts
        assert "8 of them first seen" in facts

    def test_it_does_not_repeat_what_the_opening_said(self):
        assert "mosquitto" not in build_facts_section(DATA)

    def test_confidence_is_stated_in_words_not_left_to_be_inferred(self):
        assert "counts are floors" in build_facts_section(DATA)

    def test_a_truncated_read_says_so(self):
        facts = build_facts_section({**DATA, "truncated": True})
        assert "over a subset" in facts

    def test_nothing_recommended_is_said_rather_than_omitted(self):
        data = {**DATA, "actions": {"total": 0, "by_kind": {}, "risk_count": 0, "top": []}}
        assert "nothing recommended" in build_facts_section(data)


class TestConfidencePhrase:
    def test_low_refuses_to_let_the_window_read_as_quiet(self):
        phrase = confidence_phrase(Confidence.LOW.value)
        assert "should be read as quiet" in phrase

    def test_high_says_the_window_was_read(self):
        assert confidence_phrase(Confidence.HIGH.value) == "The whole period was read."


def _trend(severity: str, title: str):
    return SimpleNamespace(severity=severity, alert_title=title)


def _rec(title: str, *, severity="risk", kind="new_signature", occurrences=1, members=()):
    def fault(name):
        return SimpleNamespace(
            source="x.service", signature=f"said {name}", alert_title=name
        )

    rec = fault(title)
    rec.severity = severity
    rec.kind = RecommendationKind(kind)
    rec.occurrences = occurrences
    rec.members = tuple(fault(m) for m in members)
    return rec


class TestNeedsOwner:
    """Tier 2 ranks every new signature ``risk``; the level splits them."""

    REPORT = SimpleNamespace(
        signatures=[
            _trend("error", "err"),
            _trend("critical", "crit"),
            _trend("warning", "warn"),
        ]
    )

    def _lines(self, *recs):
        found = [(rec, _errors_in(rec, self.REPORT)) for rec in recs]
        return [_need_line(rec, faults[0]) for rec, faults in found if faults]

    def test_errors_need_the_owner_and_warnings_do_not(self):
        assert self._lines(
            _rec("err"), _rec("warn"), _rec("crit", kind="surge", occurrences=3)
        ) == ["x, new, once: said err", "x, growing, 3 times: said crit"]

    @pytest.mark.asyncio
    async def test_an_error_leads_a_louder_warning_everywhere(self):
        """Live 2026-12-27: the page opened with errors, and its prose
        then ranked three kernel warnings above them."""
        now = datetime(2026, 12, 27, 12, 0, tzinfo=UTC)

        def trend(severity, count):
            return SignatureTrend(
                signature=severity,
                alert_title=f"Log {severity}: x — {severity}",
                source="x.service",
                severity=severity,
                sample=severity,
                current=count,
                previous=0,
                total=count,
                first_seen=now - timedelta(hours=count),
                last_seen=now,
                change=ChangeKind.NEW,
            )

        report = LogTrendReport(
            generated_at=now,
            window_days=7,
            window_start=now - timedelta(days=7),
            previous_start=now - timedelta(days=14),
            confidence=Confidence.HIGH,
            signatures=[trend("warning", 9), trend("error", 1)],
        )
        with (
            patch(f"{MOD}.build_trend_report", new=AsyncMock(return_value=report)),
            patch(f"{MOD}.get_config", return_value=_config()),
            patch(f"{MOD}.log_source_scopes", return_value={}),
            patch(f"{MOD}.unit_relations", return_value={}),
        ):
            data = await gather_review_data(AsyncMock())

        assert len(data["needs_owner"]) == 1
        assert "error" in data["needs_owner"][0]
        assert [t["signature"] for t in data["actions"]["top"]] == ["error", "warning"]

    def test_an_incident_counts_when_only_a_folded_line_is_an_error(self):
        """The live row of 2026-12-21: the USB stick's incident is anchored
        on a warning and holds an error, so the error is what is quoted."""
        rec = _rec("warn", occurrences=4, members=("warn", "err"))
        assert self._lines(rec) == ["x, new, 4 times across 2 signatures: said err"]

    def test_long_standing_noise_is_advice_even_at_error_level(self):
        assert self._lines(_rec("err", severity="advice", kind="noise")) == []

    def test_the_error_survives_a_card_that_cuts_at_ninety(self):
        """Alfred's digest card, ``components/digest/summary.ts``."""
        rec = _rec("err", occurrences=4)
        rec.source = "venture-assistant-backend.service"
        rec.signature = "N-N-N N:N:N,N ERROR app.main: reddit fetch failed [httpx.X]"
        line = build_opening(self._lines(rec), "GET /x")
        assert "reddit fetch failed" in line[:90]


class TestQuietLine:
    def _data(self, **overrides):
        actions = {**DATA["actions"], "risk_count": 0}
        return {**DATA, "needs_owner": [], "actions": actions, **overrides}

    def test_a_week_read_in_full_is_one_plain_line(self):
        assert quiet_line(self._data(confidence="high")) == (
            "Quiet week: nothing needs you. No new or growing errors in the logs."
        )

    def test_the_warnings_left_out_are_counted(self):
        data = self._data(confidence="high", actions={"risk_count": 3})
        assert "and 3 new or growing warnings" in quiet_line(data)

    def test_a_small_gap_is_said(self):
        assert "a small part of the week went unread" in quiet_line(self._data())

    @pytest.mark.parametrize("gap", [{"confidence": "low"}, {"truncated": True}])
    def test_an_unread_week_is_never_called_quiet(self, gap):
        line = quiet_line(self._data(**gap))
        assert "Quiet week" not in line
        assert "went unread" in line
        assert "\n" not in line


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
        assert opening.startswith("Needs you: mosquitto, new, 6 times")
        assert figures == build_facts_section(DATA)
        assert review.stats == DATA

    @pytest.mark.asyncio
    async def test_confidence_is_stored_on_the_row_not_only_in_stats(self):
        """A consumer decides whether to show the review on it."""
        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=DATA)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            review = await generate_review(self._session())

        assert review.confidence == "medium"

    @pytest.mark.asyncio
    async def test_a_quiet_week_is_one_line(self):
        quiet = {**DATA, "needs_owner": []}
        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=quiet)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            review = await generate_review(self._session())

        assert review.narrative == quiet_line(quiet)
        assert "\n" not in review.narrative
        assert review.llm_used is False
        assert review.model_used is None
        assert review.stats == quiet

    @pytest.mark.asyncio
    async def test_nothing_observed_is_no_review_at_all(self):
        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=None)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            assert await generate_review(self._session()) is None

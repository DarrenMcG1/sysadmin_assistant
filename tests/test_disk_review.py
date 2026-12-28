"""Tests for the weekly disk review (Session 24 Tier 3).

The gather is mocked in the generation tests, and driven against rows
built here in its own.
"""

from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from sysadmin.core.config import AgentsConfig, AppConfig, FileOrganiserConfig
from sysadmin.files.models.disk_review import DiskReview
from sysadmin.files.models.filesystem_audit import FilesystemAudit
from sysadmin.files.review import (
    build_facts_section,
    gather_review_data,
    generate_review,
    needs_owner,
    run_weekly_review,
)

MOD = "sysadmin.files.review"
BASE = datetime(2026, 8, 1, 12, 0, tzinfo=UTC)


def _audit(
    scanned_days_ago: float = 0,
    reclaimable_mb: int = 0,
    findings: dict | None = None,
    **counts,
) -> FilesystemAudit:
    row = FilesystemAudit(
        scan_root="/home/gaddi",
        total_reclaimable_mb=reclaimable_mb,
        findings=findings or {},
        duplicate_groups_count=counts.get("duplicates", 0),
        old_downloads_count=counts.get("downloads", 0),
        misplaced_files_count=counts.get("misplaced", 0),
        large_files_count=counts.get("large", 0),
        empty_dirs_count=counts.get("empty", 0),
        similar_folders_count=counts.get("similar", 0),
        stale_project_dirs_count=counts.get("stale_dirs", 0),
    )
    row.id = f"audit-{scanned_days_ago}"
    row.scanned_at = datetime.now(UTC) - timedelta(days=scanned_days_ago)
    return row


def _downloads(count: int, size_mb: float) -> dict:
    return {
        "old_downloads": [
            {"path": f"/d/{i}", "days_old": 90, "size_mb": size_mb}
            for i in range(count)
        ]
    }


def _rebuildable(count: int, size_mb: float) -> dict:
    return {
        "stale_project_dirs": [
            {"path": f"/p/{i}/target", "size_mb": size_mb, "type": "target"}
            for i in range(count)
        ]
    }


def _result_first(row):
    result = MagicMock()
    result.scalars.return_value.first.return_value = row
    return result


def _disk_rows(percents: list[float], mount: str = "/") -> list:
    return [
        MagicMock(
            recorded_at=BASE + timedelta(days=i),
            disk_usage={mount: {"total_gb": 500.0, "percent": pct}},
        )
        for i, pct in enumerate(percents)
    ]


def _gather_session(latest, baseline, disk_rows):
    """Three executes: latest audit, baseline audit, resource snapshots."""
    session = AsyncMock()
    snapshots = MagicMock()
    snapshots.all.return_value = disk_rows
    session.execute = AsyncMock(
        side_effect=[_result_first(latest), _result_first(baseline), snapshots]
    )
    return session


def _config():
    return AppConfig(agents=AgentsConfig(file_organiser=FileOrganiserConfig()))


DATA = {
    "period_days": 7,
    "needs_owner": [
        "disk / is 78.0% full, on course to cross 80% around 2026-08-10. Largest "
        "saving, 24.4 GB: Delete 50 rebuildable dependency directories"
    ],
    "disk": {
        "mount": "/",
        "current_percent": 78.0,
        "baseline_percent": 74.0,
        "delta_pp": 4.0,
        "samples": 7,
        "projection": {
            "percent": 80.0,
            "state": "projected",
            "days_from_now": 4.0,
            "date": "2026-08-10",
        },
    },
    "audit": {
        "scanned_at": "2026-08-06T09:00:00+00:00",
        "baseline_scanned_at": "2026-07-30T09:00:00+00:00",
        "stale_dirs_mb": 25000,
        "stale_dirs_delta_mb": 1200,
        "counts": {
            "duplicate_groups": {"now": 200, "delta": 12},
            "old_downloads": {"now": 11400, "delta": -340},
            "misplaced_files": {"now": 11877, "delta": 2100},
        },
    },
    "actions": {
        "top": [
            {
                "kind": "rebuildable_dirs",
                "title": "Delete 50 rebuildable dependency directories",
                "severity": "advice",
                "reclaimable_mb": 25000.0,
                "action": "Delete by hand",
            },
            {
                "kind": "downloads",
                "title": "Clear 11400 stale downloads",
                "severity": "advice",
                "reclaimable_mb": 900.0,
                "action": "POST /api/files/clean/downloads",
            },
        ],
        "by_kind": {
            "rebuildable_dirs": {"now_mb": 25000.0, "delta_mb": 1200.0},
            "downloads": {"now_mb": 900.0, "delta_mb": -340.0},
            "empty_dirs": {"now_mb": 0.0, "delta_mb": None},
        },
        "total_reclaimable_mb": 25900.0,
        "risk_count": 0,
        "action_count": 4,
    },
}


class TestGatherReviewData:
    @pytest.mark.asyncio
    async def test_two_tables_feed_one_picture(self):
        """Occupancy comes from resource_snapshots, junk from the audit."""
        session = _gather_session(
            _audit(0, reclaimable_mb=25000, downloads=11400),
            _audit(7, reclaimable_mb=23800, downloads=11740),
            _disk_rows([74.0, 75.0, 76.0, 77.0, 78.0]),
        )
        with patch(f"{MOD}.get_config", return_value=_config()):
            data = await gather_review_data(session)

        assert data["disk"]["current_percent"] == 78.0
        assert data["disk"]["baseline_percent"] == 74.0
        assert data["disk"]["delta_pp"] == 4.0
        assert data["audit"]["stale_dirs_delta_mb"] == 1200
        assert data["audit"]["counts"]["old_downloads"]["delta"] == -340

    @pytest.mark.asyncio
    async def test_no_baseline_gives_none_deltas_not_zero(self):
        """"Unchanged" and "unknown" are different answers."""
        session = _gather_session(
            _audit(0, reclaimable_mb=25000, downloads=100), None, _disk_rows([70.0])
        )
        with patch(f"{MOD}.get_config", return_value=_config()):
            data = await gather_review_data(session)

        assert data["audit"]["stale_dirs_delta_mb"] is None
        assert data["audit"]["counts"]["old_downloads"]["delta"] is None
        assert data["disk"]["delta_pp"] is None

    @pytest.mark.asyncio
    async def test_a_lone_audit_is_not_its_own_baseline(self):
        """Comparing a row with itself would report a spurious "no change"."""
        only = _audit(0, reclaimable_mb=25000)
        session = _gather_session(only, only, _disk_rows([70.0, 71.0]))
        with patch(f"{MOD}.get_config", return_value=_config()):
            data = await gather_review_data(session)

        assert data["audit"]["baseline_scanned_at"] is None
        assert data["audit"]["stale_dirs_delta_mb"] is None

    @pytest.mark.asyncio
    async def test_no_audit_at_all_returns_empty(self):
        session = _gather_session(None, None, [])
        with patch(f"{MOD}.get_config", return_value=_config()):
            assert await gather_review_data(session) == {}

    @pytest.mark.asyncio
    async def test_no_disk_samples_is_not_zero_percent(self):
        session = _gather_session(_audit(0), None, [])
        with patch(f"{MOD}.get_config", return_value=_config()):
            data = await gather_review_data(session)

        assert data["disk"]["current_percent"] is None
        assert data["disk"]["projection"] is None

    @pytest.mark.asyncio
    async def test_per_kind_reclaim_is_diffed_against_the_baseline(self):
        session = _gather_session(
            _audit(0, findings=_rebuildable(10, 100.0), stale_dirs=10),
            _audit(7, findings=_rebuildable(10, 60.0), stale_dirs=10),
            _disk_rows([70.0, 71.0]),
        )
        with patch(f"{MOD}.get_config", return_value=_config()):
            data = await gather_review_data(session)

        rebuildable = data["actions"]["by_kind"]["rebuildable_dirs"]
        assert rebuildable["now_mb"] == pytest.approx(1000.0)
        assert rebuildable["delta_mb"] == pytest.approx(400.0)

    @pytest.mark.asyncio
    async def test_a_kind_absent_a_week_ago_has_no_delta(self):
        session = _gather_session(
            _audit(0, findings=_downloads(5, 10.0), downloads=5),
            _audit(7, findings={}, downloads=0),
            _disk_rows([70.0, 71.0]),
        )
        with patch(f"{MOD}.get_config", return_value=_config()):
            data = await gather_review_data(session)

        assert data["actions"]["by_kind"]["downloads"]["delta_mb"] is None

    @pytest.mark.asyncio
    async def test_imminent_crossing_becomes_a_risk_action(self):
        # 75 % climbing 1 pp/day crosses 80 % inside the risk horizon
        session = _gather_session(
            _audit(0, findings=_downloads(5, 10.0), downloads=5),
            None,
            _disk_rows([70.0, 71.0, 72.0, 73.0, 74.0, 75.0]),
        )
        with patch(f"{MOD}.get_config", return_value=_config()):
            data = await gather_review_data(session)

        assert data["disk"]["projection"]["state"] == "projected"
        assert data["actions"]["risk_count"] == 1


class TestFactsSection:
    """Every number in the narrative is produced here, not by the model."""

    def test_reports_occupancy_delta_and_crossing(self):
        text = build_facts_section(DATA)
        assert "78.0% used" in text
        assert "+4.0 pp" in text
        assert "crosses 80% around 2026-08-10" in text

    def test_reports_movers_largest_absolute_change_first(self):
        text = build_facts_section(DATA)
        moved = next(ln for ln in text.splitlines() if ln.startswith("Moved:"))
        assert moved.index("rebuildable_dirs") < moved.index("downloads")
        assert "+1.2 GB" in moved
        assert "-340 MB" in moved

    def test_kinds_with_no_delta_are_omitted_from_movers(self):
        text = build_facts_section(DATA)
        assert "empty_dirs" not in text

    def test_says_so_when_there_is_no_earlier_scan(self):
        data = {
            **DATA,
            "audit": {
                **DATA["audit"],
                "baseline_scanned_at": None,
                "counts": {"duplicate_groups": {"now": 5, "delta": None}},
            },
        }
        assert "deltas unavailable" in build_facts_section(data)

    def test_no_samples_is_stated_not_silently_zero(self):
        data = {
            **DATA,
            "disk": {**DATA["disk"], "current_percent": None, "delta_pp": None},
        }
        assert "no occupancy samples" in build_facts_section(data)

    def test_not_growing_says_no_threshold_course(self):
        data = {
            **DATA,
            "disk": {
                **DATA["disk"],
                "projection": {"percent": 80.0, "state": "not_growing"},
            },
        }
        assert "not on course to cross a threshold" in build_facts_section(data)


class TestNeedsOwner:
    RISK = {**DATA["actions"], "risk_count": 1}
    PAST = {
        **DATA["disk"],
        "current_percent": 84.0,
        "projection": {
            "percent": 80.0,
            "state": "exceeded",
            "days_from_now": None,
            "date": None,
        },
    }

    def test_a_crossing_ahead_names_its_date_and_the_largest_saving(self):
        assert needs_owner(DATA["disk"], self.RISK) == DATA["needs_owner"]

    def test_a_disk_already_past_is_not_told_as_the_future(self):
        # 2026-12-15: the digest said a crossing "is projected" on a disk
        # already at 84 %, past the 80 % line it named.
        (line,) = needs_owner(self.PAST, self.RISK)
        assert line.startswith("disk / is 84.0% full, already past 80%")
        assert "on course" not in line

    def test_nothing_to_reclaim_is_not_offered(self):
        (line,) = needs_owner(self.PAST, {**self.RISK, "top": []})
        assert line == "disk / is 84.0% full, already past 80%"

    def test_tidying_alone_does_not_need_the_owner(self):
        assert needs_owner(DATA["disk"], DATA["actions"]) == []

    def test_an_unread_disk_is_never_a_quiet_week(self):
        unread = {**DATA["disk"], "current_percent": None, "projection": None}
        (line,) = needs_owner(unread, DATA["actions"])
        assert "not known" in line


class TestGenerateReview:
    def _session(self, data):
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
            review = await generate_review(self._session(DATA))

        assert review.llm_used is False
        assert review.model_used is None
        opening, figures = review.narrative.split("\n\n")
        assert opening.startswith("Needs you: disk / is 78.0% full")
        assert figures == build_facts_section(DATA)
        assert review.stats == DATA

    @pytest.mark.asyncio
    async def test_a_quiet_week_is_one_line(self):
        quiet = {**DATA, "needs_owner": []}
        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=quiet)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            review = await generate_review(self._session(quiet))

        assert review.narrative == (
            "Quiet week: nothing needs you. Disk / is 78.0% full, "
            "and 25.3 GB could be cleared."
        )
        assert review.llm_used is False
        assert review.stats == quiet

    @pytest.mark.asyncio
    async def test_no_audits_returns_none_and_stores_nothing(self):
        session = self._session({})
        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value={})),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            review = await generate_review(session)

        assert review is None
        session.add.assert_not_called()

class TestRunWeeklyReview:
    def _scheduler_session(self):
        session = AsyncMock()
        session.add = MagicMock()

        @asynccontextmanager
        async def fake_scheduler_session():
            yield session

        return session, fake_scheduler_session

    @pytest.mark.asyncio
    async def test_generates_and_announces_nothing(self):
        """``SNAG-AGENT-010``: the scheduler path writes no ``alerts`` row.

        This asserted the opposite until 2026-08-28 — that an ``info``
        row was raised naming ``/api/files/review``.  Nothing could
        resolve that row (no dedup branch, no matching
        ``RESOLVABLE_TITLE_PATTERNS`` entry) and retention deletes an
        ``alerts`` row only ``WHERE resolved = TRUE``, so the assertion
        was pinning an immortal row as intended behaviour.  What
        announces the review is ``briefing/data.py``, which reads
        ``disk_reviews`` directly and expires a stale one.
        """
        session, ctx = self._scheduler_session()
        review = DiskReview(
            period_days=7, narrative="Disk /: 78.0% used.\nMore."
        )
        review.id = "22222222-2222-2222-2222-222222222222"

        with (
            patch(f"{MOD}.get_scheduler_session", ctx),
            patch(f"{MOD}.generate_review", new=AsyncMock(return_value=review)),
        ):
            await run_weekly_review()

        session.add.assert_not_called()

    @pytest.mark.asyncio
    async def test_no_review_no_alert(self):
        session, ctx = self._scheduler_session()

        with (
            patch(f"{MOD}.get_scheduler_session", ctx),
            patch(f"{MOD}.generate_review", new=AsyncMock(return_value=None)),
        ):
            await run_weekly_review()

        session.add.assert_not_called()

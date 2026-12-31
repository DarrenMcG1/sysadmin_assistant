"""``SysAdminAgent._last_finished_run`` against the real database.

``tests/test_services_wiring.py`` drives the check over a stand-in session
that restates the statement's rule in Python, so it cannot see the SQL
getting that rule wrong.  This runs the statement on rows written and
rolled back (``SNAG-SVC-014``).
"""

from datetime import UTC, datetime

import pytest
from sqlalchemy import func, select

from sysadmin.core.config import ServiceActionsConfig
from sysadmin.monitor.agent import SysAdminAgent
from sysadmin.monitor.models.service_health import ServiceHealth
from sysadmin.monitor.reliability_history import fetch_timer_series
from sysadmin.monitor.service_recommendations import _timer_rows
from sysadmin.monitor.services import ServiceEntry
from sysadmin.snag_claims import rolled_back_drive
from tests.conftest import set_services

pytestmark = pytest.mark.box

NAME = "snag-svc-014-test"

FAILED = {"last_result": "exit-code", "triggered_active_state": "failed"}
SUCCEEDED = {"last_result": "success", "triggered_active_state": "inactive"}
MID_RUN = {"last_result": "success", "triggered_active_state": "activating"}
UNREAD = {"error": "systemctl did not answer"}


def read_after(*stored: dict):
    """How many of ``stored`` the database holds, and the verdict read back."""
    async def work(session):
        session.add_all([
            ServiceHealth(
                service_name=NAME, status="ok", details=details,
                checked_at=datetime(2026, 12, 30, hour, tzinfo=UTC),
            )
            for hour, details in enumerate(stored)
        ])
        await session.flush()
        held = (await session.execute(
            select(func.count()).select_from(ServiceHealth)
            .where(ServiceHealth.service_name == NAME)
        )).scalar_one()
        svc = ServiceEntry(name=NAME, kind="timer", systemd={"unit": "probe.timer"})
        return held, await SysAdminAgent()._last_finished_run(session, svc)

    out, problem = rolled_back_drive(work)
    assert not problem, problem
    return out


@pytest.mark.premise
def test_the_rows_are_really_there_and_no_earlier_drive_left_any():
    """Without this, a verdict of ``None`` could mean nothing was written."""
    assert read_after() == (0, None)
    assert read_after(SUCCEEDED, MID_RUN)[0] == 2
    assert read_after() == (0, None)


def test_a_failure_is_read_through_mid_run_and_unread_rows():
    _, (status, facts) = read_after(SUCCEEDED, FAILED, MID_RUN, UNREAD)
    assert status == "critical"
    assert datetime.fromisoformat(facts["failed_run_seen_at"]) == datetime(
        2026, 12, 30, 1, tzinfo=UTC)


def test_a_failure_waiting_to_restart_counts_though_it_is_activating():
    """``Restart=`` holds a failed unit ``activating`` with its ``Result`` kept."""
    _, (status, _) = read_after(SUCCEEDED, {**FAILED, "triggered_active_state": "activating"})
    assert status == "critical"


def test_a_later_success_ends_it():
    assert read_after(FAILED, SUCCEEDED, MID_RUN)[1] is None


def test_the_advice_follows_the_pointer_the_check_stored(mock_config):
    """``SNAG-SVC-015``: the check's own pointer, stored, read back and matched.

    ``checked_at`` makes the round trip as a column and as text inside
    ``details``, and the row is lost if the two stop comparing equal.
    """
    seen_at = datetime(2026, 12, 30, 1, 2, 3, 456789, tzinfo=UTC)
    now = datetime(2026, 12, 30, 1, 10, tzinfo=UTC)
    entry = {"name": NAME, "kind": "timer", "systemd": {"unit": "probe.timer"}}

    async def work(session):
        session.add(ServiceHealth(
            service_name=NAME, status="critical", details=FAILED, checked_at=seen_at,
        ))
        await session.flush()
        _, kept = await SysAdminAgent()._last_finished_run(session, ServiceEntry(**entry))
        session.add(ServiceHealth(
            service_name=NAME, status="critical", details={**MID_RUN, **kept},
            checked_at=datetime(2026, 12, 30, 1, 7, tzinfo=UTC),
        ))
        await session.flush()
        [series] = await fetch_timer_series(session, mock_config, now=now)
        return _timer_rows(series, ServiceActionsConfig(), 300, now)

    set_services(entry)
    rows, problem = rolled_back_drive(work)
    assert not problem, problem
    assert [r.kind for r in rows] == ["timer_failed"]
    assert "Result=exit-code" in rows[0].detail

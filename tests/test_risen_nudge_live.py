"""A nudge's rise, against the real alerts table and its unique index.

``uq_alerts_open_agent_title`` admits one open row per agent and title and
cannot be deferred, so a rise has to close the quiet row before it inserts
the loud one.  ``tests/test_estate_judge_agent.py`` models the session with
a mock, which would accept either order.  The transaction is rolled back.
"""

import httpx
import pytest

from sysadmin.core.models.alert import Alert
from sysadmin.estate.agent import SURFACE_DETAIL_KEY
from sysadmin.estate.client import SURFACE_PATHS
from sysadmin.snag_claims import mounted_judge, rolled_back_drive

#: No repository has this name, so no live row can share the title.
PROJECT = "session-572-live-probe"
TITLE = f"Project {PROJECT} next action idle"

PAYLOAD = {
    "health": [],
    "nudges": [
        {
            "project_name": PROJECT,
            "next_action": "Probe.",
            "next_action_source": "handoff",
            "days": 15,
            "threshold": 7,
            "severity": "warning",
            "since": "2026-12-13T07:30:04+00:00",
            "scans": 690,
            "at_window_edge": False,
        }
    ],
}


def _handler(request):
    if request.url.path == SURFACE_PATHS["projects_attention"]:
        return httpx.Response(200, json=PAYLOAD)
    return httpx.Response(503, text="not served to the probe")


@pytest.mark.box
def test_the_quiet_row_closes_and_one_loud_row_stands():
    from sqlalchemy import select

    agent, problem = mounted_judge(_handler)
    assert agent is not None, problem

    async def work(session):
        session.add(
            Alert(
                agent=agent.name,
                severity="info",
                title=TITLE,
                message="opened at 8 days",
                details={SURFACE_DETAIL_KEY: "projects_attention"},
            )
        )
        await session.flush()

        readings = []
        for _ in range(2):  # the rise, then the run after it
            result = await agent._execute(session)  # noqa: SLF001
            await session.flush()
            session.expire_all()
            rows = (
                (await session.execute(select(Alert).where(Alert.title == TITLE)))
                .scalars()
                .all()
            )
            readings.append(
                (
                    sorted((row.severity, row.resolved) for row in rows),
                    result.details["escalated"],
                )
            )
        return readings

    readings, problem = rolled_back_drive(work)
    assert readings is not None, problem

    both = [("info", True), ("warning", False)]
    assert readings == [(both, 1), (both, 0)]

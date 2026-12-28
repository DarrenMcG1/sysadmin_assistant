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


@pytest.fixture(scope="module")
def reading():
    from sqlalchemy import select
    from sqlalchemy.exc import IntegrityError

    agent, problem = mounted_judge(_handler)
    assert agent is not None, problem

    def row(severity, message):
        return Alert(
            agent=agent.name,
            severity=severity,
            title=TITLE,
            message=message,
            details={SURFACE_DETAIL_KEY: "projects_attention"},
        )

    async def work(session):
        session.add(row("info", "opened at 8 days"))
        await session.flush()

        refused = False
        try:
            async with session.begin_nested():
                session.add(row("warning", "a second open row"))
        except IntegrityError:
            refused = True

        runs = []
        for _ in range(2):  # the rise, then the run after it
            result = await agent._execute(session)  # noqa: SLF001
            await session.flush()
            session.expire_all()
            rows = (
                (await session.execute(select(Alert).where(Alert.title == TITLE)))
                .scalars()
                .all()
            )
            runs.append(
                {
                    "rows": sorted((r.severity, r.resolved) for r in rows),
                    "escalated": result.details["escalated"],
                    "judged": result.details["by_surface"].get("projects_attention"),
                }
            )
        return {"second_open_row_refused": refused, "runs": runs}

    answer, problem = rolled_back_drive(work)
    assert answer is not None, problem
    return answer


@pytest.mark.box
class TestTheRiseAgainstTheRealIndex:
    @pytest.mark.premise
    def test_the_index_refuses_a_second_row_and_the_nudge_was_judged(self, reading):
        """Without the refusal, either order of the two writes would pass;
        without the judgement, a quiet second run would prove nothing."""
        assert reading["second_open_row_refused"] is True
        assert [run["judged"] for run in reading["runs"]] == [1, 1]

    def test_the_quiet_row_closes_and_one_loud_row_stands(self, reading):
        rise = reading["runs"][0]
        assert rise["rows"] == [("info", True), ("warning", False)]
        assert rise["escalated"] == 1

    def test_the_next_run_raises_nothing(self, reading):
        after = reading["runs"][1]
        assert after["rows"] == [("info", True), ("warning", False)]
        assert after["escalated"] == 0

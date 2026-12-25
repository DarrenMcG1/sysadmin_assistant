"""The monitor says once that it cannot see, and says it about itself.

The owner's ruling of 2026-12-25 (estate message ``b947bcd9``): a job whose
state cannot be read three checks in a row gets one warning, about the
monitor.  Whole runs are driven against ``test_alert_dedup``'s fake table,
because the lifecycle is the claim: opened once, held, closed when every job
is read.
"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from sysadmin.core.models.alert import Alert
from sysadmin.monitor.agent import (
    REASON_CHARS,
    SERVICE_ALERT_KINDS,
    UNREAD_STREAK,
    UNREAD_TITLE,
    SysAdminAgent,
    unread_message,
)
from sysadmin.monitor.services import ServiceEntry
from sysadmin.monitor.systemd import SystemdQueryError
from tests.test_alert_dedup import FakeAlerts, FakeSession, _snapshot

BLIND = SystemdQueryError("could not reach the systemd bus")
ARMED = {
    "is_active": True, "ActiveState": "active", "Result": "success",
    "Unit": "job.service",
}


def _new_agent() -> SysAdminAgent:
    agent = SysAdminAgent()
    agent._pending_events = []
    return agent


async def _poll(agent, alerts, mock_config, answers: dict):
    """One ``_execute`` with the real timer check, systemd alone faked.

    ``answers`` maps a job to what ``systemctl show`` gives for its units.
    """
    registry = MagicMock()
    registry.services = [
        ServiceEntry(
            name=name, kind="timer",
            systemd={"unit": f"{name}.timer", "scope": "user"},
        )
        for name in answers
    ]

    async def unit_status(unit, **_kwargs):
        answer = answers[unit.rsplit(".", 1)[0]]
        if isinstance(answer, Exception):
            raise answer
        return {**answer, "Unit": unit.replace(".timer", ".service")}

    module = "sysadmin.monitor.agent"
    quiet = {
        name: AsyncMock(return_value=0)
        for name in (
            "_check_anomalies", "_check_agent_health", "_check_collation",
            "_check_journal_horizon",
        )
    }
    with (
        patch(f"{module}.get_config", return_value=mock_config),
        patch(f"{module}.get_services", return_value=registry),
        patch(f"{module}.get_unit_status", side_effect=unit_status),
        patch.multiple(
            agent,
            _take_resource_snapshot=AsyncMock(return_value=_snapshot(10.0)),
            _load_metric_history=AsyncMock(return_value={}),
            **quiet,
        ),
    ):
        return await agent._execute(FakeSession(alerts))


@pytest.mark.asyncio
class TestTheWarning:
    async def test_it_opens_on_the_third_check_and_only_once(self, mock_config):
        agent, alerts = _new_agent(), FakeAlerts()
        raised = [
            (await _poll(agent, alerts, mock_config, {"job": BLIND})).alerts_raised
            for _ in range(UNREAD_STREAK + 2)
        ]

        assert raised == [0, 0, 1, 0, 0]
        assert alerts.open_titles() == [UNREAD_TITLE]
        assert alerts.rows[0].severity == "warning"

    async def test_one_dead_bus_is_one_row_naming_every_job(self, mock_config):
        agent, alerts = _new_agent(), FakeAlerts()
        for _ in range(UNREAD_STREAK):
            result = await _poll(
                agent, alerts, mock_config, {"b": BLIND, "a": BLIND}
            )

        assert alerts.open_titles() == [UNREAD_TITLE]
        assert list(alerts.rows[0].details["unread"]) == ["a", "b"]
        assert result.details["unread"] == ["a", "b"]

    async def test_a_check_that_reads_the_job_restarts_the_count(self, mock_config):
        agent, alerts = _new_agent(), FakeAlerts()
        for answer in (BLIND, BLIND, ARMED, BLIND, BLIND):
            await _poll(agent, alerts, mock_config, {"job": answer})

        assert alerts.rows == []

    async def test_different_jobs_do_not_add_up_to_a_streak(self, mock_config):
        agent, alerts = _new_agent(), FakeAlerts()
        for blind in ("a", "b", "a", "b"):
            answers = {name: ARMED for name in ("a", "b")} | {blind: BLIND}
            await _poll(agent, alerts, mock_config, answers)

        assert alerts.rows == []

    async def test_it_closes_when_every_job_is_read(self, mock_config):
        agent, alerts = _new_agent(), FakeAlerts()
        for _ in range(UNREAD_STREAK):
            await _poll(agent, alerts, mock_config, {"a": BLIND, "b": BLIND})

        await _poll(agent, alerts, mock_config, {"a": BLIND, "b": ARMED})
        assert alerts.open_titles() == [UNREAD_TITLE]
        assert list(alerts.rows[0].details["unread"]) == ["a"]

        await _poll(agent, alerts, mock_config, {"a": ARMED, "b": ARMED})
        assert alerts.open_titles() == []

    async def test_a_restarted_daemon_neither_closes_nor_repeats_it(
        self, mock_config
    ):
        """The counts die with the process and the row does not."""
        agent, alerts = _new_agent(), FakeAlerts()
        for _ in range(UNREAD_STREAK):
            await _poll(agent, alerts, mock_config, {"job": BLIND})

        fresh = _new_agent()
        for _ in range(UNREAD_STREAK + 1):
            await _poll(fresh, alerts, mock_config, {"job": BLIND})
            assert alerts.open_titles() == [UNREAD_TITLE]
        assert len(alerts.rows) == 1

    async def test_the_jobs_own_alert_stays_as_it_was(self, mock_config):
        agent, alerts = _new_agent(), FakeAlerts()
        alerts.insert(Alert(
            agent="sysadmin", severity="critical", title="job critical",
            message="job is critical", details={},
        ))
        for _ in range(UNREAD_STREAK):
            await _poll(agent, alerts, mock_config, {"job": BLIND})

        assert alerts.open_titles() == ["job critical", UNREAD_TITLE]

    async def test_a_timer_whose_job_will_not_answer_counts(self, mock_config):
        """The timer reads and the unit it starts does not: still blind."""
        agent, alerts = _new_agent(), FakeAlerts()
        no_result = {k: v for k, v in ARMED.items() if k != "Result"}
        for _ in range(UNREAD_STREAK):
            await _poll(agent, alerts, mock_config, {"job": no_result})

        assert alerts.open_titles() == [UNREAD_TITLE]
        assert "job.service reported no Result" in alerts.rows[0].message


class TestTheWords:
    def test_the_title_belongs_to_no_service(self):
        assert UNREAD_TITLE.split()[-1] not in SERVICE_ALERT_KINDS

    def test_the_message_is_about_the_monitor_and_stays_short(self):
        message = unread_message({f"job-{i}": "why " * 200 for i in range(8)})

        assert message.startswith("The monitor could not read the state of job-0")
        assert "job-4 and 3 more" in message
        assert "not a report that they are down" in message
        assert len(message) < REASON_CHARS + 300

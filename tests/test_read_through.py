"""``read_through``: a field read out of another entry's URL.

``SNAG-SVC-012``: ``alfred-bus`` and ``alfred-telegram`` read fields of the
backend's ``/api/health``, so a check landing in a backend restart opened a
``critical`` for each beside the backend's own.
"""

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest
import yaml
from pydantic import ValidationError

from sysadmin.core.async_http import LoopBoundClient
from sysadmin.monitor.agent import DEGRADED_STREAK, UNREAD_STREAK, SysAdminAgent
from sysadmin.monitor.services import ServicesFile, parse_services
from tests.test_alert_dedup import FakeAlerts, FakeSession, _snapshot

SERVICES_YAML = Path(__file__).resolve().parents[1] / "services.yaml"

URL = "http://localhost:8100/api/health"


def _file(source: dict | None = None, field: dict | None = None) -> ServicesFile:
    return parse_services({
        "schema": 1,
        "services": [
            {"name": "field", "kind": "http", "url": URL, "read_through": "source",
             "expect": {"path": "bus", "equals": "ok"}, **(field or {})},
            {"name": "source", "kind": "http", "url": URL, **(source or {})},
        ],
    })


@pytest.fixture
def field():
    return _file().services[0]


@pytest.fixture
def agent():
    a = SysAdminAgent()
    a._http.attach(AsyncMock(spec=httpx.AsyncClient))
    return a


def _answer(code: int, body: dict | None = None) -> MagicMock:
    return MagicMock(status_code=code, json=MagicMock(return_value=body or {}))


NOT_READ = [
    httpx.ConnectError("refused"),
    httpx.ReadTimeout("slow"),
    httpx.RemoteProtocolError("closed mid-shutdown"),
    _answer(503),
    _answer(404),
]


class TestTheCheck:
    @pytest.mark.asyncio
    @pytest.mark.parametrize("answer", NOT_READ)
    async def test_without_a_200_nothing_is_known_and_nothing_opens(
        self, agent, mock_session, field, answer
    ):
        agent._http.client.get = AsyncMock(side_effect=[answer] * DEGRADED_STREAK)
        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            for _ in range(DEGRADED_STREAK):
                status, _, details = await agent._check_service(field)
                await agent._handle_status(mock_session, field, status, details)

        assert status == "error"
        assert details["reason"] == "not read: source's url did not answer 200"
        # What was seen is kept beside why it was excused.
        assert details.get("error") or details.get("status_code")
        ra.assert_not_called()

    @pytest.mark.asyncio
    async def test_a_field_that_is_wrong_still_warns(
        self, agent, mock_session, field
    ):
        agent._http.client.get = AsyncMock(
            return_value=_answer(200, {"bus": "unreachable"})
        )
        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            for _ in range(DEGRADED_STREAK):
                status, _, details = await agent._check_service(field)
                await agent._handle_status(mock_session, field, status, details)

        ra.assert_called_once()
        assert ra.call_args.kwargs["title"] == "field degraded"

    @pytest.mark.asyncio
    async def test_a_restart_does_not_reset_a_fault_being_counted(
        self, agent, mock_session, field
    ):
        wrong = _answer(200, {"bus": "unreachable"})
        agent._http.client.get = AsyncMock(
            side_effect=[wrong, wrong, httpx.ConnectError("refused"), wrong]
        )
        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            for _ in range(4):
                status, _, details = await agent._check_service(field)
                await agent._handle_status(mock_session, field, status, details)

        ra.assert_called_once()

    @pytest.mark.asyncio
    async def test_a_field_that_is_right_is_ok(self, agent, field):
        agent._http.client.get = AsyncMock(return_value=_answer(200, {"bus": "ok"}))
        assert (await agent._check_service(field))[0] == "ok"


async def _run(agent, alerts, mock_config, services, answer):
    """One whole ``_execute``, the URL alone faked."""
    def reply(_request):
        if isinstance(answer, Exception):
            raise answer
        return httpx.Response(200, json=answer)

    # A run opens its own client, so the fake is the transport under it.
    agent._http = LoopBoundClient(
        lambda: httpx.AsyncClient(transport=httpx.MockTransport(reply))
    )
    module = "sysadmin.monitor.agent"
    quiet = {
        name: AsyncMock(return_value=0)
        for name in (
            "_check_anomalies", "_check_agent_health", "_check_collation",
            "_check_journal_horizon", "_ensure_arbitration",
        )
    }
    with (
        patch(f"{module}.get_config", return_value=mock_config),
        patch(f"{module}.get_services", return_value=services),
        patch.multiple(
            agent,
            _take_resource_snapshot=AsyncMock(return_value=_snapshot(10.0)),
            _load_metric_history=AsyncMock(return_value={}),
            **quiet,
        ),
    ):
        return await agent._execute(FakeSession(alerts))


class TestWholeRuns:
    @pytest.mark.asyncio
    async def test_an_outage_is_one_row_however_long_it_lasts(self, mock_config):
        agent, alerts, services = SysAdminAgent(), FakeAlerts(), _file()
        agent._pending_events = []
        for _ in range(UNREAD_STREAK + 1):
            result = await _run(
                agent, alerts, mock_config, services, httpx.ConnectError("refused")
            )

        assert [r.title for r in alerts.rows] == ["source unreachable"]
        # Nor does the monitor call itself blind to it.
        assert result.details["unread"] == []

    @pytest.mark.asyncio
    async def test_an_open_fault_outlives_a_restart(self, mock_config):
        agent, alerts, services = SysAdminAgent(), FakeAlerts(), _file()
        agent._pending_events = []
        for _ in range(DEGRADED_STREAK):
            await _run(
                agent, alerts, mock_config, services, {"bus": "unreachable"}
            )
        assert alerts.open_titles() == ["field degraded"]

        await _run(agent, alerts, mock_config, services, httpx.ConnectError("no"))
        assert alerts.open_titles() == ["field degraded", "source unreachable"]

        await _run(agent, alerts, mock_config, services, {"bus": "ok"})
        assert alerts.open_titles() == []
        assert len(alerts.rows) == 2


class TestTheDeclaration:
    def test_it_loads(self):
        assert _file().services[0].read_through == "source"

    @pytest.mark.parametrize("source", [
        {"name": "other"},
        {"url": "http://localhost:3100"},
        {"monitor": False, "reason": "deliberate"},
        {"read_through": "field", "expect": {"path": "x", "equals": "ok"}},
    ])
    def test_a_source_that_would_not_report_the_outage_is_refused(self, source):
        with pytest.raises(ValidationError, match="read_through must name"):
            _file(source=source)

    @pytest.mark.parametrize("field", [
        {"expect": None},
        {"systemd": {"unit": "field.service"}},
    ])
    def test_an_entry_with_an_outage_of_its_own_is_refused(self, field):
        with pytest.raises(ValidationError, match="read_through requires"):
            _file(field=field)

    def test_every_shipped_entry_sharing_a_url_declares_it(self):
        """A third field read off a URL already polled needs it as well."""
        services = parse_services(yaml.safe_load(SERVICES_YAML.read_text())).services
        polled = [s for s in services if s.kind == "http" and s.monitor]
        sharing = [
            s for s in polled
            if s.expect and any(o.url == s.url and not o.expect for o in polled)
        ]
        assert {s.name for s in sharing} >= {"alfred-bus", "alfred-telegram"}
        assert [s.name for s in sharing if not s.read_through] == []

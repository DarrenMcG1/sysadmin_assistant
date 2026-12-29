"""Tests for the SysAdmin agent — HTTP/TCP/systemd checks, alerting, thresholds."""

import json
from collections import namedtuple
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from sysadmin.core.config import Thresholds
from sysadmin.core.text import TRUNCATION_MARKER
from sysadmin.monitor.agent import (
    DEGRADED_STREAK,
    REASON_CHARS,
    SysAdminAgent,
    degraded_message,
    disk_alert_title,
)
from sysadmin.monitor.models.resource_snapshot import ResourceSnapshot
from sysadmin.monitor.services import SKIPPED, ServiceEntry
from sysadmin.monitor.systemd import SystemdQueryError, UserBusUnavailableError

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def agent():
    a = SysAdminAgent()
    # attach() with no loop affinity — the stub is lent out whichever loop
    # the test happens to run on.
    a._http.attach(AsyncMock(spec=httpx.AsyncClient))
    return a


@pytest.fixture
def http_client(agent):
    """The stub client the ``agent`` fixture lends out."""
    return agent._http.client


@pytest.fixture
def http_service():
    return ServiceEntry(
        name="web-api", kind="http", url="http://localhost:8000/health"
    )


@pytest.fixture
def tcp_service():
    return ServiceEntry(
        name="postgres", kind="tcp", host="localhost", port=5432
    )


@pytest.fixture
def systemd_service():
    return ServiceEntry(
        name="redis", kind="systemd",
        systemd={"unit": "redis.service", "scope": "system"}
    )


# ---------------------------------------------------------------------------
# HTTP checks
# ---------------------------------------------------------------------------


class TestCheckHttp:
    @pytest.mark.asyncio
    async def test_http_ok(self, agent, http_client, http_service):
        resp = MagicMock(status_code=200)
        http_client.get = AsyncMock(return_value=resp)

        status, ms, details = await agent._check_http(http_service)
        assert status == "ok"
        assert isinstance(ms, int)
        assert details == {}

    @pytest.mark.asyncio
    async def test_http_4xx_is_degraded(self, agent, http_client, http_service):
        resp = MagicMock(status_code=404)
        http_client.get = AsyncMock(return_value=resp)

        status, _, details = await agent._check_http(http_service)
        assert status == "degraded"
        assert details["status_code"] == 404
        # SNAG-SVC-006: the only degraded cause this box produced in the
        # thirty days before the fix was searxng's 424, and it carried no
        # reason for the alert message to quote.
        assert details["reason"] == "HTTP 404"

    @pytest.mark.asyncio
    async def test_http_5xx_is_critical(self, agent, http_client, http_service):
        resp = MagicMock(status_code=500)
        http_client.get = AsyncMock(return_value=resp)

        status, _, details = await agent._check_http(http_service)
        assert status == "critical"
        assert details["status_code"] == 500

    @pytest.mark.asyncio
    async def test_http_timeout_is_unreachable(self, agent, http_client, http_service):
        http_client.get = AsyncMock(side_effect=httpx.TimeoutException("timeout"))

        status, _, details = await agent._check_http(http_service)
        assert status == "unreachable"
        assert "timeout" in details["error"]

    @pytest.mark.asyncio
    async def test_http_connect_error_is_unreachable(self, agent, http_client, http_service):
        http_client.get = AsyncMock(side_effect=httpx.ConnectError("refused"))

        status, ms, details = await agent._check_http(http_service)
        assert status == "unreachable"
        assert ms is None
        assert "connection refused" in details["error"]


# ---------------------------------------------------------------------------
# TCP checks
# ---------------------------------------------------------------------------


class TestCheckTcp:
    @pytest.mark.asyncio
    async def test_tcp_ok(self, agent, tcp_service):
        mock_writer = AsyncMock()
        mock_writer.close = MagicMock()
        mock_writer.wait_closed = AsyncMock()

        with patch("asyncio.wait_for", new_callable=AsyncMock) as wait_for:
            wait_for.return_value = (AsyncMock(), mock_writer)
            status, ms, details = await agent._check_tcp(tcp_service)

        assert status == "ok"
        assert isinstance(ms, int)

    @pytest.mark.asyncio
    async def test_tcp_timeout(self, agent, tcp_service):
        import asyncio

        with patch("asyncio.wait_for", side_effect=asyncio.TimeoutError):
            status, _, details = await agent._check_tcp(tcp_service)

        assert status == "unreachable"
        assert "timeout" in details["error"]

    @pytest.mark.asyncio
    async def test_tcp_refused(self, agent, tcp_service):
        with patch("asyncio.wait_for", side_effect=ConnectionRefusedError("refused")):
            status, ms, details = await agent._check_tcp(tcp_service)

        assert status == "unreachable"
        assert ms is None


# ---------------------------------------------------------------------------
# Systemd checks
# ---------------------------------------------------------------------------


class TestCheckSystemd:
    @pytest.mark.asyncio
    async def test_systemd_active(self, agent, systemd_service):
        with patch(
            "sysadmin.monitor.agent.get_unit_status",
            new_callable=AsyncMock,
            return_value={"is_active": True, "ActiveState": "active"},
        ):
            status, ms, details = await agent._check_systemd(systemd_service)

        assert status == "ok"
        assert details["is_active"] is True

    @pytest.mark.asyncio
    async def test_systemd_activating(self, agent, systemd_service):
        with patch(
            "sysadmin.monitor.agent.get_unit_status",
            new_callable=AsyncMock,
            return_value={"is_active": False, "ActiveState": "activating"},
        ):
            status, _, details = await agent._check_systemd(systemd_service)

        assert status == "degraded"
        assert details["reason"] == "unit still activating"
        assert details["ActiveState"] == "activating", "the evidence stays beside it"

    @pytest.mark.asyncio
    async def test_systemd_inactive_is_critical(self, agent, systemd_service):
        with patch(
            "sysadmin.monitor.agent.get_unit_status",
            new_callable=AsyncMock,
            return_value={"is_active": False, "ActiveState": "inactive"},
        ):
            status, _, _ = await agent._check_systemd(systemd_service)

        assert status == "critical"

    @pytest.mark.asyncio
    async def test_systemd_error_is_unreachable(self, agent, systemd_service):
        with patch(
            "sysadmin.monitor.agent.get_unit_status",
            new_callable=AsyncMock,
            side_effect=RuntimeError("dbus failed"),
        ):
            status, ms, details = await agent._check_systemd(systemd_service)

        assert status == "unreachable"
        assert ms is None

    @pytest.mark.asyncio
    async def test_unreachable_user_bus_is_error_not_critical(
        self, agent, systemd_service
    ):
        """SNAG-SYSD-001: a unit we could not query is not a unit that is down.

        Reporting "critical" here is what flagged a live alfred-evaluate
        timer as failed.
        """
        with patch(
            "sysadmin.monitor.agent.get_unit_status",
            new_callable=AsyncMock,
            side_effect=UserBusUnavailableError("systemd user bus unreachable"),
        ):
            status, ms, details = await agent._check_systemd(systemd_service)

        assert status == "error"
        assert details["query_failed"] is True
        assert "user bus unreachable" in details["error"]

    @pytest.mark.asyncio
    async def test_failed_query_is_error(self, agent, systemd_service):
        with patch(
            "sysadmin.monitor.agent.get_unit_status",
            new_callable=AsyncMock,
            side_effect=SystemdQueryError("no ActiveState"),
        ):
            status, _, details = await agent._check_systemd(systemd_service)

        assert status == "error"
        assert details["unit"] == "redis.service"


# ---------------------------------------------------------------------------
# Unknown check type
# ---------------------------------------------------------------------------


class TestCheckServiceDispatch:
    def test_an_unknown_kind_cannot_be_constructed(self):
        """The old dispatch had an unreachable "unknown type" branch.

        ``kind`` is a closed set now, so a typo fails when services.yaml
        is read rather than becoming a service that reports unreachable
        forever.
        """
        with pytest.raises(ValueError):
            ServiceEntry(name="mystery", kind="grpc")

    @pytest.mark.asyncio
    async def test_a_quiet_kind_is_recorded_as_skipped(self, agent):
        svc = ServiceEntry(
            name="on-demand", kind="static",
            systemd={"unit": "on-demand.service"},
        )
        status, ms, details = await agent._check_service(svc)
        assert status == SKIPPED
        assert ms is None
        assert details["kind"] == "static"
        assert details["reason"]

    @pytest.mark.asyncio
    async def test_monitor_false_carries_its_declared_reason(self, agent):
        svc = ServiceEntry(
            name="drain", kind="static", monitor=False,
            reason="pulled up by the nightly drain",
            systemd={"unit": "drain.service"},
        )
        _, _, details = await agent._check_service(svc)
        assert details["reason"] == "pulled up by the nightly drain"


# ---------------------------------------------------------------------------
# Alerting logic (_handle_status)
# ---------------------------------------------------------------------------


class TestHandleStatus:
    @pytest.fixture
    def svc(self):
        return ServiceEntry(name="svc", kind="http", url="http://localhost/health")

    @pytest.fixture
    def auto_restart_svc(self):
        return ServiceEntry(
            name="svc", kind="systemd",
            systemd={"unit": "svc.service", "scope": "system"},
            auto_restart=True, auto_restart_after_checks=3,
        )

    @pytest.mark.asyncio
    async def test_error_raises_no_alert_and_leaves_streaks_alone(
        self, agent, mock_session, svc
    ):
        """A check we could not perform is neither a success nor a failure."""
        agent._degraded_counts["svc"] = 2
        agent._failure_counts["svc"] = 1

        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            alerts = await agent._handle_status(
                mock_session, svc, "error", {"query_failed": True}
            )

        assert alerts == 0
        ra.assert_not_called()
        assert agent._degraded_counts["svc"] == 2
        assert agent._failure_counts["svc"] == 1

    @pytest.mark.asyncio
    async def test_ok_resets_degraded_count(self, agent, mock_session, svc):
        agent._degraded_counts["svc"] = 2
        alerts = await agent._handle_status(mock_session, svc, "ok", {})
        assert alerts == 0
        assert agent._degraded_counts["svc"] == 0

    @pytest.mark.asyncio
    async def test_degraded_increments(self, agent, mock_session, svc):
        agent._degraded_counts["svc"] = 0
        alerts = await agent._handle_status(mock_session, svc, "degraded", {})
        assert alerts == 0
        assert agent._degraded_counts["svc"] == 1

    @pytest.mark.asyncio
    async def test_three_degraded_escalates_to_warning(self, agent, mock_session, svc):
        agent._degraded_counts["svc"] = 2
        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            alerts = await agent._handle_status(mock_session, svc, "degraded", {})
        assert alerts == 1
        ra.assert_called_once()
        assert ra.call_args.kwargs["severity"] == "warning"

    @pytest.mark.asyncio
    async def test_the_degraded_message_says_why(self, agent, mock_session, svc):
        """SNAG-SVC-006 — the toast body is the message, so the reason is in it.

        Falsified by restoring the fixed sentence: the title is one
        identity for every cause, so without this a stalled pipeline and
        a renamed field toast identically and want opposite remedies.
        """
        agent._degraded_counts["svc"] = 2
        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            await agent._handle_status(
                mock_session, svc, "degraded",
                {"reason": "stalled is true, expected false"},
            )
        kwargs = ra.call_args.kwargs
        assert kwargs["title"] == "svc degraded", "the identity must not move"
        assert kwargs["message"] == (
            "svc has been degraded for 3 consecutive checks; "
            "last check: stalled is true, expected false"
        )
        assert kwargs["details"]["reason"] == "stalled is true, expected false"

    def test_no_reason_keeps_the_bare_sentence_rather_than_inventing_one(self):
        assert degraded_message("svc", {"status_code": 404}) == (
            "svc has been degraded for 3 consecutive checks"
        )

    def test_a_long_reason_is_cut_in_the_message_and_whole_in_details(self):
        """The one free value — a body object an unmet ``expect:`` quotes."""
        reason = "status is " + json.dumps({f"k{i}": "v" * 20 for i in range(40)})
        details = {"reason": reason}
        message = degraded_message("svc", details)
        quoted = message.split("last check: ", 1)[1]
        # `truncate_at_word` caps the text and appends its marker past the
        # cap on purpose — a cap swallowing its own marker caps the wrong thing.
        assert len(quoted) <= REASON_CHARS + len(" " + TRUNCATION_MARKER)
        assert quoted.endswith(TRUNCATION_MARKER), "an unmarked cut reads as whole"
        assert details["reason"] == reason, "the message may cut, the evidence may not"

    def test_a_multi_line_reason_is_one_line_in_the_message(self):
        """The tray renders the message on one line (``failures.ERROR_CHARS``)."""
        message = degraded_message("svc", {"reason": "body is not JSON:\n  line 1"})
        assert "\n" not in message
        assert message.endswith("last check: body is not JSON: line 1")

    def test_the_sentence_and_the_gate_share_one_number(self):
        """``DEGRADED_STREAK`` is quoted by the message and tested by the gate."""
        assert f"for {DEGRADED_STREAK} consecutive" in degraded_message("s", {})

    @pytest.mark.asyncio
    async def test_critical_raises_alert(self, agent, mock_session, svc):
        with patch.object(agent, "raise_alert", new_callable=AsyncMock):
            alerts = await agent._handle_status(mock_session, svc, "critical", {})
        assert alerts == 1

    @pytest.mark.asyncio
    async def test_unreachable_raises_alert(self, agent, mock_session, svc):
        with patch.object(agent, "raise_alert", new_callable=AsyncMock):
            alerts = await agent._handle_status(mock_session, svc, "unreachable", {})
        assert alerts == 1

    @pytest.mark.asyncio
    async def test_warning_raises_alert(self, agent, mock_session, svc):
        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            alerts = await agent._handle_status(mock_session, svc, "warning", {})
        assert alerts == 1
        ra.assert_called_once()

    @pytest.mark.asyncio
    async def test_auto_restart_after_threshold(self, agent, mock_session, auto_restart_svc):
        """Auto-restart triggers after N consecutive critical/unreachable checks."""
        agent._failure_counts["svc"] = 2  # Already 2 failures
        with (
            patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra,
            patch(
                "sysadmin.monitor.agent.restart_unit",
                new_callable=AsyncMock,
                return_value=(True, "restarted"),
            ) as restart_mock,
        ):
            alerts = await agent._handle_status(
                mock_session, auto_restart_svc, "critical", {}
            )
        assert alerts == 1
        # Queued, never waited on: a blocking restart stalls every check.
        restart_mock.assert_called_once_with("svc.service", user=False, no_block=True)
        assert agent._failure_counts["svc"] == 0  # Reset after restart
        assert "auto-restarted" in ra.call_args.kwargs["title"]

    @pytest.mark.asyncio
    async def test_auto_restart_not_triggered_below_threshold(
        self, agent, mock_session, auto_restart_svc
    ):
        """Auto-restart should not trigger until threshold is met."""
        agent._failure_counts["svc"] = 0  # First failure
        with (
            patch.object(agent, "raise_alert", new_callable=AsyncMock),
            patch(
                "sysadmin.monitor.agent.restart_unit",
                new_callable=AsyncMock,
            ) as restart_mock,
        ):
            await agent._handle_status(mock_session, auto_restart_svc, "critical", {})
        restart_mock.assert_not_called()
        assert agent._failure_counts["svc"] == 1

    @pytest.mark.asyncio
    async def test_a_unit_the_arbiter_stopped_is_not_restarted(
        self, agent, mock_session, auto_restart_svc
    ):
        """SNAG-AGENT-013: the lease is read before the restart, and the
        fault is still written, at the quietened rung."""
        from sysadmin.estate import client as estate_client

        agent._arbitration = estate_client.ArbitratedStops(
            reading=estate_client.ARBITRATION_GRANTED,
            units=frozenset({"svc.service"}),
            lease_id=7,
        )
        agent._failure_counts["svc"] = 2
        with (
            patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra,
            patch(
                "sysadmin.monitor.agent.restart_unit", new_callable=AsyncMock
            ) as restart_mock,
        ):
            alerts = await agent._handle_status(
                mock_session, auto_restart_svc, "unreachable", {}
            )
        restart_mock.assert_not_called()
        assert alerts == 1
        assert ra.call_args.kwargs["title"] == "svc unreachable"
        assert ra.call_args.kwargs["severity"] != "critical"

    @pytest.mark.asyncio
    async def test_one_restart_per_outage(self, agent, mock_session, auto_restart_svc):
        """A second streak in the same outage raises a critical that says the
        restart did not bring it back, and restarts nothing; a healthy poll
        re-arms it."""
        with (
            patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra,
            patch(
                "sysadmin.monitor.agent.restart_unit",
                new_callable=AsyncMock,
                return_value=(True, "ok"),
            ) as restart_mock,
        ):
            for _ in range(6):
                await agent._handle_status(mock_session, auto_restart_svc, "critical", {})
            assert restart_mock.call_count == 1
            # The critical row opened on the first polls, so later polls in
            # one run are deduplicated; a fresh run with no row open shows
            # the sentence a refresh of the open row would carry.
            agent._written_titles = set()
            agent._open_titles = set()
            await agent._handle_status(mock_session, auto_restart_svc, "critical", {})
            assert restart_mock.call_count == 1
            last = ra.call_args.kwargs
            assert last["severity"] == "critical"
            assert last["title"] == "svc critical"
            assert "still down after its automatic restart" in last["message"]

            await agent._handle_status(mock_session, auto_restart_svc, "ok", {})
            for _ in range(3):
                await agent._handle_status(mock_session, auto_restart_svc, "critical", {})
            assert restart_mock.call_count == 2

    @pytest.mark.asyncio
    async def test_a_restart_that_did_not_bring_it_back_is_its_own_critical(
        self, agent, mock_session, auto_restart_svc
    ):
        """Phone item 2: a full streak after the queued restart, a row of its
        own with kind ``restart-failed``, beside the outage row."""
        from sysadmin.monitor.mqtt_alerts import ALERT_KIND_DETAIL

        with (
            patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra,
            patch(
                "sysadmin.monitor.agent.restart_unit",
                new_callable=AsyncMock,
                return_value=(True, "queued"),
            ),
        ):
            per_poll = []
            for _ in range(7):
                before = ra.call_count
                await agent._handle_status(mock_session, auto_restart_svc, "critical", {})
                per_poll.append([c.kwargs["title"] for c in ra.call_args_list[before:]])
        # Restarted on poll 3; polls 4 and 5 are a slow start, not a failed
        # restart; poll 6 is. Deduplicated within the run after that.
        assert per_poll[2] == ["svc auto-restarted"]
        assert [i for i, t in enumerate(per_poll) if "svc restart-failed" in t] == [5]
        row = next(c.kwargs for c in ra.call_args_list
                   if c.kwargs["title"] == "svc restart-failed")
        assert row["severity"] == "critical"
        assert row["details"][ALERT_KIND_DETAIL] == "restart-failed"
        assert row["details"]["unit"] == "svc.service"
        assert "after its automatic restart" in row["message"]
        # The outage row is judged on that poll too, so the sweep keeps it open.
        assert "svc critical" in agent._judged_titles
        assert "svc restart-failed" in agent._judged_titles

    @pytest.mark.asyncio
    async def test_a_unit_the_arbiter_stopped_after_its_restart_is_no_failed_restart(
        self, agent, mock_session, auto_restart_svc
    ):
        from sysadmin.estate import client as estate_client

        agent._restarted.add("svc")
        agent._failure_counts["svc"] = 5
        agent._arbitration = estate_client.ArbitratedStops(
            reading=estate_client.ARBITRATION_GRANTED,
            units=frozenset({"svc.service"}),
            lease_id=7,
        )
        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            await agent._handle_status(mock_session, auto_restart_svc, "unreachable", {})
        titles = [c.kwargs["title"] for c in ra.call_args_list]
        assert titles == ["svc unreachable"]

    @pytest.mark.asyncio
    async def test_no_restart_means_no_failed_restart(self, agent, mock_session, svc):
        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            for _ in range(10):
                await agent._handle_status(mock_session, svc, "critical", {})
        titles = {c.kwargs["title"] for c in ra.call_args_list}
        assert "svc restart-failed" not in titles

    @pytest.mark.asyncio
    async def test_non_controllable_skips_auto_restart(self, agent, mock_session):
        """Non-controllable services should not auto-restart even with auto_restart=True."""
        svc = ServiceEntry(
            name="pg", kind="systemd",
            systemd={"unit": "postgresql.service", "scope": "system"},
            controllable=False, auto_restart=True, auto_restart_after_checks=1,
        )
        agent._failure_counts["pg"] = 0
        with (
            patch.object(agent, "raise_alert", new_callable=AsyncMock),
            patch(
                "sysadmin.monitor.agent.restart_unit",
                new_callable=AsyncMock,
            ) as restart_mock,
        ):
            await agent._handle_status(mock_session, svc, "critical", {})
        restart_mock.assert_not_called()


# ---------------------------------------------------------------------------
# Resource snapshot
# ---------------------------------------------------------------------------


VMemory = namedtuple("VMemory", ["used", "total", "percent"])
SwapInfo = namedtuple("SwapInfo", ["used", "total", "percent"])
DiskUsage = namedtuple("DiskUsage", ["total", "used", "free", "percent"])
Partition = namedtuple("Partition", ["device", "mountpoint", "fstype", "opts"])


class TestResourceSnapshot:
    @pytest.mark.asyncio
    async def test_snapshot_fields(self, agent, mock_config):
        with (
            patch("sysadmin.monitor.agent.psutil") as mock_psutil,
            patch(
                "sysadmin.monitor.agent.get_gpu_usage", new_callable=AsyncMock
            ) as mock_gpu,
        ):
            mock_psutil.cpu_percent.return_value = 42.5
            mock_psutil.virtual_memory.return_value = VMemory(
                used=8 * 1024**3, total=16 * 1024**3, percent=50.0
            )
            mock_psutil.swap_memory.return_value = SwapInfo(
                used=1024**3, total=4 * 1024**3, percent=25.0
            )
            mock_psutil.getloadavg.return_value = (1.5, 2.0, 1.8)
            mock_psutil.disk_partitions.return_value = [
                Partition("/dev/sda1", "/", "ext4", "rw"),
            ]
            mock_psutil.disk_usage.return_value = DiskUsage(
                total=500 * 1024**3,
                used=400 * 1024**3,
                free=100 * 1024**3,
                percent=80.0,
            )
            mock_gpu.return_value = {
                "card0": {
                    "name": "Test GPU",
                    "gpu_percent": 30,
                    "temp_c": 65.0,
                    "vram_used_mb": 3000,
                    "vram_total_mb": 24000,
                    "vram_percent": 12.5,
                    "power_w": 80.0,
                }
            }

            snapshot = await agent._take_resource_snapshot(mock_config)

        assert isinstance(snapshot, ResourceSnapshot)
        assert snapshot.cpu_percent == 42.5
        assert snapshot.ram_percent == 50.0
        assert snapshot.load_avg_1m == 1.5
        assert "/" in snapshot.disk_usage
        assert "card0" in snapshot.gpu_usage
        assert snapshot.gpu_usage["card0"]["gpu_percent"] == 30

    @pytest.mark.asyncio
    async def test_the_collector_is_given_the_configured_slot(self, agent, mock_config):
        """The agent hands over ``config.gpu_pci_slot`` (`SNAG-GPU-004`).

        The slot asserted here is deliberately **not** the estate default
        the collector falls back to: an assertion against that value
        passes whether the agent passes anything at all, so a
        ``config.yaml`` override could fail to reach the collector with
        every test still green.
        """
        config = mock_config.model_copy(deep=True)
        config.gpu_pci_slot = "0000:99:00.0"

        with (
            patch("sysadmin.monitor.agent.psutil") as mock_psutil,
            patch(
                "sysadmin.monitor.agent.get_gpu_usage", new_callable=AsyncMock
            ) as mock_gpu,
        ):
            mock_psutil.cpu_percent.return_value = 1.0
            mock_psutil.virtual_memory.return_value = VMemory(
                used=1024**3, total=2 * 1024**3, percent=50.0
            )
            mock_psutil.swap_memory.return_value = SwapInfo(
                used=0, total=1024**3, percent=0.0
            )
            mock_psutil.getloadavg.return_value = (1.0, 1.0, 1.0)
            mock_psutil.disk_partitions.return_value = []
            mock_gpu.return_value = {}

            await agent._take_resource_snapshot(config)

        mock_gpu.assert_awaited_once_with("0000:99:00.0")

    @pytest.mark.asyncio
    async def test_psutil_calls_run_off_event_loop(self, agent, mock_config):
        """cpu_percent(interval=1) blocks for 1s — it must not run on the loop (SNAG-API-003)."""
        import asyncio

        def _cpu_percent_off_loop(interval=None):
            # asyncio.to_thread runs the collection in a worker thread,
            # where there is no running event loop.
            with pytest.raises(RuntimeError):
                asyncio.get_running_loop()
            return 10.0

        gpu_patch = patch(
            "sysadmin.monitor.agent.get_gpu_usage", new_callable=AsyncMock
        )
        with (
            patch("sysadmin.monitor.agent.psutil") as mock_psutil,
            gpu_patch as mock_gpu,
        ):
            mock_psutil.cpu_percent.side_effect = _cpu_percent_off_loop
            mock_psutil.virtual_memory.return_value = VMemory(
                used=8 * 1024**3, total=16 * 1024**3, percent=50.0
            )
            mock_psutil.swap_memory.return_value = SwapInfo(
                used=1024**3, total=4 * 1024**3, percent=25.0
            )
            mock_psutil.getloadavg.return_value = (1.0, 1.0, 1.0)
            mock_psutil.disk_partitions.return_value = []
            mock_gpu.return_value = {}

            snapshot = await agent._take_resource_snapshot(mock_config)

        assert snapshot.cpu_percent == 10.0


# ---------------------------------------------------------------------------
# Threshold alerting
# ---------------------------------------------------------------------------


class TestCheckThresholds:
    @pytest.mark.asyncio
    async def test_high_ram_alerts(self, agent, mock_session):
        thresholds = Thresholds(ram_warning_percent=85)
        snapshot = ResourceSnapshot(
            cpu_percent=10, ram_percent=90, ram_used_mb=14000, ram_total_mb=16000,
            disk_usage={}, gpu_usage={},
        )
        with patch.object(agent, "raise_alert", new_callable=AsyncMock):
            alerts = await agent._check_thresholds(mock_session, snapshot, thresholds)
        assert alerts >= 1

    @pytest.mark.asyncio
    async def test_normal_ram_no_alert(self, agent, mock_session):
        thresholds = Thresholds(ram_warning_percent=85)
        snapshot = ResourceSnapshot(
            cpu_percent=10, ram_percent=50, ram_used_mb=8000, ram_total_mb=16000,
            disk_usage={}, gpu_usage={},
        )
        alerts = await agent._check_thresholds(mock_session, snapshot, thresholds)
        assert alerts == 0

    @pytest.mark.asyncio
    async def test_disk_critical_alerts(self, agent, mock_session):
        thresholds = Thresholds(disk_warning_percent=80, disk_critical_percent=90)
        snapshot = ResourceSnapshot(
            cpu_percent=10, ram_percent=50, ram_used_mb=8000, ram_total_mb=16000,
            disk_usage={"/": {"percent": 95}}, gpu_usage={},
        )
        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            alerts = await agent._check_thresholds(mock_session, snapshot, thresholds)
        assert alerts >= 1
        # Should be critical, not just warning
        ra.assert_called_once()
        assert ra.call_args.kwargs["severity"] == "critical"

    @pytest.mark.asyncio
    async def test_disk_warning_alerts(self, agent, mock_session):
        thresholds = Thresholds(disk_warning_percent=80, disk_critical_percent=90)
        snapshot = ResourceSnapshot(
            cpu_percent=10, ram_percent=50, ram_used_mb=8000, ram_total_mb=16000,
            disk_usage={"/": {"percent": 85}}, gpu_usage={},
        )
        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            alerts = await agent._check_thresholds(mock_session, snapshot, thresholds)
        assert alerts >= 1
        ra.assert_called_once()
        assert ra.call_args.kwargs["severity"] == "warning"

    @pytest.mark.parametrize(
        ("mount", "percent", "severity"),
        [
            ("/run/media/gaddi/FF7B-FA7A", 92.8, "warning"),
            ("/run/media/gaddi/FF7B-FA7A", 100, "warning"),
            ("/", 92.8, "critical"),
            ("/efi", 92.8, "critical"),
            ("/mnt/backup", 92.8, "critical"),
            ("/run/mediaserver", 92.8, "critical"),
        ],
    )
    @pytest.mark.asyncio
    async def test_only_a_plugged_in_drive_is_capped_at_warning(
        self, agent, mock_session, mount, percent, severity
    ):
        """A full USB stick must not page the phone; a full system disk must."""
        thresholds = Thresholds(disk_warning_percent=80, disk_critical_percent=90)
        snapshot = ResourceSnapshot(
            cpu_percent=10, ram_percent=50, ram_used_mb=8000, ram_total_mb=16000,
            disk_usage={mount: {"percent": percent}}, gpu_usage={},
        )
        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            await agent._check_thresholds(mock_session, snapshot, thresholds)
        ra.assert_called_once()
        assert ra.call_args.kwargs["severity"] == severity
        assert ra.call_args.kwargs["title"] == disk_alert_title(
            mount, critical=severity == "critical"
        )


# ---------------------------------------------------------------------------
# The update window: `updated_by` (docs/design/services.md)
# ---------------------------------------------------------------------------


def _units(states: dict[str, list[dict] | dict]):
    """A ``get_unit_status`` stub answering per unit, in order of call.

    A list is consumed one reading per call (the last repeats); a dict
    answers every call. Every call is recorded on ``.calls``.
    """
    calls: list[str] = []

    async def fake(unit, user=False, **_):
        calls.append(unit)
        answer = states[unit]
        if isinstance(answer, list):
            answer = answer.pop(0) if len(answer) > 1 else answer[0]
        if isinstance(answer, Exception):
            raise answer
        return answer

    fake.calls = calls  # type: ignore[attr-defined]
    return fake


_STOPPED = {"is_active": False, "ActiveState": "inactive", "Unit": "job.service"}
_ARMED = {"is_active": True, "ActiveState": "active", "Unit": "job.service"}
_JOB_OK = {"ActiveState": "inactive", "Result": "success"}
_UPDATING = {"is_active": False, "ActiveState": "activating"}
_UPDATER_IDLE = {"is_active": False, "ActiveState": "inactive"}


class TestUpdateWindow:
    @pytest.fixture
    def timer(self):
        return ServiceEntry(
            name="job-timer", kind="timer",
            systemd={"unit": "job.timer", "scope": "user"},
            controllable=False, updated_by="updater.service",
        )

    @pytest.mark.asyncio
    async def test_a_timer_stopped_while_its_updater_runs_is_degraded(
        self, agent, timer
    ):
        fake = _units({
            "job.timer": _STOPPED,
            "updater.service": _UPDATING,
            "job.service": _JOB_OK,
        })
        with patch("sysadmin.monitor.agent.get_unit_status", side_effect=fake):
            status, _, details = await agent._check_service(timer)

        assert status == "degraded"
        assert details["reason"] == "stopped while updater.service runs"
        assert details["updated_by"] == "updater.service"

    @pytest.mark.asyncio
    async def test_the_same_timer_with_its_updater_idle_is_critical(
        self, agent, timer
    ):
        fake = _units({
            "job.timer": _STOPPED,
            "updater.service": _UPDATER_IDLE,
            "job.service": _JOB_OK,
        })
        with patch("sysadmin.monitor.agent.get_unit_status", side_effect=fake):
            status, _, _ = await agent._check_service(timer)

        assert status == "critical"
        # Read twice: once, then once more after the updater read idle.
        assert fake.calls.count("job.timer") == 2

    @pytest.mark.asyncio
    async def test_a_timer_started_again_between_the_reads_is_not_critical(
        self, agent, timer
    ):
        """The pause is 2 to 6 s: the updater can finish and start the
        timer again after the first read and before its own."""
        fake = _units({
            "job.timer": [_STOPPED, _ARMED],
            "updater.service": _UPDATER_IDLE,
            "job.service": _JOB_OK,
        })
        with patch("sysadmin.monitor.agent.get_unit_status", side_effect=fake):
            status, _, _ = await agent._check_service(timer)

        assert status == "ok"

    @pytest.mark.asyncio
    async def test_an_unreadable_updater_keeps_the_critical(self, agent, timer):
        fake = _units({
            "job.timer": _STOPPED,
            "updater.service": SystemdQueryError("no ActiveState"),
            "job.service": _JOB_OK,
        })
        with patch("sysadmin.monitor.agent.get_unit_status", side_effect=fake):
            status, _, _ = await agent._check_service(timer)

        assert status == "critical"

    @pytest.mark.asyncio
    async def test_an_undeclared_timer_is_critical_and_reads_no_updater(
        self, agent
    ):
        plain = ServiceEntry(
            name="job-timer", kind="timer",
            systemd={"unit": "job.timer", "scope": "user"}, controllable=False,
        )
        fake = _units({"job.timer": _STOPPED, "job.service": _JOB_OK})
        with patch("sysadmin.monitor.agent.get_unit_status", side_effect=fake):
            status, _, _ = await agent._check_service(plain)

        assert status == "critical"
        assert "updater.service" not in fake.calls
        assert fake.calls.count("job.timer") == 1

    @pytest.mark.asyncio
    async def test_the_updater_is_read_once_per_run(self, agent, timer):
        other = timer.model_copy(update={"name": "other-timer"})
        fake = _units({
            "job.timer": _STOPPED,
            "updater.service": _UPDATING,
            "job.service": _JOB_OK,
        })
        with patch("sysadmin.monitor.agent.get_unit_status", side_effect=fake):
            await agent._check_service(timer)
            await agent._check_service(other)

        assert fake.calls.count("updater.service") == 1

    @pytest.mark.asyncio
    async def test_an_active_updater_is_not_running(self, agent, timer):
        """`active` on a oneshot is RemainAfterExit=yes after its run, which
        would hold for ever; only `activating` is a run."""
        fake = _units({
            "job.timer": _STOPPED,
            "updater.service": {"is_active": True, "ActiveState": "active"},
            "job.service": _JOB_OK,
        })
        with patch("sysadmin.monitor.agent.get_unit_status", side_effect=fake):
            status, _, _ = await agent._check_service(timer)

        assert status == "critical"


class TestHttpThroughAnUpdate:
    """SNAG-SVC-011: a check landing in Alfred's rebuild paged the phone."""

    @pytest.fixture
    def web(self):
        return ServiceEntry(
            name="web", kind="http", url="http://localhost:3100",
            systemd={"unit": "web.service", "scope": "user"},
            auto_restart=True, updated_by="updater.service",
            outage_kind="alfred-down",
        )

    async def _check(self, agent, http_client, web, answers, states):
        http_client.get = AsyncMock(side_effect=answers)
        fake = _units(states)
        with patch("sysadmin.monitor.agent.get_unit_status", side_effect=fake):
            return await agent._check_service(web), fake.calls

    @pytest.mark.asyncio
    @pytest.mark.parametrize("fault", [
        httpx.ConnectError("refused"),
        httpx.ReadTimeout("slow"),
        httpx.RemoteProtocolError("closed mid-shutdown"),
    ])
    @pytest.mark.parametrize("unit_state", ["activating", "active", "inactive"])
    async def test_no_answer_while_its_updater_runs_is_degraded(
        self, agent, http_client, mock_session, web, fault, unit_state
    ):
        (status, _, details), _ = await self._check(
            agent, http_client, web, [fault],
            {"updater.service": _UPDATING,
             "web.service": {"is_active": False, "ActiveState": unit_state}},
        )

        assert status == "degraded"
        assert details["reason"] == "not answering while updater.service runs"
        assert details["updated_by"] == "updater.service"
        # What was seen is kept beside why it was excused.
        assert details["error"]
        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            await agent._handle_status(mock_session, web, status, details)
        ra.assert_not_called()

    @pytest.mark.asyncio
    async def test_a_deploy_that_hangs_still_warns_and_then_pages(
        self, agent, http_client, mock_session, web
    ):
        refused = httpx.ConnectError("refused")
        with patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra:
            for _ in range(DEGRADED_STREAK):
                (status, _, details), _ = await self._check(
                    agent, http_client, web, [refused],
                    {"updater.service": _UPDATING, "web.service": _UPDATING},
                )
                await agent._handle_status(mock_session, web, status, details)
            ra.assert_called_once()
            assert ra.call_args.kwargs["severity"] == "warning"
            assert "updater.service runs" in ra.call_args.kwargs["message"]

            # The updater ends and the service is still down: the page.
            ra.reset_mock()
            agent._updaters = {}
            (status, _, details), _ = await self._check(
                agent, http_client, web, [refused, refused],
                {"updater.service": _UPDATER_IDLE},
            )
            await agent._handle_status(mock_session, web, status, details)
        assert ra.call_args.kwargs["severity"] == "critical"
        assert ra.call_args.kwargs["details"]["alert_kind"] == "alfred-down"

    @pytest.mark.asyncio
    async def test_an_idle_updater_costs_one_more_look_and_keeps_the_outage(
        self, agent, http_client, web
    ):
        refused = httpx.ConnectError("refused")
        (status, _, details), _ = await self._check(
            agent, http_client, web, [refused, refused],
            {"updater.service": _UPDATER_IDLE},
        )

        assert status == "unreachable"
        assert details == {"error": "connection refused"}
        assert http_client.get.await_count == 2

    @pytest.mark.asyncio
    async def test_a_deploy_that_ended_between_the_reads_is_ok(
        self, agent, http_client, web
    ):
        (status, _, _), _ = await self._check(
            agent, http_client, web,
            [httpx.ConnectError("refused"), MagicMock(status_code=200)],
            {"updater.service": _UPDATER_IDLE,
             "web.service": {"is_active": True, "ActiveState": "active"}},
        )

        assert status == "ok"

    @pytest.mark.asyncio
    @pytest.mark.parametrize("unit", [
        {"is_active": False, "ActiveState": "failed"},
        SystemdQueryError("no ActiveState"),
    ])
    async def test_a_unit_given_up_on_or_unread_is_still_an_outage(
        self, agent, http_client, web, unit
    ):
        (status, _, _), _ = await self._check(
            agent, http_client, web, [httpx.ConnectError("refused")],
            {"updater.service": _UPDATING, "web.service": unit},
        )

        assert status == "unreachable"

    @pytest.mark.asyncio
    @pytest.mark.parametrize("already", ["counting", "restarted"])
    async def test_an_outage_older_than_the_deploy_is_not_excused(
        self, agent, http_client, web, already
    ):
        """``degraded`` resets the count its restart is waiting on."""
        if already == "counting":
            agent._failure_counts["web"] = 2
        else:
            agent._restarted.add("web")
        (status, _, _), calls = await self._check(
            agent, http_client, web, [httpx.ConnectError("refused")],
            {"updater.service": _UPDATING, "web.service": _UPDATING},
        )

        assert status == "unreachable"
        assert calls == []

    @pytest.mark.asyncio
    async def test_a_5xx_during_a_deploy_is_not_excused(
        self, agent, http_client, web
    ):
        (status, _, _), calls = await self._check(
            agent, http_client, web, [MagicMock(status_code=500)],
            {"updater.service": _UPDATING},
        )

        assert status == "critical"
        assert calls == []

    @pytest.mark.asyncio
    async def test_an_undeclared_service_reads_no_updater(
        self, agent, http_client, http_service
    ):
        (status, _, _), calls = await self._check(
            agent, http_client, http_service, [httpx.ConnectError("refused")], {},
        )

        assert status == "unreachable"
        assert calls == []
        assert http_client.get.await_count == 1


class TestRestartHeldByUpdater:
    @pytest.fixture
    def backend(self):
        return ServiceEntry(
            name="svc", kind="systemd",
            systemd={"unit": "svc.service", "scope": "user"},
            auto_restart=True, auto_restart_after_checks=3,
            updated_by="updater.service",
        )

    @pytest.mark.asyncio
    async def test_the_restart_waits_for_the_updater_and_then_fires(
        self, agent, mock_session, backend
    ):
        agent._failure_counts["svc"] = 2
        updating = _units({"updater.service": _UPDATING})
        with (
            patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra,
            patch("sysadmin.monitor.agent.get_unit_status", side_effect=updating),
            patch(
                "sysadmin.monitor.agent.restart_unit", new_callable=AsyncMock
            ) as restart_mock,
        ):
            await agent._handle_status(mock_session, backend, "critical", {})

        restart_mock.assert_not_called()
        # Held, not spent: the count keeps rising and no restart is owed.
        assert agent._failure_counts["svc"] == 3
        assert "svc" not in agent._restarted
        kwargs = ra.call_args.kwargs
        assert kwargs["title"] == "svc critical"
        assert kwargs["severity"] == "critical"
        assert kwargs["details"]["restart_held_by"] == "updater.service"
        assert "held while updater.service runs" in kwargs["message"]

        # The next run: the updater has finished and the unit is still down.
        agent._updaters = {}
        idle = _units({"updater.service": _UPDATER_IDLE})
        with (
            patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra,
            patch("sysadmin.monitor.agent.get_unit_status", side_effect=idle),
            patch(
                "sysadmin.monitor.agent.restart_unit",
                new_callable=AsyncMock,
                return_value=(True, "queued"),
            ) as restart_mock,
        ):
            await agent._handle_status(mock_session, backend, "critical", {})

        restart_mock.assert_called_once_with("svc.service", user=True, no_block=True)
        assert "auto-restarted" in ra.call_args.kwargs["title"]

    @pytest.mark.asyncio
    async def test_below_the_threshold_the_updater_is_not_asked(
        self, agent, mock_session, backend
    ):
        fake = _units({"updater.service": _UPDATING})
        with (
            patch.object(agent, "raise_alert", new_callable=AsyncMock) as ra,
            patch("sysadmin.monitor.agent.get_unit_status", side_effect=fake),
        ):
            await agent._handle_status(mock_session, backend, "critical", {})

        assert fake.calls == []
        # The key is on every row of the family; the value carries the news.
        assert ra.call_args.kwargs["details"]["restart_held_by"] is None


class TestUpdatedByDeclaration:
    def test_refused_where_nothing_reads_it(self):
        with pytest.raises(ValueError, match="updated_by is read only"):
            ServiceEntry(
                name="web", kind="http", url="http://localhost/health",
                updated_by="updater.service",
            )

    def test_must_name_a_service(self):
        with pytest.raises(ValueError, match="must name a .service unit"):
            ServiceEntry(
                name="job-timer", kind="timer",
                systemd={"unit": "job.timer", "scope": "user"},
                updated_by="updater.timer",
            )


# ---------------------------------------------------------------------------
# The launcher's double page: `failure_paged_by` (Session 529)
# ---------------------------------------------------------------------------

#: The launcher's last trigger, 2026-12-14 20:30:04 UTC, as systemd renders
#: it under ``--timestamp=unix`` (read off the live timer that evening).
_TRIGGER_EPOCH = 1797280204
_FIRING_NOW = "2026-12-14T20:30:05.120000+00:00"
#: The launcher's exit, eight seconds on, as the live one took on 2026-12-26.
_EXIT_EPOCH = _TRIGGER_EPOCH + 8
_LAUNCHER_ARMED = {
    "is_active": True, "ActiveState": "active",
    "Unit": "launcher.service", "LastTriggerUSec": f"@{_TRIGGER_EPOCH}",
}
_LAUNCHER_FAILED = {
    "ActiveState": "failed", "Result": "exit-code",
    "ExecMainCode": "1", "ExecMainStatus": "1",
}
_SLOT_RUN_ID = "5e1f0c2a-9b7d-4c1e-8f3a-2d6b9e0a7c41"


def _run_row(**overrides) -> dict:
    """One row in the live route's shape (``GET /api/estate/sessions/runs``)."""
    row = {
        "id": _SLOT_RUN_ID, "kind": "timed", "repo": "gitfit",
        "started_at": _FIRING_NOW, "ended_at": _FIRING_NOW,
        "outcome": "failed",
        "reason": "unit not started: systemctl start exited 5",
        "next_action": None, "base_commit": None, "branch": None,
        "pull_request": None,
        "unit": f"estate-manager-session-timed@{_SLOT_RUN_ID}.service",
        "session_name": None, "usage_readings": [],
        "hook_event_count": 0, "final_message_chars": None,
    }
    row.update(overrides)
    return row


def _runs(*rows: dict) -> dict:
    return {
        "generated_at": "2026-12-14T20:35:00.000000+00:00",
        "runs": list(rows), "truncated": False,
    }


class TestLauncherDoublePage:
    @pytest.fixture
    def launcher(self):
        return ServiceEntry(
            name="launcher-timer", kind="timer",
            systemd={"unit": "launcher.timer", "scope": "user"},
            controllable=False, failure_paged_by="session_runs",
        )

    @staticmethod
    def _answer(http_client, payload: dict) -> None:
        url = "http://127.0.0.1:8400/api/estate/sessions/runs"
        http_client.get.return_value = httpx.Response(
            200, json=payload, request=httpx.Request("GET", url)
        )

    async def _check(self, agent, svc, exited: str | Exception = f"@{_EXIT_EPOCH}"):
        """The box's renderings: ``LastTriggerUSec`` is ``@<epoch>`` only
        when ``start_instant`` asks for ``--timestamp=unix``, and the wall
        clock otherwise, so a read that dropped the flag parses nothing.
        The launcher's exit instant is served only under the flag, as the
        property is requested only with it."""

        async def fake(unit, user=False, *, start_instant=False):
            if unit == "launcher.service":
                if not start_instant:
                    return _LAUNCHER_FAILED
                if isinstance(exited, Exception):
                    raise exited
                return {**_LAUNCHER_FAILED, "ExecMainExitTimestamp": exited}
            trigger = (
                f"@{_TRIGGER_EPOCH}" if start_instant
                else "Mon 2026-12-14 20:30:04 GMT"
            )
            return {**_LAUNCHER_ARMED, "LastTriggerUSec": trigger}

        with patch("sysadmin.monitor.agent.get_unit_status", side_effect=fake):
            return await agent._check_service(svc)

    @pytest.mark.asyncio
    async def test_a_slot_run_systemd_would_not_start_pages_once(
        self, agent, launcher, http_client
    ):
        """The double page: the row is item 4's critical, so the timer's
        reading is the quiet one, and the two together page once."""
        from sysadmin.estate.judgements import judge_session_runs

        payload = _runs(_run_row())
        self._answer(http_client, payload)
        status, _, details = await self._check(agent, launcher)

        assert status == "degraded"
        assert details["paged_by"] == [_SLOT_RUN_ID]
        assert "5e1f0c2a" in details["reason"]
        assert details["last_result"] == "exit-code"
        item_four = judge_session_runs(payload, 22.0)
        pages = [j for j in item_four if j.severity == "critical"]
        pages += [status] if status == "critical" else []
        assert len(pages) == 1

    @pytest.mark.asyncio
    async def test_an_ordinary_start_ends_skipped_and_the_timer_still_pages(
        self, agent, launcher, http_client
    ):
        """``begin`` ends an unstarted ordinary run ``skipped``, which item
        4 does not judge: the timer's critical is that fault's one page."""
        self._answer(http_client, _runs(_run_row(outcome="skipped", kind="coding")))
        status, _, details = await self._check(agent, launcher)

        assert status == "critical"
        assert "paged_by" not in details

    @pytest.mark.asyncio
    async def test_a_launcher_that_crashed_after_a_reconcile_still_pages(
        self, agent, launcher, http_client
    ):
        """A run the firing's reconcile ended started at an earlier firing,
        so it does not excuse a launcher that then raised."""
        reconciled = _run_row(
            outcome="hung", started_at="2026-12-14T18:30:04.000000+00:00"
        )
        self._answer(http_client, _runs(reconciled))
        status, _, _ = await self._check(agent, launcher)

        assert status == "critical"

    @pytest.mark.asyncio
    async def test_an_earlier_firings_row_does_not_excuse_this_one(
        self, agent, launcher, http_client
    ):
        earlier = "2026-12-14T20:00:04.500000+00:00"
        self._answer(http_client, _runs(_run_row(started_at=earlier, ended_at=earlier)))
        status, _, _ = await self._check(agent, launcher)

        assert status == "critical"

    @pytest.mark.asyncio
    async def test_the_trigger_second_itself_counts(
        self, agent, launcher, http_client
    ):
        """``@<epoch>`` truncates to the second, so a row stamped inside the
        trigger's own second is this firing's."""
        same_second = "2026-12-14T20:30:04.000000+00:00"
        self._answer(
            http_client, _runs(_run_row(started_at=same_second, ended_at=same_second))
        )
        status, _, _ = await self._check(agent, launcher)

        assert status == "degraded"

    @pytest.mark.asyncio
    async def test_a_row_written_after_the_launcher_exited_does_not_excuse_it(
        self, agent, launcher, http_client
    ):
        """SNAG-SVC-010: ``estate-sessions next`` wrote it eleven minutes on,
        in the same half hour as a launcher that crashed on its own."""
        later = "2026-12-14T20:41:30.000000+00:00"
        self._answer(http_client, _runs(_run_row(started_at=later, ended_at=later)))
        status, _, details = await self._check(agent, launcher)

        assert status == "critical"
        assert "paged_by" not in details

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        ("instant", "expected"),
        [
            ("2026-12-14T20:30:12.999999+00:00", "degraded"),
            ("2026-12-14T20:30:13.000000+00:00", "critical"),
        ],
    )
    async def test_the_exit_second_counts_whole_and_the_next_does_not(
        self, agent, launcher, http_client, instant, expected
    ):
        """``@<epoch>`` truncates the exit too, so a row stamped inside that
        second may be the launcher's own and one in the next cannot be."""
        self._answer(
            http_client, _runs(_run_row(started_at=instant, ended_at=instant))
        )
        status, _, _ = await self._check(agent, launcher)

        assert status == expected

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "exited", ["", SystemdQueryError("no answer")], ids=["empty", "unread"]
    )
    async def test_an_unknown_exit_keeps_the_critical(
        self, agent, launcher, http_client, exited
    ):
        """Empty is what systemd renders when the main process never ran,
        and such a launcher wrote no row."""
        self._answer(http_client, _runs(_run_row()))
        status, _, _ = await self._check(agent, launcher, exited)

        assert status == "critical"

    @pytest.mark.asyncio
    async def test_an_unread_estate_keeps_the_critical(
        self, agent, launcher, http_client
    ):
        http_client.get.side_effect = httpx.ConnectError("refused")
        status, _, _ = await self._check(agent, launcher)

        assert status == "critical"

    @pytest.mark.asyncio
    async def test_an_undeclared_timer_never_asks_the_estate(
        self, agent, http_client
    ):
        plain = ServiceEntry(
            name="launcher-timer", kind="timer",
            systemd={"unit": "launcher.timer", "scope": "user"}, controllable=False,
        )
        self._answer(http_client, _runs(_run_row()))
        status, _, _ = await self._check(agent, plain)

        assert status == "critical"
        http_client.get.assert_not_called()

    def test_refused_where_nothing_reads_it(self):
        with pytest.raises(ValueError, match="failure_paged_by is read only"):
            ServiceEntry(
                name="web", kind="http", url="http://localhost/health",
                failure_paged_by="session_runs",
            )

    def test_declared_on_the_launcher_alone(self):
        from pathlib import Path

        from sysadmin.monitor.services import load_services

        live = Path(__file__).parent.parent / "services.yaml"
        declared = [s.name for s in load_services(live).services if s.failure_paged_by]
        assert declared == ["estate-manager-sessions-timer"]

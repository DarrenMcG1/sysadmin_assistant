"""``EstateJudgeAgent``'s lifecycle — dedup, the sweep, and unknown.

Three properties, each of which is a defect this repository has already
paid for once somewhere else:

1. **No flip-flop.** ``monitor/collation.py`` records that dedup and a
   set-based resolve are mutually exclusive — *when the sweep's
   exclusion set is the titles the run raised*.  A deduplicating family
   raises nothing on its second run, so its still-true row is resolved,
   then re-raised, and because the tray fingerprints on
   ``{severity}:{title}`` every flip clears the suppression and notifies
   again: a pile-up that also reads as recovery.  This agent excludes
   the titles the run **judged**, which is a different set, and these
   tests are what pin the difference.

2. **A partial pull resolves nothing outside itself.** Four independent
   surfaces come from one process, so three answering while one 500s is
   a real state.  Sweeping globally would close every health breach and
   idle nudge on the strength of a payload nobody received —
   ``_resolve_recovered``'s "resolving on unknown announces a recovery
   nobody observed", applied per surface instead of per service.

3. **8400 being down is not this agent's alert.**
   ``estate-manager-api`` is an ``http`` entry in ``services.yaml``
   already, and a second owner of one lifecycle is the defect this
   repository has now found at three scales.

Sessions are mocked, so a ``WHERE`` clause has no effect here: the
resolve is asserted on the ids handed to ``session.execute`` and on the
compiled statement, not by round trip.  The same limit
``tests/test_alert_recovery.py`` records.
"""

import uuid
from unittest.mock import AsyncMock, MagicMock

import pytest

from sysadmin.estate import hook_wiring
from sysadmin.estate.agent import SURFACE_DETAIL_KEY, EstateJudgeAgent
from sysadmin.estate.client import SURFACES, SurfaceResult
from sysadmin.estate.judgements import DEFAULT_SEVERITY, TRANSIENT_HOLDER_SEVERITY
from sysadmin.units.ports import attribution_from_blob

HOUR = 3600.0

# A payload set with exactly one fault in it: the scan is 30 hours old.
STALE_SCAN = {
    "scans_total": 12,
    "last_scan": {
        "run_type": "timer",
        "started_at": "2026-08-12T04:30:00+00:00",
        "finished_at": "2026-08-12T04:30:02+00:00",
        "age_seconds": 30 * HOUR,
        "projects_scanned": 26,
        "undeclared": 9,
        "parse_failures": 0,
        "repos_skipped": 0,
        "sources_unreachable": [],
        "estate_written": True,
        "error": None,
    },
}
FRESH_SCAN = {
    **STALE_SCAN,
    "last_scan": {**STALE_SCAN["last_scan"], "age_seconds": 2 * HOUR},
}
CLEAN_AUDIT = {
    "audits_total": 3,
    "last_audit": {
        "run_type": "timer",
        "verdict": "findings",
        "started_at": "2026-08-13T05:03:00+00:00",
        "finished_at": "2026-08-13T05:03:01+00:00",
        "age_seconds": 2 * HOUR,
        "checks_run": 4,
        "checks_errored": 0,
        "findings_total": 10,
        # The wiring summary publishes which file it read (estate
        # message `999f4432`), and this fixture names the file this box's
        # own read resolves to — so the derived `settings_path` surface
        # is read and agrees by default, and a test about any other
        # surface is not also a test about SNAG-CFG-007.
        "checks": {
            "wiring": {
                "status": "ok",
                "error": None,
                "findings": 0,
                "inputs": {
                    "settings_file": hook_wiring._where(
                        hook_wiring.SETTINGS_PATH.expanduser()
                    )
                },
            }
        },
        "publish_error": None,
        "error": None,
    },
}
#: The audit's findings surface as served on 2026-08-14 — one ``warn``,
#: which this repository does not judge, so the default pull is quiet.
#: A ``breach`` payload is built per-test by ``port_breach``.
NO_FINDINGS = {
    "findings": [
        {
            "check": "ports",
            "severity": "warn",
            "subject": "port 3300",
            "summary": "port 3300 is claimed by venture-assistant but nothing is listening",
            "code": "claimed_but_silent",
            "detail": {"port": 3300},
            "standing_days": 1.3,
        }
    ]
}


def port_breach(port=8888):
    """One unregistered listener, in the shape 8400 serves."""
    return {
        "findings": [
            {
                "check": "ports",
                "severity": "breach",
                "subject": f"port {port}",
                "summary": f"port {port} is listening inside the registry's range",
                "fingerprint": f"ports:port {port}:unclaimed_listener",
                # No `code` key, deliberately: the producer computes one
                # and `AuditFinding` has no column for it, so it never
                # reaches the wire (SNAG-ESTATE-006). A literal that
                # invents a field the producer drops is the thing
                # `tests/test_estate_surface_payloads.py` exists to stop.
                "detail": {"port": port},
                "standing_days": 2.0,
                "runs_observed": 12,
                "age_truncated": False,
            }
        ]
    }


IDLE_QUEUE = {
    "depth": 0,
    "oldest_waiting_seconds": None,
    "dropped_total": 1,
    "expired_total": 0,
    "grants_total": 2,
    # ADR-0077's pair, present and ``None`` — an idle queue has nothing
    # waiting, so there is nothing to explain.
    "waiting_reason": None,
    "oldest_unexplained_wait_seconds": None,
    "active_lease": None,
}
NO_ATTENTION = {"health": [], "nudges": []}
#: The sessions route as served on 2026-12-06: one firing that skipped,
#: which the judge leaves alone, so the default pull is quiet.
NO_FAILED_RUNS = {
    "runs": [
        {
            "id": "3f6aba70-6754-4d80-b1c5-1b2d84b2cdd1",
            "kind": None,
            "repo": None,
            "started_at": "2026-12-06T16:31:55.983098+00:00",
            "ended_at": "2026-12-06T16:31:55.983098+00:00",
            "outcome": "skipped",
            "reason": "no repository eligible",
        }
    ],
    "count": 1,
    "filter": {"live": False},
    "truncated": False,
    "generated_at": "2026-12-06T16:37:09.867072+00:00",
}


def results(scan=FRESH_SCAN, attention=NO_ATTENTION, findings=None, unread=(),
            runs=None):
    """A full pull, with the named surfaces failed."""
    findings = NO_FINDINGS if findings is None else findings
    payloads = {
        "projects_invariants": scan,
        "projects_attention": attention,
        "audit_invariants": CLEAN_AUDIT,
        "audit_findings": findings,
        "queue_invariants": IDLE_QUEUE,
        "session_runs": NO_FAILED_RUNS if runs is None else runs,
    }
    return {
        name: (
            SurfaceResult(surface=name, error="ConnectError: refused")
            if name in unread
            else SurfaceResult(surface=name, payload=payloads[name])
        )
        for name in SURFACES
    }


class FakeAlert:
    """Enough of ``Alert`` for the dedup, the sweep and the refresh.

    ``message`` and ``agent`` arrived with ``SNAG-AGENT-009``: a held
    judgement now rewrites the standing row's sentence and its blob, so a
    stand-in without those two fields models a row this loop can no
    longer be handed.

    ``severity`` arrived with ``SNAG-ESTATE-010`` for the same reason and
    is **not** optional: the column is ``NOT NULL`` behind
    ``chk_alert_severity``, so a row with no rung is one the database
    cannot hold, and a stand-in permitting it would let a caller that
    forgot to pass one pass a test the database would refuse.  It
    defaults to the rung an ordinary judgement opens at, which is what
    every standing row in this file is.
    """

    def __init__(self, title, surface, resolved=False, message=None,
                 severity=DEFAULT_SEVERITY):
        self.id = uuid.uuid4()
        self.agent = "estate_judge"
        self.title = title
        self.message = message
        self.severity = severity
        self.details = {SURFACE_DETAIL_KEY: surface} if surface else {}
        self.resolved = resolved


@pytest.fixture
def agent():
    return EstateJudgeAgent()


def _session(open_alerts):
    """A session whose ``_open_alerts`` query returns ``open_alerts``.

    One ``execute`` answers two queries here — the open alerts and
    ``_attribution``'s newest ``unit_audits`` row — so the sweep half
    has to be answered with a state a **database** can produce.
    ``scalar_one_or_none`` returned a bare ``MagicMock`` until
    2026-08-29, which stood for a ``UnitAudit`` whose ``scanned_at``
    was a mock; that was invisible while ``PortAttribution.of()``
    dropped it, and the moment ``details`` began carrying the sweep's
    age unconditionally it reached ``json.dumps`` in ``refresh_alert``
    and raised.  ``None`` — *no sweep has ever run* — is a real state,
    is what these tests mean (none of them is about attribution), and
    is the one a fake cannot get wrong.
    """
    session = MagicMock()
    session.add = MagicMock()
    session.flush = AsyncMock()
    scalars = MagicMock()
    scalars.all.return_value = open_alerts
    select_result = MagicMock()
    select_result.scalars.return_value = scalars
    select_result.scalar_one_or_none.return_value = None
    session.execute = AsyncMock(return_value=select_result)
    return session


async def _run(agent, session, pull):
    """Drive ``_execute`` with a stubbed pull, bypassing HTTP."""
    import sysadmin.estate.agent as module

    async def fake_pull_all(http, base_url):
        return pull

    original = module.client.pull_all
    module.client.pull_all = fake_pull_all
    try:
        return await agent._execute(session)
    finally:
        module.client.pull_all = original


# ---------------------------------------------------------------------------
# 0. The audit's two surfaces are two surfaces
# ---------------------------------------------------------------------------


class TestTheAuditsTwoSurfaces:
    """``/api/audit/invariants`` and ``/api/audit/findings`` come from one
    check run and must still fail independently.

    Folding them into one surface id would have been the smaller change
    and is the bug: "did the audit complete" and "what did it find" are
    read over two HTTP calls, so one can answer while the other 500s. The
    sweep is scoped per surface, so sharing an id would let a successful
    read of the invariants close every port row raised off a findings
    payload nobody received — ``_resolve_recovered``'s "resolving on
    unknown announces a recovery nobody observed", one level down from
    where this package already applies it.
    """

    async def test_a_port_breach_is_raised_off_its_own_surface(self, agent):
        session = _session([])
        result = await _run(agent, session, results(findings=port_breach(8888)))

        assert result.alerts_raised == 1
        assert result.details["by_surface"]["audit_findings"] == 1
        assert result.details["by_surface"]["audit_invariants"] == 0

    async def test_a_port_row_survives_an_unread_findings_surface(self, agent):
        """The load-bearing one. ``audit_invariants`` answers, so the
        audit looks fine; the port row must not be swept on the strength
        of that."""
        open_row = FakeAlert("Estate port 8888 registry breach", "audit_findings")
        session = _session([open_row])

        result = await _run(agent, session, results(unread=("audit_findings",)))

        assert result.details["resolved"] == 0
        assert "audit_findings" in result.details["unread_surfaces"]

    async def test_a_cleared_port_breach_resolves_once(self, agent):
        open_row = FakeAlert("Estate port 8888 registry breach", "audit_findings")
        session = _session([open_row])

        result = await _run(agent, session, results())

        assert result.details["resolved"] == 1
        assert result.alerts_raised == 0

    async def test_a_standing_port_breach_is_neither_re_raised_nor_swept(self, agent):
        open_row = FakeAlert("Estate port 8888 registry breach", "audit_findings")
        session = _session([open_row])

        result = await _run(agent, session, results(findings=port_breach(8888)))

        assert result.alerts_raised == 0
        assert result.details["resolved"] == 0
        assert result.details["standing"] == 1

    async def test_a_breach_reclassified_transient_quietens_the_standing_row(
        self, agent, monkeypatch
    ):
        """``SNAG-ESTATE-010``, at the family it was filed against.

        The founding case exactly: a breach raised at ``warning`` before
        the sweep's attribution reached this family, judged ``info`` now
        because the port turns out to be held by an editor's dev server.
        Dedup skips the raise — correctly — and until 2026-08-28 skipped
        the reclassification with it, so the two live rows sat at
        ``warning`` for the life of a VS Code window and were restated at
        that rung by ``reminder_hours`` throughout.

        Note what is **not** asserted: no row is raised, none resolved,
        and the count of standing faults does not move.  A quietening
        that showed up in any of those would be the flip-flop
        ``monitor/collation.py`` refuses, wearing this fix's clothes.
        """
        monkeypatch.setattr(
            agent,
            "_attribution",
            AsyncMock(
                return_value=attribution_from_blob(
                    {"transient_ports": {"user:code-oss.scope": [8888]}},
                    "2026-08-28T09:00:00+00:00",
                )
            ),
        )
        open_row = FakeAlert("Estate port 8888 registry breach", "audit_findings")
        assert open_row.severity == DEFAULT_SEVERITY
        session = _session([open_row])

        result = await _run(agent, session, results(findings=port_breach(8888)))

        assert open_row.severity == TRANSIENT_HOLDER_SEVERITY
        assert open_row.details["holder"]["transient"] is True
        assert result.alerts_raised == 0
        assert result.details["resolved"] == 0
        assert result.details["standing"] == 1
        assert result.details["refreshed"] == 1

    async def test_an_ordinary_breach_leaves_the_standing_rung_alone(
        self, agent, monkeypatch
    ):
        """The witness, and it carries the previous test's whole verdict.

        A judge that had stopped computing the quiet rung at all, or an
        attribution that no longer reached this family, would leave the
        row at ``warning`` and look identical.  Same fixture, same
        ``_execute``, one variable moved: the port is not in the
        transient map.
        """
        monkeypatch.setattr(
            agent,
            "_attribution",
            AsyncMock(
                return_value=attribution_from_blob(
                    {"unit_ports": {"system:nginx.service": [8888]}},
                    "2026-08-28T09:00:00+00:00",
                )
            ),
        )
        open_row = FakeAlert("Estate port 8888 registry breach", "audit_findings")
        session = _session([open_row])

        await _run(agent, session, results(findings=port_breach(8888)))

        assert open_row.severity == DEFAULT_SEVERITY

    async def test_an_unread_invariants_surface_does_not_stop_the_findings(self, agent):
        """The other direction, and the reason this is not one surface
        with two payloads: a 500 on the invariants route must not cost
        the estate its port breaches."""
        session = _session([])
        result = await _run(
            agent,
            session,
            results(findings=port_breach(8888), unread=("audit_invariants",)),
        )

        assert result.alerts_raised == 1
        assert result.details["by_surface"]["audit_findings"] == 1
        assert "audit_invariants" not in result.details["by_surface"]


# ---------------------------------------------------------------------------
# 1. Dedup and the sweep, together
# ---------------------------------------------------------------------------


class TestNoFlipFlop:
    async def test_a_new_fault_is_raised(self, agent):
        session = _session([])
        result = await _run(agent, session, results(scan=STALE_SCAN))

        assert result.alerts_raised == 1
        assert result.details["standing"] == 1
        assert session.add.call_count == 1

    async def test_a_standing_fault_is_neither_re_raised_nor_resolved(self, agent):
        """The whole point.

        Run 2 sees the same fault with a row already open. It must raise
        nothing (that is the ``_check_thresholds`` pile-up: at hourly
        polling, 24 rows a day for one stale scan) **and** resolve
        nothing (that is the flip-flop, which would clear the tray's
        fingerprint and re-notify on the next run).
        """
        open_row = FakeAlert("Estate scan stale", "projects_invariants")
        session = _session([open_row])

        result = await _run(agent, session, results(scan=STALE_SCAN))

        assert result.alerts_raised == 0
        assert result.details["resolved"] == 0
        assert result.details["standing"] == 1
        assert session.add.call_count == 0

    async def test_a_cleared_fault_is_resolved_once(self, agent):
        open_row = FakeAlert("Estate scan stale", "projects_invariants")
        session = _session([open_row])

        result = await _run(agent, session, results(scan=FRESH_SCAN))

        assert result.details["resolved"] == 1
        assert result.alerts_raised == 0

    async def test_standing_is_reported_beside_raised(self, agent):
        """``raised`` is 0 on every run after the first, so a run
        reporting only ``raised`` reads as a clean estate. The collation
        family reports ``mismatched`` for the same reason."""
        session = _session([FakeAlert("Estate scan stale", "projects_invariants")])
        result = await _run(agent, session, results(scan=STALE_SCAN))

        assert result.details["raised"] == 0
        assert result.details["standing"] == 1


def nudges(severity, days=15, copies=1):
    """``copies`` of one idle nudge, in the shape 8400 serves."""
    return {
        "health": [],
        "nudges": [
            {
                "project_name": "venture-assistant",
                "next_action": "Label the five items.",
                "next_action_source": "handoff",
                "days": days,
                "threshold": 7,
                "severity": severity,
                "since": "2026-12-13T07:30:04+00:00",
                "scans": 690,
                "at_window_edge": False,
            }
        ]
        * copies,
    }


NUDGE_TITLE = "Project venture-assistant next action idle"


class TestANudgeRisesWithTheEstate:
    """The estate's second rung reaches a row opened at its first.

    Until 2026-12-28 the held branch refused every rise, so whether a
    project idle past 14 days was heard depended on when its row opened.
    ``tests/test_risen_nudge_live.py`` drives the same against the real
    unique index.
    """

    async def test_a_rise_replaces_the_quiet_row_with_a_loud_one(self, agent):
        row = FakeAlert(NUDGE_TITLE, "projects_attention", severity="info")
        session = _session([row])

        result = await _run(agent, session, results(attention=nudges("warning")))

        (added,) = [c.args[0] for c in session.add.call_args_list]
        assert (added.title, added.severity) == (NUDGE_TITLE, "warning")
        assert result.alerts_raised == 1
        assert result.details["escalated"] == 1
        assert result.details["resolved"] == 0, "nothing recovered"
        assert row.severity == "info", "the quiet row keeps its rung as history"

    async def test_the_next_run_holds_the_loud_row(self, agent):
        """One toast for the rise, not one an hour."""
        row = FakeAlert(NUDGE_TITLE, "projects_attention", severity="warning")
        session = _session([row])

        result = await _run(agent, session, results(attention=nudges("warning", 16)))

        assert result.alerts_raised == 0
        assert result.details["escalated"] == 0
        assert result.details["refreshed"] == 1
        assert "16 days" in row.message

    async def test_an_unmoved_quiet_nudge_is_held(self, agent):
        row = FakeAlert(NUDGE_TITLE, "projects_attention", severity="info")

        result = await _run(
            agent, _session([row]), results(attention=nudges("info", 9))
        )

        assert result.alerts_raised == 0
        assert result.details["escalated"] == 0

    async def test_one_title_judged_twice_rises_once(self, agent):
        row = FakeAlert(NUDGE_TITLE, "projects_attention", severity="info")
        session = _session([row])

        result = await _run(
            agent, session, results(attention=nudges("warning", copies=2))
        )

        assert session.add.call_count == 1
        assert result.details["escalated"] == 1

    async def test_a_port_row_does_not_rise(self, agent):
        """Its quiet rung comes from a stale sweep and can wobble, so a
        rise there would toast each time a dev server restarted."""
        row = FakeAlert(
            "Estate port 8888 registry breach", "audit_findings", severity="info"
        )

        result = await _run(
            agent, _session([row]), results(findings=port_breach(8888))
        )

        assert result.alerts_raised == 0
        assert row.severity == "info"


# ---------------------------------------------------------------------------
# 2. A partial pull
# ---------------------------------------------------------------------------


class TestUnknownIsNotGoodNews:
    async def test_an_unread_surfaces_rows_are_not_resolved(self, agent):
        """attention 500s while the other three answer. Its open rows
        must survive: nothing observed them clearing."""
        open_row = FakeAlert("Project imbabots health breach", "projects_attention")
        session = _session([open_row])

        result = await _run(agent, session, results(unread={"projects_attention"}))

        assert result.details["resolved"] == 0
        assert "projects_attention" in result.details["unread_surfaces"]

    async def test_a_read_surfaces_rows_are_still_resolved(self, agent):
        """The other half: a partial pull must not stop the surfaces
        that *did* answer from being judged and swept."""
        stale_scan_row = FakeAlert("Estate scan stale", "projects_invariants")
        attention_row = FakeAlert("Project a health breach", "projects_attention")
        session = _session([stale_scan_row, attention_row])

        result = await _run(agent, session, results(unread={"projects_attention"}))

        assert result.details["resolved"] == 1

    @pytest.mark.box
    async def test_nothing_reachable_means_nothing_written(self, agent):
        """8400 down. No judgements, no raises, and — the important
        half — no resolves. Every open row survives.

        ``hook_wiring`` is read whatever 8400 is doing, which is the
        point of it being a local read and not a sixth pull: the estate
        being down is exactly when a broken ``settings.json`` would
        otherwise go unwatched. It reports read-and-clean here because
        this box's real file parses, so it contributes no judgement and
        the assertions about writing are unaffected."""
        session = _session(
            [
                FakeAlert("Estate scan stale", "projects_invariants"),
                FakeAlert("Estate audit stale", "audit_invariants"),
            ]
        )

        result = await _run(agent, session, results(unread=set(SURFACES)))

        assert result.alerts_raised == 0
        assert result.details["resolved"] == 0
        assert result.details["standing"] == 0
        assert result.details["surfaces_read"] == ["hook_wiring"]
        # The derived surface is dark too, because one of its halves is.
        assert set(result.details["unread_surfaces"]) == set(SURFACES) | {
            hook_wiring.AGREEMENT_SURFACE
        }

    async def test_an_unreachable_estate_raises_no_alert_of_its_own(self, agent):
        """``estate-manager-api`` is an ``http`` entry in services.yaml,
        polled every 300 s, and both estate timers sit beside it. A
        second owner of that lifecycle closes a row while the first
        still holds it true."""
        session = _session([])

        result = await _run(agent, session, results(unread=set(SURFACES)))

        assert session.add.call_count == 0
        assert result.alerts_raised == 0

    @pytest.mark.box
    async def test_unread_surfaces_are_named_not_counted(self, agent):
        """Which surface is dark decides whether it matters — the rule
        ``journal.py`` records for ``truncated_sources``."""
        session = _session([])
        result = await _run(agent, session, results(unread={"queue_invariants"}))

        assert list(result.details["unread_surfaces"]) == ["queue_invariants"]


# ---------------------------------------------------------------------------
# 3. The surface key
# ---------------------------------------------------------------------------


class TestTheSurfaceKey:
    async def test_every_raised_row_carries_its_surface(self, agent):
        session = _session([])
        await _run(agent, session, results(scan=STALE_SCAN))

        alert = session.add.call_args[0][0]
        assert alert.details[SURFACE_DETAIL_KEY] == "projects_invariants"

    async def test_a_row_with_no_surface_key_is_never_swept(self, agent):
        """Left open rather than resolved: a stale row is a visible
        fault, a false recovery is an invisible one. Not a live case —
        every row this agent writes carries the key — but the branch is
        the guard against a future edit."""
        session = _session([FakeAlert("Estate scan stale", surface=None)])

        result = await _run(agent, session, results(scan=FRESH_SCAN))

        assert result.details["resolved"] == 0


# ---------------------------------------------------------------------------
# The transaction, and where the HTTP happens
# ---------------------------------------------------------------------------


class TestTheHttpIsOutsideTheTransaction:
    async def test_nothing_touches_the_session_before_the_pull(self, agent):
        """Session 41 gives ``_execute`` a session that has never been
        flushed, so its transaction opens at the first statement. Four
        HTTP round trips against a hung 8400 inside an open transaction
        is SNAG-AGENT-003 again on a host that sets
        ``idle_in_transaction_session_timeout=1min`` — the rule
        ``files/review.py`` learned for inference calls."""
        import sysadmin.estate.agent as module

        session = _session([])
        seen: list[int] = []

        async def watching_pull(http, base_url):
            seen.append(session.execute.call_count + session.add.call_count)
            return results()

        original = module.client.pull_all
        module.client.pull_all = watching_pull
        try:
            await agent._execute(session)
        finally:
            module.client.pull_all = original

        assert seen == [0]


# ---------------------------------------------------------------------------
# 5. One row per title per run
# ---------------------------------------------------------------------------


class TestOneRowPerTitlePerRun:
    """``open_titles`` is a set that the raise loop updates as it goes.

    ``judged`` may legitimately hold two entries with one title, and the
    module that produces them says so: ``judge_audit_findings`` rule 4
    keeps the finding's ``code`` out of the title on purpose, so two
    ``breach`` codes for one port are two findings and one row. Reading
    ``open_titles`` once and never updating it inserted both, then
    deduplicated from the second run onwards — bounded rather than a
    pile-up, and still two unresolved rows for one fault, which is the
    legibility half of ``SNAG-AGENT-006``.

    **The population was called unreachable until 2026-09-13 and the
    reason given for it was wrong** (``SNAG-DOCS-029``). It read
    *"unreachable on today's estate, where ``unclaimed_listener`` is the
    only ports breach"*. There are two breach codes since estate ADR-0166
    added ``claimed_by_an_unregistered_tree``, and they cannot share a
    port — one is filed only for a port no registry row claims, the other
    only for a port some row does — so *that* fork stays closed for a
    structural reason rather than a countable one. What is open is a
    path nobody had named: their loop runs **per claim row**, not per
    port, so one port carrying two registry rows whose holder works out
    of an unregistered tree files that breach twice, with one subject.
    Read off their ``audit/checks/ports.py`` on 2026-09-13; whether it
    has ever fired is their history and is not re-taken here.

    Pinned because the *fix* is invisible either way: a run that raises
    twice looks exactly like a run that raises once until somebody
    counts the rows.
    """

    async def test_two_findings_for_one_port_raise_one_row(self, agent):
        payload = port_breach(8888)
        second = {**payload["findings"][0], "fingerprint": "ports:port 8888:contended"}
        payload = {"findings": [payload["findings"][0], second]}

        session = _session([])
        result = await _run(agent, session, results(findings=payload))

        assert result.details["standing"] == 2
        assert result.alerts_raised == 1
        assert session.add.call_count == 1

    async def test_two_distinct_ports_still_raise_two_rows(self, agent):
        """The guard must not collapse what the family exists to name —
        rule 1's one-row-per-port, which a title-keyed set could break in
        the other direction."""
        payload = {
            "findings": [
                port_breach(8888)["findings"][0],
                port_breach(8889)["findings"][0],
            ]
        }
        session = _session([])
        result = await _run(agent, session, results(findings=payload))

        assert result.alerts_raised == 2
        assert session.add.call_count == 2


# ---------------------------------------------------------------------------
# 5. The sixth surface is read, not pulled
# ---------------------------------------------------------------------------


class TestTheLocalSurfaceIsASurface:
    """``hook_wiring`` is merged into the same result map as the five
    pulls, and that is the whole design: ``read``, ``unread``, ``_judge``,
    the sweep and ``by_surface`` all reach it with no branch of its own.

    ``docs/adr/0008-the-file-half-of-the-wiring-check.md`` §4. A special
    case would have had to restate every one of those rules, and the
    first of them a session forgot would be the one that mattered.
    """

    @staticmethod
    def _reading(monkeypatch, result):
        import sysadmin.estate.agent as module

        monkeypatch.setattr(module.hook_wiring, "read_settings", lambda: result)

    async def test_a_broken_settings_file_raises_a_row(self, agent, monkeypatch):
        self._reading(
            monkeypatch,
            SurfaceResult(
                surface="hook_wiring",
                payload={
                    # The box's own path, so the fixture audit agrees and
                    # the derived `settings_path` surface stays quiet.
                    **hook_wiring._where(hook_wiring.SETTINGS_PATH.expanduser()),
                    "kind": "unparseable",
                    "fault": "boom",
                },
            ),
        )
        session = _session([])

        result = await _run(agent, session, results())

        assert result.alerts_raised == 1
        assert session.add.call_count == 1
        row = session.add.call_args[0][0]
        assert row.details[SURFACE_DETAIL_KEY] == "hook_wiring"
        assert row.severity == DEFAULT_SEVERITY

    async def test_a_file_it_could_not_read_sweeps_nothing(self, agent, monkeypatch):
        """The half that matters. An unread surface must not resolve its
        own standing row — resolving on unknown announces a recovery
        nobody observed — and the local read gets that for free by being
        a surface rather than a call."""
        from sysadmin.estate.judgements import WIRING_FILE_TITLE

        self._reading(
            monkeypatch,
            SurfaceResult(surface="hook_wiring", error="PermissionError: denied"),
        )
        session = _session([FakeAlert(WIRING_FILE_TITLE, "hook_wiring")])

        result = await _run(agent, session, results())

        assert result.details["resolved"] == 0
        assert "hook_wiring" not in result.details["surfaces_read"]
        assert "hook_wiring" in result.details["unread_surfaces"]

    async def test_a_clean_read_resolves_a_standing_row(self, agent, monkeypatch):
        """And the other direction, or the family could only ever
        accumulate: the file parsing again *is* the recovery, and it is
        the only moment that fact exists."""
        from sysadmin.estate.judgements import WIRING_FILE_TITLE

        self._reading(
            monkeypatch,
            SurfaceResult(
                surface="hook_wiring",
                payload={
                    **hook_wiring._where(hook_wiring.SETTINGS_PATH.expanduser()),
                    "kind": None,
                    "fault": None,
                },
            ),
        )
        session = _session([FakeAlert(WIRING_FILE_TITLE, "hook_wiring")])

        result = await _run(agent, session, results())

        assert result.details["resolved"] == 1
        assert result.alerts_raised == 0


# ---------------------------------------------------------------------------
# The derived surface (SNAG-CFG-007)
# ---------------------------------------------------------------------------


class TestTheDerivedSurfaceNeedsBothHalves:
    """``settings_path`` rests on two reads, so its row is raised and
    swept only on a run that read both **and** found the estate saying
    which file it read. Tagged with either half alone, a run in which the
    other half was dark would sweep a standing disagreement on nothing.
    """

    @staticmethod
    def _audit_reading(path):
        """``CLEAN_AUDIT`` with the wiring summary naming ``path``."""
        last = CLEAN_AUDIT["last_audit"]
        return {
            **CLEAN_AUDIT,
            "last_audit": {
                **last,
                "checks": {"wiring": {**last["checks"]["wiring"],
                                      "inputs": {"settings_file": {"path": path}}}},
            },
        }

    @staticmethod
    def _with_audit(payload):
        pull = results()
        pull["audit_invariants"] = SurfaceResult(
            surface="audit_invariants", payload=payload
        )
        return pull

    def _standing(self):
        from sysadmin.estate.judgements import SETTINGS_PATH_TITLE

        return FakeAlert(SETTINGS_PATH_TITLE, hook_wiring.AGREEMENT_SURFACE)

    @pytest.mark.box
    async def test_the_default_pull_agrees_and_raises_nothing(self, agent):
        session = _session([])

        result = await _run(agent, session, results())

        assert hook_wiring.AGREEMENT_SURFACE in result.details["surfaces_read"]
        assert result.alerts_raised == 0

    @pytest.mark.box
    async def test_a_different_file_raises_one_row_on_the_derived_surface(self, agent):
        from sysadmin.estate.judgements import SETTINGS_PATH_TITLE

        session = _session([])
        pull = self._with_audit(self._audit_reading("/elsewhere/settings.json"))

        result = await _run(agent, session, pull)

        assert result.alerts_raised == 1
        row = session.add.call_args[0][0]
        assert row.title == SETTINGS_PATH_TITLE
        assert row.details[SURFACE_DETAIL_KEY] == hook_wiring.AGREEMENT_SURFACE

    @pytest.mark.box
    async def test_agreement_again_resolves_the_standing_row(self, agent):
        session = _session([self._standing()])

        result = await _run(agent, session, results())

        assert result.details["resolved"] == 1

    async def test_a_dark_estate_leaves_the_standing_row(self, agent):
        session = _session([self._standing()])

        result = await _run(agent, session, results(unread={"audit_invariants"}))

        assert result.details["resolved"] == 0
        assert hook_wiring.AGREEMENT_SURFACE in result.details["unread_surfaces"]

    @pytest.mark.box
    async def test_a_summary_that_stops_publishing_the_path_leaves_the_row(self, agent):
        """The rollback case — rule 2 of ``compare_settings_paths``. The
        audit was read, so every other ``audit_invariants`` rule runs; the
        comparison was not possible, so its row is neither swept nor
        re-raised."""
        session = _session([self._standing()])
        pull = self._with_audit({**CLEAN_AUDIT, "last_audit": {
            **CLEAN_AUDIT["last_audit"], "checks": {}}})

        result = await _run(agent, session, pull)

        assert result.details["resolved"] == 0
        assert "audit_invariants" in result.details["surfaces_read"]
        assert result.details["unread_surfaces"][hook_wiring.AGREEMENT_SURFACE].endswith(
            "publishes no checks.wiring"
        )

    @pytest.mark.parametrize("standing", [False, True])
    async def test_a_re_link_since_the_audit_neither_raises_nor_resolves(
        self, agent, monkeypatch, standing
    ):
        """``SNAG-CFG-009``: one declared path, two targets."""
        import sysadmin.estate.agent as module

        monkeypatch.setattr(
            module.hook_wiring,
            "read_settings",
            lambda: SurfaceResult(
                surface="hook_wiring",
                payload={"path": "/home/u/.claude/settings.json",
                         "resolves_to": "/home/u/dotfiles/settings.json",
                         "kind": None, "fault": None},
            ),
        )
        session = _session([self._standing()] if standing else [])
        pull = self._with_audit(self._audit_reading("/home/u/.claude/settings.json"))

        result = await _run(agent, session, pull)

        assert result.alerts_raised == 0
        assert result.details["resolved"] == 0
        assert result.details["unread_surfaces"][
            hook_wiring.AGREEMENT_SURFACE
        ].startswith(hook_wiring.RELINKED)

    async def test_an_unread_local_file_leaves_the_row(self, agent, monkeypatch):
        import sysadmin.estate.agent as module

        monkeypatch.setattr(
            module.hook_wiring,
            "read_settings",
            lambda: SurfaceResult(surface="hook_wiring", error="PermissionError: denied"),
        )
        session = _session([self._standing()])

        result = await _run(agent, session, results())

        assert result.details["resolved"] == 0
        assert hook_wiring.AGREEMENT_SURFACE in result.details["unread_surfaces"]


# ---------------------------------------------------------------------------
# Phone item 4: a scheduled session's outcome, held for a window
# ---------------------------------------------------------------------------


class TestAScheduledSessionPagesOncePerRun:
    """``judge_session_runs`` rule 1 met through the agent's lifecycle:
    raised at the first poll, held (never raised again) while the run is
    inside the window, swept on the first poll after it leaves, and left
    alone while the route is dark."""

    RUN_ID = "40831bb3-c087-4017-81c0-5d2ba29d0b39"
    TITLE = "Scheduled session failed: home-manager (40831bb3)"

    def _runs(self, generated_at="2026-12-06T17:00:00+00:00"):
        return {
            **NO_FAILED_RUNS,
            "runs": [
                *NO_FAILED_RUNS["runs"],
                {
                    "id": self.RUN_ID,
                    "kind": "coding",
                    "repo": "home-manager",
                    "started_at": "2026-12-06T16:01:22+00:00",
                    "ended_at": "2026-12-06T16:21:22+00:00",
                    "outcome": "failed",
                    "reason": "work not landed",
                },
            ],
            "generated_at": generated_at,
        }

    def _standing(self):
        return FakeAlert(self.TITLE, "session_runs", severity="critical")

    async def test_the_first_poll_raises_one_critical_marked_for_the_phone(self, agent):
        session = _session([])

        result = await _run(agent, session, results(runs=self._runs()))

        assert result.alerts_raised == 1
        row = session.add.call_args[0][0]
        assert row.title == self.TITLE
        assert row.severity == "critical"
        assert row.details["alert_kind"] == "scheduled-session"
        assert row.details["run_id"] == self.RUN_ID

    async def test_the_next_poll_holds_it_and_raises_nothing(self, agent):
        session = _session([self._standing()])

        result = await _run(agent, session, results(runs=self._runs()))

        assert result.alerts_raised == 0
        assert result.details["resolved"] == 0
        session.add.assert_not_called()

    async def test_the_first_poll_after_the_window_sweeps_it(self, agent):
        session = _session([self._standing()])
        a_day_on = self._runs(generated_at="2026-12-07T16:30:00+00:00")

        result = await _run(agent, session, results(runs=a_day_on))

        assert result.details["resolved"] == 1
        assert result.alerts_raised == 0

    async def test_a_dark_route_leaves_it_standing(self, agent):
        session = _session([self._standing()])

        result = await _run(agent, session, results(unread=("session_runs",)))

        assert result.details["resolved"] == 0
        assert "session_runs" in result.details["unread_surfaces"]

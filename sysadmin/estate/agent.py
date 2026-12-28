"""The estate judge — reads the estate's published surfaces, decides.

The estate manager publishes and never acts (its ADR-0003, ADR-0004 §6):
it files audit findings rather than raising alerts, and it never grades
its own scan.  This agent is the other half of that arrangement and the
piece the Session 4 cutover deliberately left behind — until it ran, the
estate computed idle nudges every night into a surface nothing read, and
the tray showed nothing.

**Dedup and a set-based resolve, together, and that pairing is the whole
design.**  :mod:`sysadmin.monitor.collation` records that the two are
mutually exclusive, and they are — *there*.  That sweep excludes the
titles the run **raised**, so a deduplicating family (which raises
nothing on the second run) has its still-true row resolved, then
re-raised, then resolved: a flip-flop that clears the tray's
``{severity}:{title}`` fingerprint on every turn and notifies again.

The exclusion set here is the titles the run **judged**, which is not
the same set: dedup suppresses the raise, never the judgement.  A fault
that persists is in ``current`` on every run, so it is never swept, and
a fault that clears leaves ``current`` exactly once and is resolved
exactly once.  That is only available to an agent that owns every row it
sweeps — ``_resolve_recovered`` scopes on ``Alert.agent == self.name``,
so ``agent='estate_judge'`` rows are unreachable from the sysadmin
agent's sweep by construction, and this one reaches nothing else.

**The sweep is scoped to the surfaces this run actually read**, which is
the rule that stops a partial pull announcing false recoveries.  Five
independent surfaces are served by one process, so a 500 from
``/api/projects/attention`` while the other three answer is a real
state; sweeping globally would then resolve every open health breach and
idle nudge on the strength of a payload nobody received.  That is
``_resolve_recovered``'s ``error``-is-not-``skipped`` rule — "the state
is unknown and resolving on unknown announces a recovery nobody
observed" — applied per surface instead of per service.

**Unreachability is not this agent's alert.**  ``estate-manager-api`` is
an ``http`` entry in ``services.yaml``, polled every 300 s, and both
estate timers sit beside it as ``kind: timer``.  A second owner of that
lifecycle closes a row while the first still holds it true, which is the
defect this repository has now found at three different scales.  So 8400
being down costs a log line and ``details['unread_surfaces']``, and
nothing else.

**This agent invents no rung of its own, and Session 53 settled why
rather than leaving it deliberate-but-unexamined** (SNAG-ESTATE-003).
Session 39's argument — a warning that fires once is indistinguishable
from one that got fixed — does apply to these families, and
:mod:`sysadmin.core.escalation` is sitting in ``core`` ready to be
reused.  Two reasons stood against wiring it: the loud rung is
``critical``, which breaks DND by configuration and is reserved for
faults on this box rather than for the estate being a day behind on a
scan; and the family most in need of escalation already arrives
pre-escalated from the producer — an idle nudge carries the estate's own
rung (``info`` at 7 days, ``warning`` at 14), which this agent takes
verbatim.

**It does deliver the producer's, since 2026-12-28** (Session 572).
Taking the rung verbatim was true only of the run that opened the row:
the held branch passes the new one to ``refresh_alert``, which refuses
every rise.  So a nudge first seen at 7 days stayed ``info`` for good,
and one first seen after 14 spoke.  Measured: 13 of the 35 rows opened at
``info`` stood past the loud mark unsaid.  A rise on
:data:`RISING_SURFACES` now resolves the quiet row and raises the loud
one, :mod:`sysadmin.core.escalation`'s rule 1.

Both still hold, and the snag's proposed alternative — *a third,
repeat-without-*``critical`` *rung here in* ``core`` — was **measured and
refuted**.  The tray fingerprints on ``"{severity}:{title}"`` and only
closes an episode when that pair is absent from a poll, which a
resolve-and-re-raise inside one agent run never produces: a repeat that
keeps both constant is silent whatever this agent writes.  So there is
nothing for a third rung to be *heard* by, and restating a standing
fault is a notification decision rather than a lifecycle one.  It lives
in ``sysadmin_tray/notifications.py`` as ``reminder_hours``, which
covers every deduplicating family at once instead of this one.  **Do not
re-derive the rung** — the ladder here stays two-runged on purpose.

**One family is outside the ladder, by ruling rather than by rung.**
Phone item 4, a scheduled session that failed, hung or ran out of usage
(``session_runs``, estate ADR-0264 §8.4), is raised ``critical`` from
its first poll, because the owner ruled it a push to the phone and the
phone hears only ``critical``.  It is not a third rung: nothing here
climbs to it.  ``judgements.judge_session_runs`` holds the reasoning.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime
from typing import Any

import httpx
from sqlalchemy import select, update

from sysadmin.core.agent import AgentResult, BaseAgent
from sysadmin.core.async_http import LoopBoundClient
from sysadmin.core.config import EstateJudgeConfig, get_config
from sysadmin.core.escalation import Step, step_for
from sysadmin.core.models.alert import Alert, unresolved
from sysadmin.estate import client, hook_wiring, judgements
from sysadmin.units.models import UnitAudit
from sysadmin.units.ports import PortAttribution, attribution_from_blob

logger = logging.getLogger(__name__)

#: ``details`` key naming the surface an alert came from.
#:
#: The sweep finds a row's surface here rather than by matching its title
#: against :data:`~sysadmin.estate.judgements.SURFACE_TITLE_PATTERNS`,
#: for the reason :mod:`sysadmin.monitor.collation` gives about
#: ``COLLATION_DETAIL_KEY``: a title is a sentence for a human, and
#: splitting one to recover a value is a parser nobody remembers writing.
#: The patterns survive as the documented partition and as what the test
#: asserts, not as runtime machinery.
SURFACE_DETAIL_KEY = "estate_surface"

#: Surfaces on which a standing row may rise to a louder rung.
#:
#: ``projects_attention`` alone, because a nudge's rung is the estate's
#: and climbs with the days its action has stood: it falls only when the
#: action changes, which closes the row.  ``audit_findings`` is left out
#: on purpose.  Its quiet rung comes from a port sweep up to six hours old
#: (``SNAG-ESTATE-009``), so a dev server restarted between sweeps can
#: read ``info``, ``warning``, ``info``, and each rise would toast.
RISING_SURFACES = frozenset({"projects_attention"})


class EstateJudgeAgent(BaseAgent):
    """Judges the estate's six published surfaces, and reads two more.

    Six are pulled from 8400 and judged (``ADR-0005``'s swap: the estate
    publishes and never acts; this repository judges and never scans);
    the sixth, ``session_runs``, joined on 2026-12-06.  Of the other two,
    ``settings_path`` is derived from two reads, and ``hook_wiring`` is a
    **local read** — see
    :mod:`sysadmin.estate.hook_wiring` and
    ``docs/adr/0008-the-file-half-of-the-wiring-check.md`` for why one
    half of one estate check moved to this side of the seam on
    2026-09-08, and why the other half deliberately did not.  It is a
    surface rather than a special case precisely so that every rule this
    agent already has — raise, refresh, sweep-only-what-was-read —
    applies to it without being restated.
    """

    def __init__(self) -> None:
        self._http = LoopBoundClient(lambda: httpx.AsyncClient(timeout=10.0))

    @property
    def name(self) -> str:
        return "estate_judge"

    async def _execute(self, session) -> AgentResult:
        """Pull, judge, raise what is new, resolve what has gone.

        **The pull happens before the session is touched**, and the
        ordering is load-bearing rather than tidy.  Session 41 changed
        ``BaseAgent.run`` so ``_execute`` receives a session that has
        never been flushed: its transaction opens at the first statement,
        not before.  Four HTTP round trips against a hung 8400 would
        otherwise sit inside an open transaction on a host that sets
        ``idle_in_transaction_session_timeout=1min`` — the rule
        ``files/review.py`` learned for inference calls (SNAG-AGENT-003),
        which is the same rule and a different remote.
        """
        config = get_config().agents.estate_judge

        # --- 1. Pull, outside any transaction ---------------------------
        async with self._http.scoped():
            async with self._http.borrow() as http:
                results = await client.pull_all(http, config.base_url)

        # The sixth surface, read from disk rather than pulled. It is
        # merged into the same map so that `read`, `unread`, `_judge`,
        # `_resolve_gone` and `by_surface` all reach it with no branch of
        # its own — the reason `read_settings` returns a `SurfaceResult`
        # at all. In a thread because it is blocking I/O, and here rather
        # than lower down because this whole step is deliberately outside
        # the transaction: a slow filesystem must not open one either.
        results[hook_wiring.SURFACE] = await asyncio.to_thread(
            hook_wiring.read_settings
        )
        # A seventh, derived from two of the six (SNAG-CFG-007): whether
        # the estate's wiring check and the read above opened one file.
        # Merged into the same map for the local read's reason, and read
        # only when both halves were — so a run in which 8400 is dark
        # neither raises nor sweeps a disagreement.
        results[hook_wiring.AGREEMENT_SURFACE] = hook_wiring.compare_settings_paths(
            results.get("audit_invariants"), results[hook_wiring.SURFACE]
        )

        read = {name for name, r in results.items() if r.read}
        unread = {name: r.error for name, r in results.items() if not r.read}
        if unread:
            logger.warning(
                "estate_surfaces_unread",
                extra={"agent": self.name, "surfaces": sorted(unread)},
            )

        # --- 2. Judge, purely -------------------------------------------
        judged = self._judge(results, config, await self._attribution(session))
        current = {j.title for j in judged}

        # --- 3. Raise and resolve, in one transaction -------------------
        open_alerts = await self._open_alerts(session)
        # Keyed rather than reduced to a set of titles: a held judgement
        # has to reach the row it was held by, so that its recomputed
        # sentence can replace the one standing (SNAG-AGENT-009). The
        # read already returns the rows, so the map costs nothing the set
        # did not.
        standing = {a.title: a for a in open_alerts}
        open_titles = set(standing)

        raised = refreshed = escalated = 0
        for judgement in judged:
            # Built once, above the branch: a raise and a refresh handed
            # the same judgement must put the same blob in the row, or
            # its contents would depend on which path happened to write
            # it.
            details = {
                **judgement.details,
                SURFACE_DETAIL_KEY: judgement.surface,
            }
            if judgement.title in open_titles:
                # Suppress the raise; never suppress the correction.
                # **18 of the 21 judgement templates in
                # :mod:`sysadmin.estate.judgements` interpolate a
                # quantity that moves while the fault stands** — an age
                # in hours, a health score, a nudge's streak in days, a
                # queue depth — so this family is the second-largest
                # held population on this box (131 across 77 of 240
                # runs) and almost all of it is stale-prone. A row
                # raised at "idle 8 days" reads "idle 8 days" a
                # fortnight later.
                #
                # `standing` may not hold the title: a judgement made
                # twice in one run (`judge_audit_findings` rule 4 keeps
                # a finding's `code` out of the title deliberately) adds
                # to `open_titles` below and not to the map, so the
                # first judgement's message stands and the second is
                # merely suppressed — which is the same rule
                # `SysAdminAgent._raise_judged` states for two
                # identically-named GPUs, and for its reason.
                held = standing.get(judgement.title)
                if held is None or not self._rises(judgement, held):
                    if held is not None and self.refresh_alert(
                        held,
                        message=judgement.message,
                        details=details,
                        severity=judgement.severity,
                    ):
                        refreshed += 1
                    continue
                # Fall through to the raise: the tray has suppressed the
                # quiet row's fingerprint, so only a new row is heard.
                # Taken out of `standing` so a second judgement of this
                # title in the same run is suppressed, not raised again.
                await self._resolve_quiet_row(session, held)
                del standing[judgement.title]
                escalated += 1
            await self.raise_alert(
                session,
                severity=judgement.severity,
                title=judgement.title,
                message=judgement.message,
                details=details,
            )
            # A title is taken the moment it is raised, not on the next
            # run. `judged` may legitimately hold two entries with one
            # title — two `ports` breach codes for one port would be two
            # findings and, by `judge_audit_findings` rule 4, one row —
            # and without this the run inserts both, then deduplicates
            # from the second run onwards. Bounded rather than a
            # pile-up, and still two unresolved rows for one fault: the
            # legibility half of SNAG-AGENT-006, arriving here through a
            # set that was read once and never updated.
            open_titles.add(judgement.title)
            raised += 1

        resolved = await self._resolve_gone(session, open_alerts, current, read)

        per_surface = {
            surface: sum(1 for j in judged if j.surface == surface) for surface in read
        }
        return AgentResult(
            findings_count=len(judged),
            alerts_raised=raised,
            details={
                # `standing` is the number that matters on every run after
                # the first, exactly as `mismatched` is for the collation
                # family: `raised` goes to 0 while the fault persists, and
                # a run reporting only `raised` reads as a clean estate.
                "standing": len(judged),
                "raised": raised,
                # How many standing rows had their sentence rewritten
                # because the quantity in it had moved (SNAG-AGENT-009).
                # Beside `raised` and never summed into it: no row was
                # written, and `alerts_raised` counts rows.
                "refreshed": refreshed,
                # How many of `raised` replaced a quieter row. Counted
                # inside it, because a row was written, and never in
                # `resolved`, because nothing recovered.
                "escalated": escalated,
                "resolved": resolved,
                "by_surface": per_surface,
                "surfaces_read": sorted(read),
                # Named, not counted — which surface is dark decides
                # whether it matters, the rule `truncated_sources` records.
                "unread_surfaces": unread,
            },
        )

    def _judge(
        self,
        results: dict[str, client.SurfaceResult],
        config: EstateJudgeConfig,
        attribution: Any = None,
    ) -> list[judgements.Judgement]:
        """Every surface that answered, through its own rules.

        A surface that was not read contributes nothing — not an empty
        list of judgements, which would be indistinguishable from "read
        and nothing wrong" once the two are concatenated.  The difference
        is preserved by ``read``, which the resolve consults and this
        does not.
        """
        out: list[judgements.Judgement] = []
        payloads = {
            name: result.payload
            for name, result in results.items()
            if result.read and result.payload is not None
        }

        if (payload := payloads.get("projects_invariants")) is not None:
            out += judgements.judge_projects_invariants(
                payload, config.scan_max_age_hours
            )
        if (payload := payloads.get("projects_attention")) is not None:
            out += judgements.judge_attention(payload, config.attention_max_rows)
        if (payload := payloads.get("audit_invariants")) is not None:
            out += judgements.judge_audit_invariants(
                payload, config.audit_max_age_hours
            )
        if (payload := payloads.get("audit_findings")) is not None:
            # Two families off one payload, because it is one HTTP call
            # and therefore one surface: they are read together, swept
            # together, and a partial read darkens both honestly. Adding
            # a sixth surface for the second family would claim two
            # independent reads where there is one.
            out += judgements.judge_audit_findings(
                payload, config.port_breach_max_rows, attribution
            )
            out += judgements.judge_audit_wiring(payload)
        if (payload := payloads.get(hook_wiring.SURFACE)) is not None:
            # The file-level half of the estate's wiring check, off a
            # local read. Judged apart from `audit_findings` because it
            # is a genuinely separate observation that fails for its own
            # reasons — which is the condition `ADR-0006` §7 gave for
            # refusing a sixth surface, met from the other direction once
            # the input stopped arriving over HTTP.
            out += judgements.judge_hook_wiring(payload)
        if (payload := payloads.get(hook_wiring.AGREEMENT_SURFACE)) is not None:
            out += judgements.judge_settings_path(payload)
        if (payload := payloads.get("queue_invariants")) is not None:
            out += judgements.judge_queue_invariants(
                payload, config.queue_max_depth, config.queue_max_wait_seconds
            )
        if (payload := payloads.get("session_runs")) is not None:
            # Phone item 4, the one family here that raises `critical`
            # (the owner's ruling; `judge_session_runs` rule 4).
            out += judgements.judge_session_runs(
                payload, config.session_run_window_hours
            )
        return out

    async def _attribution(self, session) -> PortAttribution:
        """Who held each port, from the newest stored unit sweep.

        **A read across a domain boundary, and it is deliberate.**  The
        alternative is running ``ss`` here, which would give two answers
        to one question at two different moments — this agent polls
        hourly and the sweep runs every six hours — with neither surface
        saying which one it used.  So the sweep owns the observation and
        this reads it, carrying ``observed_at`` so the age is visible
        rather than assumed.

        Failure is silent by design: an unreadable or absent sweep costs
        the ``details['holder']`` annotation and nothing else.  This
        family judged ports before Session 26c and must keep judging
        them if the sweep has never run — the enrichment is not allowed
        to become a dependency of the alert.
        """
        audit = (
            await session.execute(
                select(UnitAudit).order_by(UnitAudit.scanned_at.desc()).limit(1)
            )
        ).scalar_one_or_none()
        if audit is None:
            return PortAttribution()
        block = (audit.findings or {}).get("ports")
        return attribution_from_blob(
            block if isinstance(block, dict) else None,
            audit.scanned_at.isoformat() if audit.scanned_at else None,
        )

    async def _open_alerts(self, session) -> list[Alert]:
        """This agent's unresolved rows.

        Bounded by construction, which is the property SNAG-AGENT-005
        found missing the hard way: the log aggregator's equivalent
        loaded 593,814 ORM objects on its first live run, the fix falling
        over on the backlog it existed to end.  This family deduplicates
        from its first run, so the row count is the number of distinct
        faults — a handful for the fixed-title families, one per breached
        or idle project for ``attention``, and never one per poll.
        """
        result = await session.execute(
            select(Alert).where(
                Alert.agent == self.name,
                unresolved(),
            )
        )
        return list(result.scalars().all())

    @staticmethod
    def _rises(judgement: judgements.Judgement, held: Alert) -> bool:
        """Is this a louder rung that the standing row should climb to?"""
        return (
            judgement.surface in RISING_SURFACES
            and step_for(judgement.severity, held.severity) is Step.ESCALATE
        )

    async def _resolve_quiet_row(self, session, held: Alert) -> None:
        """Close the row a louder one is about to replace.

        By id, not through ``resolve_alerts``, whose substring match is
        wider than one row.  Executed before the raise is added, because
        ``uq_alerts_open_agent_title`` admits one open row per title.  Both
        writes share the run's transaction, so a run that fails between
        them keeps the quiet row and the next run tries again.
        """
        await session.execute(
            update(Alert)
            .where(Alert.id == held.id)
            .values(resolved=True, resolved_at=datetime.now(UTC))
        )
        self._queue_event(
            "alert.resolved",
            {"agent": self.name, "match": held.title, "count": 1},
        )

    async def _resolve_gone(
        self,
        session,
        open_alerts: list[Alert],
        current: set[str],
        read: set[str],
    ) -> int:
        """Close every open row whose fault this run did not find.

        Covers recovery, a project deleted from the estate, a threshold
        raised in a ``.project.yaml`` and a source coming back, in one
        statement — the ``_resolve_recovered`` argument, which exists
        because a per-item loop over *current* faults can only ever
        observe the first: the other three never appear in a payload
        again, so their rows would stay open for ever.

        Two exclusions, and neither is optional:

        - a row whose surface was **not read** this run, because its
          state is unknown and resolving on unknown announces a recovery
          nobody observed;
        - a row with no :data:`SURFACE_DETAIL_KEY`, which cannot be
          attributed to a surface at all.  It is left open rather than
          swept: a stale row is a visible fault, a false recovery is an
          invisible one, and this agent's rows all carry the key from its
          first run so the branch is a guard against a future edit rather
          than a live case.
        """
        stale_ids = [
            alert.id
            for alert in open_alerts
            if alert.title not in current
            and (alert.details or {}).get(SURFACE_DETAIL_KEY) in read
        ]
        if not stale_ids:
            return 0

        await session.execute(
            update(Alert)
            .where(Alert.id.in_(stale_ids))
            .values(resolved=True, resolved_at=datetime.now(UTC))
        )
        # One event for the batch, carrying a match rather than a subject
        # — the shape `BaseAgent.resolve_alerts` and the log aggregator
        # both emit. Nothing announces a recovery from it:
        # `sysadmin/monitor/desktop.py` reads the closed row itself on its
        # sweep, which needs no subject here (its module docstring).
        self._queue_event(
            "alert.resolved",
            {
                "agent": self.name,
                "match": "no longer judged",
                "count": len(stale_ids),
            },
        )
        return len(stale_ids)

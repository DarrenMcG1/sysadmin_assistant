"""Weekly log review — Session 27, Tier 3.

Tier 1 (:mod:`sysadmin.monitor.log_trends`) says what changed; Tier 2
(:mod:`sysadmin.monitor.log_actions`) says what to do about it.  This puts
the second over the first, weekly, and stores the structured inputs beside
the text so it stays auditable against its data.

**It is built on the recommendations rather than the trend**, because
systemd reports one crash in six lines that are six genuine signatures:
until ``group_incidents`` collapsed them (``SNAG-LOG-001``), a review would
have described one core dump six times.

**It opens with what needs the owner, and a quiet week is one line**
(2026-12-27, estate message ``a01cc129``).  :func:`_errors_in` decides
which.

**No model writes any of it** (the owner's pick, 2026-12-28; the record is
named in :mod:`sysadmin.files.review`).
"""

import logging
import re
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from sysadmin.core.config import get_config
from sysadmin.core.database import get_scheduler_session
from sysadmin.core.review_opening import build_opening
from sysadmin.monitor.log_actions import (
    IncidentMember,
    LogRecommendation,
    RecommendationKind,
    capped_signature,
    recommend,
)
from sysadmin.monitor.log_query import (
    build_trend_report,
    log_source_scopes,
    unit_relations,
)
from sysadmin.monitor.log_trends import (
    Confidence,
    LogTrendReport,
)
from sysadmin.monitor.models.log_review import LogReview

logger = logging.getLogger(__name__)

#: How many recommendations are stored beside the text, most urgent first.
TOP_ACTIONS = 5

#: How many sources the facts section names before it stops.  Nine are
#: declared here and all nine appear in the trend, so this binds; the
#: ordering is by absolute error movement, so what it drops is the
#: sources that did not move.
TOP_SOURCES = 5

#: Levels at which a new or growing fault needs the owner.  Tier 2 ranks
#: every new signature ``risk``, warnings included, and all 18 reviews
#: stored to 2026-12-21 held at least one, so its rung alone would never
#: leave a quiet week.  The level is the logging program's own judgement.
NEEDS_OWNER_LEVELS = frozenset({"error", "critical"})

#: Where every recommendation is listed, with the command that reads it.
ACTIONS_ENDPOINT = "GET /api/logs/actions"

#: A normalised log line's own timestamp and level, which say nothing on a
#: page that is about this week's errors.
_LINE_HEADER = re.compile(r"^N-N-N N:N:N(?:[,.]N)? (?:ERROR|CRITICAL|WARNING) ")


def confidence_phrase(confidence: str) -> str:
    """Say what the window is worth, in words, with no fraction in it."""
    if confidence == Confidence.LOW.value:
        return (
            "Parts of this period went unread, so every count below is a "
            "floor and nothing here should be read as quiet."
        )
    if confidence == Confidence.MEDIUM.value:
        return "A small part of this period went unread, so counts are floors."
    return "The whole period was read."


async def gather_review_data(
    session: AsyncSession, period_days: int | None = None
) -> dict[str, Any] | None:
    """Structured facts for one review.  ``None`` when nothing was observed.

    The report and the advice come from the **same** call the two
    endpoints use (:func:`sysadmin.monitor.log_query.build_trend_report`),
    so a narrative cannot call a signature new while
    ``GET /api/logs/actions`` calls it established.

    A week with recommendations and a week without are both results and
    both narrated — "nothing new broke" is the most useful thing this
    review can ever say.  ``None`` is reserved for a report with no
    signatures at all, which means nothing was *observed*, not that
    nothing happened.
    """
    config = get_config().agents.log_aggregator
    window = period_days or config.trend_window_days

    report = await build_trend_report(session, window)
    if not report.signatures:
        return None

    declared = {(n.source, n.signature) for n in config.known_noise}
    recs = recommend(report, declared, log_source_scopes(), unit_relations())
    # What needs the owner leads the stored list, or a loud new warning
    # outranks the error the page opened with.
    needing = [rec for rec in recs if _errors_in(rec, report)]
    recs = needing + [rec for rec in recs if rec not in needing]

    return {
        "period_days": report.window_days,
        "generated_at": report.generated_at.isoformat(),
        "window_start": report.window_start.isoformat(),
        "confidence": str(report.confidence),
        "truncated": report.truncated,
        "declared_noise": len(declared),
        "needs_owner": [
            _need_line(rec, _errors_in(rec, report)[0]) for rec in needing
        ],
        "actions": _action_facts(recs),
        "signatures": _signature_facts(report),
        "sources": _source_facts(report),
        "coverage": {
            "runs_observed": report.coverage.runs_observed,
            "runs_expected": report.coverage.runs_expected,
            "runs_truncated": report.coverage.runs_truncated,
            "runs_instrumented": report.coverage.runs_instrumented,
        },
    }


def _errors_in(
    rec: LogRecommendation, report: LogTrendReport
) -> list[LogRecommendation | IncidentMember]:
    """The faults in this row that need the owner: new or growing, at error level.

    An incident counts when **any** signature it folded is an error, since
    its anchor is the line that came first and is often only a warning.
    """
    if rec.severity != "risk":
        return []
    loud = {
        t.alert_title for t in report.signatures if t.severity in NEEDS_OWNER_LEVELS
    }
    faults: list[LogRecommendation | IncidentMember] = [rec, *rec.members]
    return [f for f in faults if f.alert_title in loud]


def _need_line(
    rec: LogRecommendation, fault: LogRecommendation | IncidentMember
) -> str:
    """Service, count, then the error itself, for a card that cuts at 90.

    Not the row's title, whose first 90 characters can all go on "New fault
    from", the unit and the line's own timestamp.
    """
    state = "growing" if rec.kind is RecommendationKind.SURGE else "new"
    times = "once" if rec.occurrences == 1 else f"{rec.occurrences} times"
    if rec.members:
        times += f" across {len(rec.members)} signatures"
    said = _LINE_HEADER.sub("", capped_signature(fault.signature))
    return f"{fault.source.removesuffix('.service')}, {state}, {times}: {said}"


def quiet_line(data: dict[str, Any]) -> str:
    """The whole review of a week with nothing in ``needs_owner``.

    A window that was not read is not called quiet: a truncated read can
    only ever make a count too low.
    """
    if data["confidence"] == Confidence.LOW.value or data["truncated"]:
        return (
            "Nothing needs you in the logs that were read, but parts of this "
            "week went unread, so it may not have been quiet."
        )
    line = "Quiet week: nothing needs you. No new or growing errors in the logs"
    warnings = data["actions"]["risk_count"]
    if warnings:
        noun = "warning" if warnings == 1 else "warnings"
        line += f", and {warnings} new or growing {noun}"
    if data["confidence"] == Confidence.MEDIUM.value:
        line += "; a small part of the week went unread"
    return line + "."


def _action_facts(recs: list[LogRecommendation]) -> dict[str, Any]:
    """Tier 2's output, projected to what the narrative and its audit need.

    ``members`` is carried as a **count and a list of names**, not
    dropped to a count — ``SNAG-ESTATE-001``'s rule.  A roll-up that says
    "6 signatures" and cannot say which is the ``Unmonitored systemd
    units: 17 findings`` roll-up that sat open and unread for five days.
    """
    by_kind: dict[str, int] = {}
    for rec in recs:
        by_kind[str(rec.kind)] = by_kind.get(str(rec.kind), 0) + 1

    return {
        "total": len(recs),
        "by_kind": by_kind,
        "risk_count": sum(1 for r in recs if r.severity == "risk"),
        "top": [
            {
                "kind": str(rec.kind),
                "severity": rec.severity,
                "title": rec.title,
                "action": rec.action,
                "source": rec.source,
                "signature": rec.signature,
                "alert_title": rec.alert_title,
                "occurrences": rec.occurrences,
                "member_count": len(rec.members),
                "members": [m.signature for m in rec.members],
            }
            for rec in recs[:TOP_ACTIONS]
        ],
    }


def _signature_facts(report: LogTrendReport) -> dict[str, Any]:
    counts: dict[str, int] = {}
    for trend in report.signatures:
        counts[str(trend.change)] = counts.get(str(trend.change), 0) + 1
    return {
        "distinct": len(report.signatures),
        "by_change": counts,
        "new": len(report.new_signatures),
        "groups_read": report.groups_read,
    }


def _source_facts(report: LogTrendReport) -> list[dict[str, Any]]:
    """Per-source movement, loudest mover first.

    Errors and warnings stay separate because
    :class:`~sysadmin.monitor.log_trends.SourceTrend` keeps them
    separate, and for its reason: a source whose warnings doubled while
    its errors vanished has not "got 50 % worse", and one number cannot
    say so.
    """
    rows: list[dict[str, Any]] = [
        {
            "source": s.source,
            "current_errors": s.current_errors,
            "previous_errors": s.previous_errors,
            "error_delta": s.error_delta,
            "current_warnings": s.current_warnings,
            "previous_warnings": s.previous_warnings,
            "warning_delta": s.current_warnings - s.previous_warnings,
            "new_signatures": s.new_signatures,
        }
        for s in report.sources
    ]
    rows.sort(key=lambda r: (-abs(r["error_delta"]), -abs(r["warning_delta"])))
    return rows


def build_facts_section(data: dict[str, Any]) -> str:
    """The figures: what the week measured."""
    actions = data["actions"]
    sigs = data["signatures"]
    lines = [
        f"Window: {data['period_days']} days, "
        f"{sigs['distinct']} distinct fault signatures, "
        f"{sigs['new']} of them first seen this period."
    ]

    if actions["total"]:
        by_kind = ", ".join(
            f"{count} {kind}" for kind, count in sorted(actions["by_kind"].items())
        )
        lines.append(f"Outstanding: {actions['total']} recommendations ({by_kind}).")
    else:
        lines.append("Outstanding: nothing recommended — no fault met a threshold.")

    movers = [row for row in data["sources"] if row["error_delta"]][:TOP_SOURCES]
    if movers:
        lines.append(
            "Errors by source: "
            + ", ".join(
                f"{row['source']} {row['previous_errors']}→{row['current_errors']}"
                for row in movers
            )
            + "."
        )
    else:
        lines.append("Errors by source: no source changed its error count.")

    # ports_checked's rule: a qualifier the reader has to infer is one
    # they will not infer.  Both of these change what the numbers above
    # are worth, so both are stated rather than left in `stats`.
    lines.append(confidence_phrase(data["confidence"]))
    if data["truncated"]:
        lines.append(
            "The grouped read hit its cap, so these rankings are over a subset."
        )

    return "\n".join(lines)


async def generate_review(
    session: AsyncSession,
    period_days: int | None = None,
) -> LogReview | None:
    """Generate, store and return a review; ``None`` when nothing was observed."""
    data = await gather_review_data(session, period_days)
    if data is None:
        logger.info("log_review_skipped_no_data")
        return None

    if not data["needs_owner"]:
        return await _store(session, data, quiet_line(data))

    # What needs the owner, then the figures.
    opening = build_opening(data["needs_owner"], ACTIONS_ENDPOINT)
    return await _store(session, data, f"{opening}\n\n{build_facts_section(data)}")


async def _store(
    session: AsyncSession,
    data: dict[str, Any],
    narrative: str,
) -> LogReview:
    """Add the row.  No model writes any of it, so ``llm_used`` is False."""
    review = LogReview(
        period_days=data["period_days"],
        narrative=narrative,
        llm_used=False,
        confidence=data["confidence"],
        stats=data,
    )
    session.add(review)
    await session.flush()
    return review


async def run_weekly_review() -> None:
    """Scheduler entry point — generate and store the review.

    **It announces nothing** — the ruling in ``SNAG-AGENT-010``, argued
    once in :func:`sysadmin.files.review.run_weekly_review` and cited
    here rather than restated.  This wrote an ``info`` alert row that
    nothing could resolve and retention could never purge.

    The docstring this replaces reasoned that the row was safe *because*
    "a second speaker for one fault is the defect ``SNAG-LOG-005``
    closed" — and it was right about the principle while the row it
    defended became a counted fault anyway:
    :func:`sysadmin.monitor.health_review._gather_alerts` takes no
    severity filter, so a notice is narrated under "Distinct faults
    alerted".  The announcement was never reachable by a speaker either;
    ``info`` sits below both severity gates on this box.  What already
    announces this review is ``briefing/data.py``, which reads
    ``log_reviews`` directly and expires a stale one, which the alert
    never did.
    """
    async with get_scheduler_session() as session:
        review = await generate_review(session)

    if review is None:
        return

    logger.info("weekly_log_review_generated")

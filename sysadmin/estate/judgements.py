"""What the estate's numbers mean — the rules, with no I/O around them.

A payload in, a list of :class:`Judgement` out.  No database, no HTTP,
no ``datetime.now()``: every age this module reasons about is carried in
the payload as ``age_seconds``, computed by the producer against its own
clock, which is also the only clock that can measure it correctly — the
scan's age is the distance from *its* ``started_at``, and re-deriving it
here from an ISO string would put two clocks and a timezone parse
between the fact and the judgement for no gain.

That makes every rule testable against a dict literal, which matters
more here than usual: ``GET /api/projects/attention`` has answered with
two empty lists every time anybody has looked, and the estate's own test
asserts exactly that (``test_nudges_are_published_not_stored``).  The
populated shape is unobserved on **both** sides of the seam, so the
rules that consume it have to be exercised against a literal or not at
all.

Three rules run through everything below.

1. **A cumulative total is not a rate, and alerting on one is
   immortal.**  The queue publishes ``dropped_total``, ``expired_total``
   and ``grants_total`` as ``count(*)`` over the whole ``gpu_leases``
   table.  ``dropped_total`` is 1 today; a ``> 0`` rule raises a row
   that no future state can clear, which is ``redis unreachable``'s
   6,283 rows and ``Critical disk usage on /``'s 13,971 arriving by a
   new route.  Only ``depth`` and the oldest-wait gauge are judged —
   since 2026-08-30 that is ``oldest_unexplained_wait_seconds`` rather
   than ``oldest_waiting_seconds``; see
   :func:`judge_queue_invariants`.  The totals are reported in ``details``
   and in ``agent_runs``, where a human comparing two runs can see a
   change that this module cannot.

2. **Variable text never enters a title.**  The title is the identity
   key — dedup, the resolve and the tray's ``{severity}:{title}``
   fingerprint all read it — so a title that varies with the fault's
   wording is a title that never deduplicates.  ``sources_unreachable``
   is free text ending in an exception class name (today: ``"services
   endpoint unreachable: HTTPStatusError"``), so the same dead seam
   would open a second row the day it fails with ``ConnectError``.  One
   row names the count; ``details['sources']`` names the sources, the
   rule :mod:`sysadmin.monitor.journal` already applies to
   ``truncated_sources``.

3. **The estate's findings are mostly not this repository's alerts —
   with two named exceptions.**  The audit publishes ``findings_total``,
   and alerting on that *number* would double-count: the collation
   findings are the family :mod:`sysadmin.monitor.collation` already
   raises here, arriving a second time through a different producer, and
   ``pointers``/``seams`` are conformance breaches inside *other*
   repositories, which the estate rules direct to those repositories'
   own ADR processes.  **That direction is a routing statement and not
   a delivery guarantee, which this rule read as one until
   2026-09-12.**  estate-manager measured the first half (their
   ADR-0163, message ``03bcaf7c``): where a repository has no sessions
   the direction reaches nobody, and ``ml/Athenaeum`` carries a ``docs``
   breach standing 17.7 days against **0** transcripts in a live corpus
   of 640, every carrier they have — board, inbox notice, grade — being
   read by a session in the subject repository.  The second half was
   measured here the same day and is wider: *having* sessions is not
   sufficient either.  A ``docs`` finding was filed against **this**
   repository at 13:55 on 2026-09-11 and reached no session —
   ``~/.claude/hooks/inbox-notice.sh`` fetches ``/api/estate/messages``
   and nothing else, ``session-notice.sh`` only publishes outbound, and
   this module's own hourly pull admits only
   :data:`JUDGED_AUDIT_CHECKS`' members — the two families each filter
   for their own, ``check != PORTS_CHECK`` and its ``wiring`` sibling —
   and ``docs`` is neither.  A sitting found it by going to look.
   **Nothing follows for what is judged** — see
   :data:`JUDGED_AUDIT_CHECKS`, whose ownership test ``docs`` fails at
   its first clause — and the correction is to the sentence, which was
   asserting a delivery this estate does not make.

   **The carrier exists since 2026-09-12** (``SNAG-DOCS-022`` closed):
   ``scripts/claude-preflight.sh``, the script every session here runs
   first, reads ``GET :8400/api/audit/findings`` through
   ``scripts/check-estate-docs.sh`` and prints the ``docs`` findings whose
   ``detail.project`` is this repository, at the producer's own rung.  It
   **judges nothing** and raises nothing, which is why it changed no
   clause of the ownership test and why it is a script rather than a
   sixth surface here: a reader is not a second owner.

   So the total is never judged; what is judged of
   ``/api/audit/invariants`` is whether the audit **ran and completed**
   — ``checks_errored``, ``publish_error``, ``error``, age.  A check that
   errored produced no finding at all, which is the difference between
   *nothing is wrong* and *the comparison did not happen*.  It read
   "nothing looked" until 2026-09-09; that named a **cause**, and the
   payload carries none — see :func:`judge_audit_invariants`.

   The exceptions are ``ports`` (:func:`judge_audit_findings`) and, since
   2026-08-30, ``wiring`` (:func:`judge_audit_wiring`).  Each is a
   **narrowing of this rule rather than a reversal**: neither reason above
   reaches either subject.  A port is not any repository's conformance —
   no repository owns one; ``~/.claude/settings.json`` was in no
   repository *at all* when this was written and **is not any more** —
   since 2026-09-06 it is a symlink into ``~/projects/dotfiles``, which
   estate ADR-0132 registered ``status: active`` on 2026-09-08.  That
   clause has gone and the exception stands on the last one instead; see
   ``docs/adr/0008-the-file-half-of-the-wiring-check.md``.  This
   service raises nothing about either subject itself — re-measured
   2026-09-08, nothing under ``sysadmin/`` or ``sysadmin_tray/`` reads
   ``~/.claude`` at all — so there is nothing to double-count.  What decided both is that the
   estate *may not alert*: it files findings and never acts, this box's
   monitor is the only party permitted to speak, and the alternative to
   judging them here is a finding that is detected, correct,
   machine-readable and never said out loud.  That is the shape Session 46
   removed for units, one layer up.

   **The test is ownership, and it is applied per check rather than per
   severity** — see :data:`JUDGED_AUDIT_CHECKS`, which had to become a
   mapping for the second exception to be expressible at all.  **Every
   other check the audit runs is still excluded**, and the two that are
   not were each admitted by an ADR:
   ``docs/adr/0006-wiring-joins-ports.md`` holds the second and the
   reasoning behind the first.  The excluded count is deliberately not
   stated — it is the audit's own cardinality less two, so writing it
   down copies another repository's figure to say what *every other* has
   already said (``SNAG-DOCS-030``).
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, TypeGuard

from sysadmin.core.escalation import SEVERITY_ORDER
from sysadmin.core.text import truncate_at_word
from sysadmin.monitor.mqtt_alerts import ALERT_KIND_DETAIL, SCHEDULED_SESSION_KIND

#: How much of a project's stated next action reaches a nudge's message.
#:
#: The message is a desktop notification body by the time anyone reads
#: it (``sysadmin_tray.notifications`` appends ``alert.message``
#: verbatim), and the live actions on this estate run to 469 characters
#: — measured, not guessed, by driving this module against a populated
#: payload for the first time.  A notification daemon truncates a body
#: that long at a point nobody chose, which is ``SNAG-BRIEF-002``'s
#: defect: *a cut that nothing marks is indistinguishable from a
#: sentence that happened to end there*.  So the cut is
#: :func:`~estate.text.truncate_at_word`'s, which always marks it, and
#: the full text stays in ``details['next_action']``, for everything the
#: message had to compress.
#:
#: The number is this repository's alone.  The producer once held a
#: matching 120 for a message nothing serialised; estate-manager's
#: ADR-0217 deleted it with the rest of ``Nudge``'s wording on
#: 2026-09-30 (``SNAG-ESTATE-002``), so there is no second figure left to
#: drift from.
NEXT_ACTION_CHARS = 120

#: How much of one errored check's reason reaches the message.
#:
#: **A backstop above the measured population, not a reading budget** —
#: which is the opposite of :data:`NEXT_ACTION_CHARS` and is deliberate.
#: A next action's head is its informative part, so cutting one at 120
#: characters costs the tail of a sentence.  A check's reason is the
#: reverse: every one of them opens with the *path* and closes with the
#: *cause*, so ``~/.claude/settings.json is present and readable but is
#: not valid JSON (…)`` and ``~/.claude/settings.json could not be read:
#: …`` are separated only by their trailing clause.  A head-truncation
#: here delivers the file and drops the fault, which is
#: :func:`judge_audit_invariants`'s own defect at the size of a slice.
#:
#: So it sits above the measurement rather than at a comfortable length.
#: Measured 2026-09-09 by driving the producer's check 11 through
#: ``CheckResult.as_summary()`` — its three error arms compose 141, 175
#: and 228 characters — and by an ``ast`` walk of the estate's 24
#: ``result.error =`` sites across ten checks, whose largest *static*
#: composition is 170 characters plus one interpolated path.  300 is
#: invented, and it says so; what is not invented is that it is above
#: everything the producer can be seen to compose today.
CHECK_ERROR_CHARS = 300

#: Errored checks whose reason the message names before it stops naming.
#:
#: **Invented, and says so** — ``NOISE_MIN_OCCURRENCES``' status stated
#: the same way.  What is measured is the budget it spends:
#: ``alert.message`` reaches a desktop notification body verbatim, the
#: reasons run to 228 characters apiece, and the stem is ~95, so two of
#: them is already ~550 characters — twice the longest message
#: :func:`judge_attention` can produce.
#:
#: Above it the message names the checks and leaves the reasons to
#: ``details``, which is :func:`judge_attention` rule 1 and
#: :func:`judge_audit_findings` rule 3 arriving a third time: **most of
#: the audit's checks can error**, so a mass of them erroring at once is
#: *the audit failing* rather than that many dimensions each having
#: something to say.  The proportion is the argument and the two figures
#: behind it are not — they are another repository's cardinality, and the
#: reader who needs the denominator is handed it *live*: the message this
#: constant caps opens ``{errored} of {checks_run}``, read off the
#: payload rather than off this comment (``SNAG-DOCS-030``).
ERRORED_REASONS_LISTED = 2

#: How much of a refused manifest's reason reaches the message, once
#: flattened to one line.
#:
#: A backstop, like :data:`CHECK_ERROR_CHARS` and for its reason, but not
#: that constant: a second job for a constant is how
#: ``JUDGED_AUDIT_SEVERITY`` became a check filter nobody argued for.
#: Measured 2026-09-25 by driving ``load_registry(partial=True)`` at one
#: tree per shape the library composes — schema (34–71 characters), YAML
#: (125, over four lines), ``duplicate_id`` (150, most of it an absolute
#: path) and ``unknown_supersedes`` (41). 300 is invented and sits above
#: all of them; the reason is whole in ``details`` either way.
MANIFEST_REASON_CHARS = 300

#: Severity for every judgement this module makes, with one exception.
#:
#: ``warning`` and not ``critical``: ``critical`` breaks through the DND
#: windows by configuration and is the only severity
#: ``sysadmin_tray.notifications`` renders non-transient, which
#: :mod:`sysadmin.monitor.stalls` reserves for a fault that has already
#: been announced once and persisted.  Nothing on these five surfaces is
#: an outage of this box — the estate being wrong about a scan costs the
#: morning's project sections, never an alert path (estate ADR-0008 §6).
#: Not ``info`` either: ``info`` is below ``tray.notify_min_severity``
#: here, so it would be raised into the silence this session exists to
#: end.  The exception is an idle nudge, whose severity the producer
#: computes and this repository takes verbatim — see :func:`judge_attention`.
DEFAULT_SEVERITY = "warning"

#: The two roll-up titles :func:`judge_attention` falls back to above
#: ``attention_max_rows``.  Fixed strings rather than f-strings, which is
#: rule 2 read the other way round: a roll-up exists *because* the
#: individual subjects stopped being the identity, so there is nothing
#: variable left to keep out of the title.  They are patterns in
#: :data:`SURFACE_TITLE_PATTERNS` as they stand, with no ``%``.
HEALTH_ROLLUP_TITLE = "Estate project health breaches"
NUDGE_ROLLUP_TITLE = "Estate project next actions idle"
MANIFEST_ROLLUP_TITLE = "Estate project manifests refused"

#: Title for a fault about ``~/.claude/settings.json`` as a whole rather
#: than about one hook — raised by :func:`judge_hook_wiring` off a local
#: read, never off the estate's payload.
#:
#: A fixed string, for the reason the two roll-up titles above are: the
#: subject is a *path*, so putting it in the title would fork the row on
#: the day the harness re-spells its own config — a fault about one file,
#: wearing two identities.  The path is in ``details``.
#:
#: **It read "Estate hook wiring unreadable" until 2026-09-08**, and the
#: word became wrong on the day the read moved here: *unreadable* is now
#: precisely the case that raises **nothing**, because a file this
#: repository cannot open is an unread surface rather than a fault
#: (:mod:`sysadmin.estate.hook_wiring` rule 2).  A title is an alert's
#: identity and renaming one orphans every open row that carries it —
#: which is free here and never will be again: ``wiring`` had filed
#: **zero** findings in its whole history when this changed (938 across
#: 262 runs to 2026-09-03, re-measured 2026-09-08 against a live audit
#: serving five findings, none of them ``wiring``), so the population
#: being renamed is empty and measured rather than assumed.
WIRING_FILE_TITLE = "Estate hook wiring is broken"

#: Title for the two wiring readers disagreeing about *which* file they
#: read (``SNAG-CFG-007``) — raised by :func:`judge_settings_path` off
#: the derived ``settings_path`` surface.  A fixed string for
#: :data:`WIRING_FILE_TITLE`'s reason: both subjects are paths, and a
#: path in the title forks the row the day either side re-spells one.
#: It opens ``Estate wiring`` rather than ``Estate audit`` or ``Estate
#: hook`` so that no other surface's pattern can reach it.
SETTINGS_PATH_TITLE = "Estate wiring check and this monitor read different settings files"

#: Title patterns per surface, for the resolve sweep.
#:
#: The sweep is **scoped to the surfaces a run actually read** (see
#: :meth:`sysadmin.estate.agent.EstateJudgeAgent._execute`), so these
#: patterns must partition the agent's rows: a pattern that matched
#: another surface's titles would let a successful pull of one surface
#: close rows belonging to one that failed, announcing a recovery from a
#: payload nobody received.  ``tests/test_estate_judgements.py`` asserts
#: the partition against every title this module can produce.
SURFACE_TITLE_PATTERNS: dict[str, tuple[str, ...]] = {
    "projects_invariants": ("Estate scan %",),
    "projects_attention": (
        "Project % health breach",
        "Project % next action idle",
        "Project manifest % refused",
        HEALTH_ROLLUP_TITLE,
        NUDGE_ROLLUP_TITLE,
        MANIFEST_ROLLUP_TITLE,
    ),
    "audit_invariants": ("Estate audit %",),
    # Two families, one surface — they arrive in one payload from one
    # HTTP call, so they are read and swept together and no third
    # pattern set is wanted.
    #
    # **The wiring pattern was ``Estate hook %`` until 2026-09-08**, when
    # the file-level half of that family stopped arriving in this payload
    # (``docs/adr/0008-the-file-half-of-the-wiring-check.md``). It is
    # narrowed to the per-hook shape rather than left wide, because a
    # wide pattern would let a successful pull of 8400 resolve a row
    # raised from the local filesystem — the "resolving on unknown" this
    # mapping exists to prevent, arriving from the one direction the
    # partition test could not see while both titles shared a surface.
    "audit_findings": ("Estate port %", "Estate hook % not wired for %"),
    "queue_invariants": ("Estate queue %",),
    # Read here, not pulled — the one surface in this mapping that is not
    # an HTTP call to 8400. See :mod:`sysadmin.estate.hook_wiring`.
    "hook_wiring": (WIRING_FILE_TITLE,),
    # Derived rather than read: read only when both `audit_invariants`
    # and `hook_wiring` were, so its row is never swept on half the
    # evidence. See :func:`sysadmin.estate.hook_wiring.compare_settings_paths`.
    "settings_path": (SETTINGS_PATH_TITLE,),
    # Phone item 4, one row per run; see :func:`session_run_title`.
    "session_runs": ("Scheduled session %",),
}


@dataclass(frozen=True)
class Judgement:
    """One thing worth an alert row, already decided.

    Carries its own ``surface`` because the lifecycle is per-surface:
    the agent may only resolve within surfaces it read, and grouping
    after the fact would need a second mapping from title back to
    surface — the "splitting a title to recover a value" parser
    :mod:`sysadmin.monitor.collation` names and avoids.
    """

    surface: str
    title: str
    message: str
    severity: str = DEFAULT_SEVERITY
    details: dict[str, Any] = field(default_factory=dict)


def _hours(seconds: float | None) -> str:
    """An age in whole hours, for a message a human reads once."""
    if seconds is None:
        return "an unknown time"
    hours = seconds / 3600.0
    if hours < 1:
        return f"{int(seconds // 60)} minutes"
    return f"{hours:.1f} hours"


# --- the scan ------------------------------------------------------------


def judge_projects_invariants(payload: dict[str, Any], max_age_hours: float) -> list[Judgement]:
    """The estate's scan, judged from the record it keeps of itself.

    ``scan_runs`` is written in its own transaction precisely so a failed
    scan's rollback cannot erase the evidence (estate ADR-0008 §3), which
    is what makes ``error`` and ``estate_written`` trustworthy here: a
    row saying the scan failed is stronger evidence than the absence of a
    row, the same argument ``_record_outcome`` learned in Session 41.

    ``undeclared`` is deliberately **not** judged.  It counts
    repositories with no ``.project.yaml`` — 9 of 26 today — which the
    estate scores exactly like ``active`` and reports separately by
    design.  It is a standing description of the estate, not a breach,
    and a rule on it would open a row that stays open until somebody
    declares nine repositories they have chosen not to declare.

    **``estate_written`` is judged only on a scan that did not error**,
    and that guard was put there by running this function over a payload
    the producer built rather than by reading the rule (Session 54).
    ``ScanOutcome.estate_written`` starts ``False`` and is set when
    ``estate.json`` is rewritten, near the end of a scan — so *every*
    failing scan carries ``error`` and ``estate_written: False``
    together, and this used to raise two rows for one fault.  The second
    is worse than redundant: its message says the scan "completed
    without rewriting estate.json", which is false of a scan that did
    not complete.  With ``reminder_hours`` live (Session 53) a wrong row
    is no longer one toast — it restates itself every 24 hours until
    somebody closes it.  The two families are now mutually exclusive by
    construction, the shape :mod:`sysadmin.monitor.failures` and
    :mod:`sysadmin.monitor.stalls` already hold between them: report the
    cause, never the cause and each of its consequences.

    **``finished_at is None`` cannot happen against today's producer**,
    and the branch is kept anyway.  ``ProjectOrganiser.run`` writes its
    ``ScanRun`` **once, after the scan**, with ``finished_at`` a literal
    ``datetime.now(UTC)`` — there is no insert-at-start/update-at-end
    split, so a scan killed mid-flight writes no row at all and surfaces
    through the *stale* rule instead.  Live: 0 of 7 rows unfinished.
    Kept because the column is nullable and the producer may yet split
    the write; recorded here so the next reader does not mistake a rule
    that has never fired for one that is watching something.
    """
    out: list[Judgement] = []
    last = payload.get("last_scan")

    if not last:
        return [
            Judgement(
                surface="projects_invariants",
                title="Estate scan never ran",
                message=(
                    "The estate's project scanner has no run on record. "
                    "Every project surface — the board, /next, the "
                    "briefing's project sections — is served from its "
                    "snapshots. Check estate-manager-scan.timer."
                ),
                details={"scans_total": payload.get("scans_total", 0)},
            )
        ]

    age = last.get("age_seconds")
    if age is not None and age > max_age_hours * 3600:
        out.append(
            Judgement(
                surface="projects_invariants",
                title="Estate scan stale",
                message=(
                    f"The last project scan started {_hours(age)} ago "
                    f"(threshold {max_age_hours:g}h, run type "
                    f"{last.get('run_type', 'unknown')}). Every project "
                    "surface is serving snapshots from that scan."
                ),
                details={
                    "age_seconds": age,
                    "max_age_hours": max_age_hours,
                    "run_type": last.get("run_type"),
                    "started_at": last.get("started_at"),
                    "scans_total": payload.get("scans_total"),
                },
            )
        )

    if last.get("error"):
        out.append(
            Judgement(
                surface="projects_invariants",
                title="Estate scan failed",
                message=f"The last project scan recorded: {last['error']}",
                details={"error": last["error"], "started_at": last.get("started_at")},
            )
        )

    if last.get("finished_at") is None:
        # A run row with no finish is a scan that died mid-flight, which
        # is the state Session 41's three-transaction split makes
        # legible: the record survives the failure that produced it.
        out.append(
            Judgement(
                surface="projects_invariants",
                title="Estate scan did not finish",
                message=(
                    f"The last project scan started {_hours(age)} ago and "
                    "recorded no finish. The process died mid-scan, or is "
                    "still running."
                ),
                details={"started_at": last.get("started_at"), "age_seconds": age},
            )
        )

    parse_failures = last.get("parse_failures") or 0
    if parse_failures:
        out.append(
            Judgement(
                surface="projects_invariants",
                title="Estate scan parse failures",
                message=(
                    f"{parse_failures} repositories' roadmap documents did "
                    "not parse in the last scan. Those projects are scored "
                    "and published without the findings the documents carry."
                ),
                details={
                    "parse_failures": parse_failures,
                    "projects_scanned": last.get("projects_scanned"),
                },
            )
        )

    repos_skipped = last.get("repos_skipped") or 0
    if repos_skipped:
        out.append(
            Judgement(
                surface="projects_invariants",
                title="Estate scan skipped repositories",
                message=(
                    f"{repos_skipped} repositories threw during analysis and "
                    "were skipped. A skipped repository writes no snapshot, "
                    "so it disappears from every project surface without "
                    "being reported as gone."
                ),
                details={
                    "repos_skipped": repos_skipped,
                    "projects_scanned": last.get("projects_scanned"),
                },
            )
        )

    sources = last.get("sources_unreachable") or []
    if sources:
        out.append(
            Judgement(
                surface="projects_invariants",
                # Not "… sources unreachable": that ends in a word
                # `RESOLVABLE_TITLE_PATTERNS` matches (`% unreachable`,
                # from SERVICE_ALERT_KINDS). Harmless today — that sweep
                # scopes on `Alert.agent == 'sysadmin'` and cannot reach
                # these rows — but `collation.py` rule 4 settled that a
                # title should be clear of those patterns *by
                # construction rather than by luck*, because the next
                # reader of the table, or the next person to move a
                # family under a shared sweep, has no reason to check.
                # `tests/test_estate_judgements.py` pins it.
                title="Estate scan could not reach sources",
                message=(
                    f"{len(sources)} data source{'' if len(sources) == 1 else 's'} "
                    f"{'was' if len(sources) == 1 else 'were'} unreachable during "
                    "the last scan, so it ran on degraded input. See "
                    "details.sources."
                ),
                details={"sources": list(sources), "count": len(sources)},
            )
        )

    if last.get("estate_written") is False and not last.get("error"):
        out.append(
            Judgement(
                surface="projects_invariants",
                title="Estate scan did not write estate.json",
                message=(
                    "The last project scan completed without rewriting "
                    "estate.json, the scanner's output contract. Anything "
                    "reading that file is on the previous scan's data."
                ),
                details={"started_at": last.get("started_at")},
            )
        )

    return out


# --- attention -----------------------------------------------------------


def judge_attention(payload: dict[str, Any], max_rows: int) -> list[Judgement]:
    """Health breaches and idle nudges, turned into rows.

    This is the half where **this repository is a delivery path and not
    a second opinion**.  The estate computes both, holds no way to
    announce either (its ADR-0001), and publishes them as data; the
    arithmetic behind a nudge — the streak, the per-project threshold,
    the escalation gap — was ported into
    ``estate_service/projects/nudges.py`` when the domain moved and
    stayed there.  Re-deriving severity here would be two
    implementations of one ladder in two repositories, which is the
    copy-drift the estate manager exists to remove.  So ``severity`` is
    taken verbatim, validated only for being one of the three the alerts
    table admits.

    The **health** half has no severity to take.  The estate publishes
    ``{project, score, threshold, status}`` and nothing else: the
    raise/escalate machinery was deleted rather than ported, so severity
    for a breach is genuinely this repository's to decide, and it is one
    rung — ``warning``, never ``critical``.  A repository scoring below
    its threshold is a standing condition that can persist for weeks; the
    severity that stays on screen and breaks DND is reserved for faults
    that have already been announced and ignored.

    The payload carries a nudge's numbers and none of its wording, and
    the title and message below are this repository's own.  That is the
    settled division: the title is the identity key in *this* table, and
    estate-manager's ADR-0217 deleted the wording ``Nudge`` once computed
    and never serialised (``SNAG-ESTATE-002``, closed 2026-10-01), so the
    format has one owner rather than two that each believed it theirs.

    **Session 52 ran this against a populated payload for the first
    time**, which is the rest of that snag: ``/api/projects/attention``
    has answered ``{"health": [], "nudges": []}`` on every one of the
    four occasions anyone has looked, so every rule below had been
    exercised only against literals written by the same hand that wrote
    the consumer.  Two defects a literal cannot express came out of it,
    and both are rules this repository had already written down
    elsewhere and never applied here:

    1. **The row count is capped, and the cap is a shape guard rather
       than a tolerance** — :func:`judge_audit_findings` rule 2, one
       surface over.  The forced-population drive produced **26 health
       breaches and 5 nudges in a single run**: 31 rows, 31 tray
       fingerprints, one poll.  Every breach is still worth a row while
       there are few of them, because a roll-up cannot name anything
       (Session 46); above ``max_rows`` the count *is* the news, since
       twenty-six repositories do not go bad between two hourly polls —
       a threshold moved in the estate's ``config.yaml``, or
       ``effective_threshold`` misreading a manifest, does exactly that
       to all of them at once.  The two families collapse
       **independently**: they have separate producers inside the
       estate (a score against a threshold; a streak against a
       schedule), they fail separately, and collapsing one because the
       other is broken would hide the half that still works.

    2. **A roll-up takes the loudest rung it swallows.**  Collapsing
       rows must not also quieten them: an escalated ``warning`` nudge
       folded into a row raised at ``info`` would be **below**
       ``tray.notify_min_severity`` on this box, so the fix for noise
       would have silenced the one entry that had earned a toast.  The
       health roll-up has nothing to take and stays at
       :data:`DEFAULT_SEVERITY`, like the rows it replaces.

    3. **The message is cut at a word boundary and the cut is marked.**
       See :data:`NEXT_ACTION_CHARS`.

    4. **A refused manifest is a third family** (``SNAG-SVC-007``,
       2026-09-25). ``refused_manifests`` is the estate's partial
       registry load naming each tree it left out (their ADR-0201 §5),
       and for the trees that have never had a session this row is the
       only path to the owner (their §13). One row per tree at
       :data:`DEFAULT_SEVERITY`, **titled by the tree and never by the
       reason**: the reason's text changes with the typo, and a title
       that moves with it forks the row every time someone half-fixes the
       file (:func:`judge_audit_findings` rule 5). It collapses under
       ``max_rows`` independently of the other two, for rule 1's reason —
       and a mass refusal has a likelier cause than a mass of typos,
       which the roll-up names. Recovery is the sweep: a fixed tree
       leaves the payload, leaves the judged set, and resolves.

       An **absent** key is not an empty one. It reads as no refusals
       here, because a judge cannot raise off a key it was not sent, but
       the day the producer stops publishing it this family goes quiet —
       so the live half of ``tests/test_estate_project_contracts.py``
       asserts the key is present (``waiting_reason``'s rule).

    ``max_rows`` is passed rather than read here because this module
    holds no configuration and no clock — the property that lets every
    rule be tested against a dict literal, which is the only way these
    rules could be tested at all before the drive.
    """
    out: list[Judgement] = []

    health = [
        entry
        for entry in payload.get("health") or []
        if isinstance(entry, dict) and entry.get("project")
    ]
    nudges = [
        entry
        for entry in payload.get("nudges") or []
        if isinstance(entry, dict) and entry.get("project_name")
    ]

    if len(health) > max_rows:
        out.append(_health_rollup(health, max_rows))
    else:
        out += [_health_row(entry) for entry in health]

    if len(nudges) > max_rows:
        out.append(_nudge_rollup(nudges, max_rows))
    else:
        out += [_nudge_row(entry) for entry in nudges]

    refused = [
        entry
        for entry in payload.get("refused_manifests") or []
        if isinstance(entry, dict) and entry.get("tree")
    ]
    if len(refused) > max_rows:
        out.append(_manifest_rollup(refused, max_rows))
    else:
        out += [_manifest_row(entry) for entry in refused]

    return out


def _manifest_row(entry: dict[str, Any]) -> Judgement:
    tree = str(entry["tree"])
    cause = entry.get("cause") or "unknown"
    reason = str(entry.get("reason") or "")
    # One line: the YAML shape is four, the last a caret aligned under a
    # column a notification body will not preserve.
    flat = truncate_at_word(" ".join(reason.split()), MANIFEST_REASON_CHARS)
    if flat and not flat.endswith((".", "…")):
        flat += "."
    return Judgement(
        surface="projects_attention",
        title=f"Project manifest {tree} refused",
        message=(
            f"{tree}/.project.yaml was refused by the estate registry "
            f"({cause}): {flat} The repository is left out of the estate "
            "until the manifest loads; fix it in that repository."
        ),
        details={
            "tree": tree,
            "manifest": f"{tree}/.project.yaml",
            "cause": entry.get("cause"),
            # Whole and unflattened: the caret's column is information.
            "reason": entry.get("reason"),
        },
    )


def _manifest_rollup(refused: list[dict[str, Any]], max_rows: int) -> Judgement:
    """One row for all of them, naming the trees in ``details``."""
    trees = sorted(str(entry["tree"]) for entry in refused)
    return Judgement(
        surface="projects_attention",
        title=MANIFEST_ROLLUP_TITLE,
        message=(
            f"{len(refused)} project manifests are refused at once. That many "
            "is likelier one change than that many typos — a key or value the "
            "running estate-lib does not know yet, or a shared template — so "
            "compare the causes in details.causes before editing any of them."
        ),
        details={
            "trees": trees,
            "refused_count": len(refused),
            "max_rows": max_rows,
            # Scalars per tree, so the block stays diffable between runs.
            "causes": {str(e["tree"]): e.get("cause") for e in refused},
        },
    )


def _health_row(entry: dict[str, Any]) -> Judgement:
    name = entry["project"]
    score, threshold = entry.get("score"), entry.get("threshold")
    return Judgement(
        surface="projects_attention",
        title=f"Project {name} health breach",
        message=(
            f"{name} scores {score} against a threshold of "
            f"{threshold} (status {entry.get('status', 'unknown')}). "
            "See the estate's project detail for the deductions."
        ),
        details={
            "project": name,
            "score": score,
            "threshold": threshold,
            "status": entry.get("status"),
        },
    )


def _health_rollup(health: list[dict[str, Any]], max_rows: int) -> Judgement:
    """One row for all of them, naming the projects in ``details``."""
    projects = sorted(str(entry["project"]) for entry in health)
    return Judgement(
        surface="projects_attention",
        title=HEALTH_ROLLUP_TITLE,
        message=(
            f"{len(health)} projects score below their attention threshold. "
            "That many at once is the estate's scoring or its thresholds "
            "rather than that many repositories — check :8400"
            "/api/projects/attention against alert_threshold in the "
            ".project.yaml manifests. See details.projects."
        ),
        details={
            "projects": projects,
            "breach_count": len(health),
            "max_rows": max_rows,
            # Scalars per project, so the block stays diffable between
            # runs — `briefing/data.py` rule 3, and the reason the rows
            # this replaces are not simply nested here.
            "scores": {str(e["project"]): e.get("score") for e in health},
        },
    )


def _nudge_row(nudge: dict[str, Any]) -> Judgement:
    name = nudge["project_name"]
    days, threshold = nudge.get("days"), nudge.get("threshold")
    # `at_least` renders the producer's `at_window_edge` hedge: a
    # streak reaching the edge of the retention window has an unknown
    # true length, and restating it as exact would be a small
    # dishonesty.
    at_least = "at least " if nudge.get("at_window_edge") else ""
    plural = "day" if days == 1 else "days"
    action = truncate_at_word(str(nudge.get("next_action") or ""), NEXT_ACTION_CHARS)
    return Judgement(
        surface="projects_attention",
        title=f"Project {name} next action idle",
        message=(
            f"{name}'s next action has stood unchanged for "
            f"{at_least}{days} {plural} (nudges after "
            f"{threshold}): {action}"
        ),
        severity=_nudge_severity(nudge),
        details={
            "project": name,
            "days_unchanged": days,
            "threshold_days": threshold,
            # The full text, uncut: the message is what had to compress.
            "next_action": nudge.get("next_action"),
            "next_action_source": nudge.get("next_action_source"),
            "since": nudge.get("since"),
            "unchanged_scans": nudge.get("scans"),
            "at_window_edge": nudge.get("at_window_edge"),
            "severity_source": "estate",
        },
    )


def _nudge_rollup(nudges: list[dict[str, Any]], max_rows: int) -> Judgement:
    """One row for all of them, at the loudest rung it swallows."""
    projects = sorted(str(nudge["project_name"]) for nudge in nudges)
    severity = max(
        (_nudge_severity(nudge) for nudge in nudges),
        key=lambda level: SEVERITY_ORDER.get(level, 0),
        default=DEFAULT_SEVERITY,
    )
    return Judgement(
        surface="projects_attention",
        title=NUDGE_ROLLUP_TITLE,
        message=(
            f"{len(nudges)} projects have a stated next action that has stood "
            "past its nudge threshold. That many at once is the estate's "
            "streak query or its idle_nudges settings rather than that many "
            "abandoned commitments. See details.projects."
        ),
        severity=severity,
        details={
            "projects": projects,
            "nudge_count": len(nudges),
            "max_rows": max_rows,
            "days_unchanged": {
                str(n["project_name"]): n.get("days") for n in nudges
            },
            "severity_source": "estate",
        },
    )


def _nudge_severity(nudge: dict[str, Any]) -> str:
    """The producer's rung, or the default if it is not one of the three.

    ``alerts`` has a CHECK constraint on severity, so a producer typo
    reaching the insert is a ``CheckViolationError`` that takes the whole
    run's transaction with it — the failure ``BaseAgent._execute``'s
    per-service savepoints exist to contain, arriving here as data.
    """
    severity = nudge.get("severity")
    return severity if severity in SEVERITY_ORDER else DEFAULT_SEVERITY



# --- the audit -----------------------------------------------------------


def judge_audit_invariants(payload: dict[str, Any], max_age_hours: float) -> list[Judgement]:
    """The conformance audit's own numbers — never its findings.

    Rule 3 of the module docstring is the whole design of this function.
    ``findings_total`` is 10 today and 8 of them are stale collation
    versions, which :mod:`sysadmin.monitor.collation` already holds eight
    open rows for; a rule on the total would announce this service's own
    alerts a second time through a different producer.  It is reported in
    ``details`` on the age judgement so a reader has the number without
    an alert attached to it.

    ``checks_errored`` is the one that matters and reads as the quiet
    opposite of ``findings_total``: a check that errored produced no
    finding, so the audit's clean-looking result for that dimension is
    **unjudged rather than clear** — ``ports_checked``'s rule, arriving
    from the estate's side.

    **It said "nothing looked" until 2026-09-09, and that was a claim
    about a cause this payload cannot carry.**  Estate ADR-0140 (their
    message ``56752625``) retired check 11's two file-level codes, so a
    ``settings.json`` that is present, readable and not valid JSON now
    sets ``CheckResult.error`` instead of filing a finding — the file
    *was* read and *is* broken, and the sentence said nobody looked.
    This family fires at :data:`DEFAULT_SEVERITY`, which is exactly this
    box's ``tray.notify_min_severity``, so the wrong sentence would have
    become audible on the first 05:00 run after their commit.

    Three rules replaced it, two of them the opposite of the obvious
    implementation and all three settled by driving the producer rather
    than by reading it:

    1. **No field discriminates the cause, so none is invented.**  The
       obvious fix is to classify the error, and ``inputs`` is what one
       reaches for.  It cannot: their ``run_check`` sets
       ``result.inputs["settings_file"]`` **before** its first early
       return, deliberately, so an errored check says which file it
       could not use as readily as a clean one says what it compared
       against.  Driven 2026-09-09 through ``CheckResult.as_summary()``,
       the arm that read the file and found it broken and the arm that
       could not open it at all are **byte-identical outside the prose**
       — same ``status``, same ``findings``, same ``inputs``.  The
       summary has four keys and only ``error`` says why.

    2. **So the reason is named, because the producer names it.**  That
       string was already fetched here and read for its *truthiness*
       alone — ``SNAG-UNITS-004``'s defect, under-reading a field the
       producer had already filled in, and
       :func:`judge_queue_invariants` rule 4 one surface over.  Splitting
       it to recover a cause is refused for the reason
       :mod:`sysadmin.monitor.collation` refuses it: it is free prose the
       estate owns and reworded on the day this was written (they took
       ``str(exc)`` into it under ADR-0140 §5), so a parse of it would be
       a second implementation of a derivation that is not ours.

    3. **What survives is the structural claim, which holds for every
       cause.**  The comparison did not happen — their own words — so the
       dimension's zero is not evidence.  That is true of a file nobody
       could open, a file that would not parse, and a hooks directory
       that declares nothing, which is what makes it the sentence to
       keep.

    **``error`` is unreachable against today's producer**, unlike the
    scan's, and the asymmetry is worth stating because the two surfaces
    otherwise read as the same shape.  ``audit_runs.error`` is a column
    ``_record`` never populates: it builds ``AuditRun`` with no
    ``error=``, and the one path that sets ``AuditOutcome.error`` is
    ``_record`` itself raising, which writes no row at all.  Live: 0 of
    22.  So an audit that cannot record is invisible on this surface and
    arrives as staleness instead — kept for the same reason as the
    scan's unfinished branch, and named so a reader does not read its
    silence as health.
    """
    out: list[Judgement] = []
    last = payload.get("last_audit")

    if not last:
        return [
            Judgement(
                surface="audit_invariants",
                title="Estate audit never ran",
                message=(
                    "The estate's conformance audit has no run on record. "
                    "Check estate-manager-audit.timer."
                ),
                details={"audits_total": payload.get("audits_total", 0)},
            )
        ]

    age = last.get("age_seconds")
    if age is not None and age > max_age_hours * 3600:
        out.append(
            Judgement(
                surface="audit_invariants",
                title="Estate audit stale",
                message=(
                    f"The last conformance audit started {_hours(age)} ago "
                    f"(threshold {max_age_hours:g}h). Port-registry drift, "
                    "closed seams and pointer rot are unobserved until it "
                    "runs."
                ),
                details={
                    "age_seconds": age,
                    "max_age_hours": max_age_hours,
                    "run_type": last.get("run_type"),
                    "verdict": last.get("verdict"),
                    # Reported, never judged — see the module docstring.
                    "findings_total": last.get("findings_total"),
                },
            )
        )

    errored = last.get("checks_errored") or 0
    if errored:
        checks = last.get("checks") or {}
        reasons = {
            name: str(check["error"])
            for name, check in sorted(checks.items())
            if isinstance(check, dict) and check.get("error")
        }
        failed = list(reasons)
        if failed and len(failed) <= ERRORED_REASONS_LISTED:
            named = " ".join(
                f"{name} reported: {truncate_at_word(text, CHECK_ERROR_CHARS)}."
                for name, text in reasons.items()
            )
        else:
            named = (
                f"({', '.join(failed) or 'unnamed'}). The reasons are the "
                "producer's own and are in details.check_errors."
            )
        out.append(
            Judgement(
                surface="audit_invariants",
                title="Estate audit checks errored",
                message=(
                    f"{errored} of {last.get('checks_run', '?')} audit checks "
                    f"errored. A check that errored filed no findings because "
                    f"it did not complete, so a clean-looking dimension there "
                    f"is unjudged rather than clear. {named}"
                ),
                details={
                    "checks_errored": errored,
                    "checks_run": last.get("checks_run"),
                    "errored_checks": failed,
                    # Whole, however many there are and however long they
                    # run — the message's two caps are about a
                    # notification body and this is not one.
                    "check_errors": reasons,
                },
            )
        )

    if last.get("publish_error"):
        out.append(
            Judgement(
                surface="audit_invariants",
                title="Estate audit publish failed",
                message=(
                    "The audit ran but could not publish its findings to "
                    f"estate/audit/…: {last['publish_error']}. The findings "
                    "are still served at :8400/api/audit/findings."
                ),
                details={"publish_error": last["publish_error"]},
            )
        )

    if last.get("error"):
        out.append(
            Judgement(
                surface="audit_invariants",
                title="Estate audit failed",
                message=f"The last conformance audit recorded: {last['error']}",
                details={"error": last["error"]},
            )
        )

    return out


#: The estate's port registry, judged by :func:`judge_audit_findings`.
PORTS_CHECK = "ports"

#: The estate's hook wiring, judged by :func:`judge_audit_wiring`.
#:
#: Admitted 2026-08-30 by :doc:`ADR-0006 </adr/0006-wiring-joins-ports>`,
#: answering estate-manager's message ``8462bcc5`` and their ADR-0068 §4.
WIRING_CHECK = "wiring"

#: The audit checks whose findings this repository speaks for, each
#: mapped to **the producer's own severity that it speaks for**.
#:
#: Checks are named explicitly rather than filtered on severity, and the
#: difference is not cosmetic: the estate's ``collation`` findings are
#: the family :mod:`sysadmin.monitor.collation` already raises here — the
#: exact double-count rule 3 forbids — and ``pointers``/``seams`` are
#: conformance breaches inside *other* repositories, which belong to
#: their own ADR processes.
#:
#: **``docs`` was put to this test on 2026-09-12 and refused**, and the
#: refusal is written down because a consumer that declines to judge a
#: published finding with nothing recording the decision is
#: ``SNAG-CFG-001``'s shape — the argument the ``info`` codes below
#: already get.  estate-manager's message ``03bcaf7c`` (their ADR-0163)
#: measured that rule 3's *"directed to those repositories' own ADR
#: processes"* reaches nobody where a repository has no sessions, and
#: asked nothing; the premise is corrected in rule 3 and the check is
#: **not** admitted.  Clause 1 of the ownership test fails outright:
#: ``ml/Athenaeum/HANDOFF.md`` belongs squarely to ``ml/Athenaeum``,
#: where a port belongs to no repository and
#: ``~/.claude/settings.json`` belonged to none when ``wiring`` was
#: admitted.  Judging it here would make this service a second owner of
#: another repository's conformance, which is the defect rule 3 exists
#: to prevent, and it would scale: ``docs`` files per repository, so the
#: population is every repository on the box rather than a subject
#: nobody owns.  The clause that *does* hold — nobody says it at all —
#: is the last one, and it decides only when the earlier ones are
#: already satisfied; a single surviving clause is a reason to fix the
#: **carrier**, which is ``SNAG-DOCS-022``, not a reason to move the
#: judgement.  Note which way the severity points: ``docs`` emits
#: ``breach``, so a filter admitting checks on rung alone would have
#: taken it silently — the second job a scalar acquired, one check over.
#:
#: **``manifests`` was refused on 2026-09-25 for the same clause, and it
#: is judged anyway — off another surface** (``SNAG-SVC-007``, the
#: owner's decision). A ``.project.yaml`` belongs to its repository
#: exactly as a ``HANDOFF.md`` does, so admitting check 14 here would be
#: ``docs``' refusal reversed with no argument. What differs is that the
#: same fact is already published on ``GET :8400/api/projects/attention``
#: as ``refused_manifests``, and that surface has carried per-repository
#: judgements since Session 45, so :func:`judge_attention` speaks for it
#: without reinterpreting this test. Judging both would be two rows for
#: one fault. What is given up is check 14's coverage figures, which
#: tell a clean walk from one that could not look; the audit having
#: *run* is still :func:`judge_audit_invariants`'.
#:
#: **This was two scalars until 2026-08-30 and the pair had gone wrong in
#: two directions at once.**  It was written against a four-check audit
#: in which *every* check emitted ``breach``, so a single
#: ``JUDGED_AUDIT_SEVERITY`` was unambiguously a deference to the
#: producer's rung.  The audit runs many more checks now, at three rungs
#: (their ``estate_service/audit/agent.py`` numbers them; the live count
#: is ``last_audit.checks_run`` on ``GET :8400/api/audit/invariants``.
#: **The count is no longer restated here.** This sentence read
#: *thirteen* until 2026-09-25, when check 14 ``manifests`` landed
#: (estate ADR-0201) — the second time it went stale, after estate
#: message ``00b631ec``, and the first time since it was named *the
#: only live restatement left in this tree*. So it was retired rather
#: than refreshed, as the four others in code and tests were on
#: 2026-09-13, and **no live restatement of the total remains in this
#: tree**. The dated records were kept, because a measurement stamped
#: with its date cannot drift and a live cardinality can: an ADR's
#: evidence, session blocks, fixed-snag measurements, a shell script's
#: reason block and a fixture's provenance note. The claim in bold is
#: refutable by one ``grep``, which is the guard this class gets: a
#: live comparison against ``checks_run`` would fail closed on a dead
#: 8400 (``SNAG-DOCS-030``)), and that
#: constant had quietly acquired a second job nobody argued for:
#: it was also a check filter.  So admitting a second check by name alone
#: would have shipped green and inert — ``wiring`` emits no ``breach`` at
#: any code (their ADR-0067 §4 refuses one, because a breach floors the
#: board's grade through an instrument built for a different rule) — and
#: widening the severity globally would have re-imported ``ports``'
#: ``claimed_but_silent``, which is availability and already has an owner
#: on this box.  A mapping is the only shape in which both stay true, and
#: it is why the answer to *"does ``wiring`` join ``ports``?"* could not
#: be a one-word yes.
#:
#: **What admits a check is not severity but ownership**, and the test is
#: the one this constant has always applied: the subject belongs to no
#: repository, it is estate-wide by construction, the estate may not
#: alert (it files findings and never acts), this service is the only
#: party on this box permitted to speak, and this service raises nothing
#: about the subject itself — so the alternative to judging it here is
#: that nobody says it at all.  A port satisfies every clause.
#:
#: ``~/.claude/settings.json`` satisfied every clause on 2026-08-30 and
#: **satisfies four of six on 2026-09-08**.  Two moved on one day, both
#: by estate ADR-0132: the file is no longer *in no repository at all* —
#: it is a symlink into ``~/projects/dotfiles``, registered
#: ``status: active`` — and the estate may no longer *only own the hook
#: script*, because it may now write this file's ``hooks`` key.  What did
#: not move is the clause that decides: re-measured 2026-09-08, this
#: module is still the only consumer of ``GET /api/audit/findings``
#: outside the estate's own publisher, and ``dotfiles`` carries
#: ``docs/roadmap/`` and no ``docs/adr/`` — so the alternative to judging
#: it here is still that nobody says it at all.  The check therefore
#: stays judged, and **half of it stopped being pulled**: the two codes
#: taking no statement of the estate's as input are read locally by
#: :mod:`sysadmin.estate.hook_wiring`, and the two comparing the estate's
#: declarations against the file are still theirs.  Which half went, and
#: why moving the whole check would have restored nothing, is
#: ``docs/adr/0008-the-file-half-of-the-wiring-check.md``.
#:
#: **``pointers`` was proposed and refused on 2026-09-27** (estate message
#: ``d93a1882``, a recommendation).  Its minter half fails the first
#: clause as ``docs`` does: the subject is estate-manager's *own* snag
#: list and the remedy a marker in their entry.  And every finding it can
#: file is opened by a write *here* — the estate mints above every
#: ``SNAG-ESTATE-*`` id this repository holds — so judging it would be
#: this service alerting on its own conduct.  The speaker is
#: ``tests/test_snag_estate_series_is_closed.py`` instead, at the only
#: source that can cause it: ``docs/adr/0015-pointers-has-an-owner-and-the-cause-is-here.md``.
JUDGED_AUDIT_CHECKS: dict[str, str] = {PORTS_CHECK: "breach", WIRING_CHECK: "warn"}

#: The producer's own severity for the ``ports`` check, used as its filter.
#:
#: The same deference :func:`judge_attention` gives a nudge's rung: the
#: estate computed it against the contract it owns, and a second opinion
#: here would be two implementations of one policy.
#:
#: **Their ``ports`` check emits six codes across three rungs since
#: 2026-09-13, and this comment said four until then and two until
#: 2026-08-27.**  The two added, both announced before the commit that
#: carried them: ``claimed_by_an_unregistered_tree`` at ``breach``
#: (message ``16d3a757``, their ADR-0166 — a claimed port whose holder
#: works out of a directory under ``~/projects`` in no registry tree),
#: which **is** judged here because it shares this constant's rung; and
#: ``claimed_by_more_than_one_row`` at ``warn`` (message ``183f43f7``,
#: their ADR-0168), which is not, and whose subject this repository
#: already serves as ``duplicate_claim`` under
#: ``GET /api/units/actions``.  The enumeration below is the 2026-08-27
#: reading and is kept because its *arguments* are unchanged; what
#: follows applies to the four it names.  Re-read off their
#: ``checks/ports.py`` rather than remembered: ``breach`` for
#: ``unclaimed_listener``, a *live listener with no registry row* — "the
#: registry being wrong, and it is how two projects end up guessing the
#: same number"; ``warn`` for ``claimed_but_silent``; and ``info`` for
#: both ``dormant_but_listening`` and ``claimed_tool_default``.  The
#: omission was not today's branch going stale — ``dormant_but_listening``
#: has been theirs since 2026-08-13, so the enumeration was incomplete the
#: day it was written, which is why it is now dated and sourced.
#:
#: Only ``breach`` is judged, and each exclusion has its own reason.
#: ``claimed_but_silent`` is **availability**, and availability on this
#: box already has an owner: ``services.yaml`` plus the sysadmin agent's
#: ``% unreachable`` family.  Judging it would make this agent a second
#: owner of that lifecycle, the defect this package's docstrings name
#: three times over.
#:
#: **The overlap that exclusion avoids had already arrived, and this
#: comment placed it in the future until 2026-09-13**
#: (``SNAG-PORT-007``).  It read: *that the one live* ``warn`` *today
#: (port 3300, venture-assistant's frontend) happens not to overlap is
#: luck rather than design — its registry row reads "unit to follow", so
#: the overlap arrives on the day that unit ships.*  estate-manager
#: measured their own 430 audit runs to 2026-09-13 by presence
#: **streak** rather than by finding — the unit that matters, because
#: this judge raises on appearance and resolves on clearance:
#: ``claimed_but_silent`` was raised **27** times across 7 ports, 26 of
#: them self-clearing, and **23 of the 27 are on ports ``services.yaml``
#: already carries a ``port:`` entry for** — 8080, 8500, 3100 and 3200.
#: The overlap was on four ports the day the clause was written; 3300 is
#: simply not one of them.
#:
#: **And 19 of the 27 are one event, which is the half a corrected
#: number would have lost.**  They are port 8080 alone, and its streak
#: *starts* are identical to all 19 of ``8083:dormant_but_listening``'s
#: — the estate's own GPU arbiter stopping ``venture-chat.service``
#: (:8080) and starting ``venture-chat-large.service`` (:8083) on a
#: lease grant, and reversing it on release.  So most of the excluded
#: family is that queue working rather than anything being unavailable,
#: and an overlap is the **reason** to exclude rather than a reason to
#: reconsider.  The argument above is untouched — it turns on the
#: second-owner rule and holds whether or not the two populations meet.
#: Only the aside was wrong, and it was wrong in the direction that made
#: the exclusion look incidental.
#:
#: Received as estate message ``84d72698``, which says in its own first
#: sentences that the measurement was taken while deciding whether to
#: recommend judging ``ports`` below ``breach``, and is evidence
#: **against** doing so; their ADR-0170 refuses to send that
#: recommendation and asks nothing here.  The streak arithmetic is
#: theirs and is not re-taken on this side — no application reads
#: another application's database.  What *was* checked here is the local
#: half: ``GET :8400/api/audit/findings`` still shows 3300 as the one
#: live ``warn``, ``services.yaml`` does not carry it, and all four
#: ports they name are in this repository's declared set.
#:
#: The two ``info`` codes are **advisory by request, and the request was
#: this repository's**.  ``claimed_tool_default`` exists because
#: ``SNAG-ESTATE-004`` was delegated to them on 2026-08-14 asking for
#: exactly ``SEVERITY_INFO`` — "advisory, not ``warn``, because it has not
#: collided and the remedy is a port move, which is work rather than a
#: correction" — and they built it that way (their ADR-0055, commit
#: ``8f8821d``).  Raising an alert here for a rung this repository asked
#: for would be a second opinion on a policy it wrote itself, and ``info``
#: is below ``tray.notify_min_severity`` on this box in any case, so a
#: judged row would be a silent one.  Written down rather than left as a
#: silence: a consumer that declines to judge a published finding with
#: nothing recording the decision is ``SNAG-CFG-001``'s shape, which is
#: the reason this paragraph exists at all.
#:
#: **Derived from the mapping, never written beside it** — the rule
#: ``journal.max_priority_for`` applies to ``PRIORITY_MAP``.  The name
#: survives because this paragraph is the argument for *why* ``ports`` is
#: filtered at ``breach``, and an argument is worth reading at the point
#: of use; the value is stated once, in :data:`JUDGED_AUDIT_CHECKS`.
JUDGED_AUDIT_SEVERITY = JUDGED_AUDIT_CHECKS[PORTS_CHECK]

#: The rung a breach gets when the sweep attributes its port to a
#: transient session scope — an editor's dev server rather than a
#: service.
#:
#: **Derived, not picked.**  ``info`` is the only rung below
#: ``tray.notify_min_severity`` on this box, which is the whole
#: requirement: the row must stay in ``GET /api/sysadmin/alerts`` and
#: leave the notification path.  It is the same lever
#: :mod:`sysadmin.projects.nudges` documents for its 7-day rung and for
#: the same reason — audibility is the tray's decision and this module
#: only chooses which side of it to sit on.  A second knob here would be
#: a threshold nothing else on the box obeys.
TRANSIENT_HOLDER_SEVERITY = "info"


def judge_audit_findings(
    payload: dict[str, Any],
    max_rows: int,
    attribution: Any = None,
) -> list[Judgement]:
    """The audit's port findings — the one family this repository speaks for.

    Rule 3 said the estate's findings are not this repository's alerts,
    and it is **narrowed rather than reversed** here.  Its two reasons
    both still hold and both still exclude what they excluded: the
    collation findings are this service's own alerts arriving by a second
    producer, and ``pointers``/``seams`` are other repositories'
    conformance.  Neither reason reaches ``ports``, which is nobody's
    repository — and the estate may not alert about it, so the choice was
    never "who speaks" but "does anyone".

    It did not, and the cost is already measured on the other side of the
    same seam.  ``GET /api/units/status`` classified both PersonalAssistant
    units ``orphaned``, correctly and in plain English, five days before
    anyone looked while they restart-looped 52,178 times.  A finding that
    is complete, correct, machine-readable and unread is the shape Session
    46 spent itself removing, and an audit that files into a surface
    nothing judges reproduces it one layer up.

    Five rules, three of them the opposite of the first draft.  The
    fifth sits after the ``attribution`` paragraph rather than before
    it, because it is the first rule in this module that *reads* the
    attribution instead of merely carrying it:

    1. **One row per port, with the port in the title.**  Session 46's
       rule: ``Unmonitored systemd units: 17 findings`` was open, accurate
       and unread for five days because a roll-up cannot name anything,
       and a shared title means one fault masks the next behind the tray's
       ``{severity}:{title}`` fingerprint.

    2. **Until the count says the fault is the registry itself.**  Above
       ``max_rows`` this emits one roll-up naming the ports in
       ``details``, which looks like the mistake rule 1 just forbade and
       is its complement: six simultaneous unclaimed listeners is not six
       faults, it is the table having been moved, truncated or
       re-formatted, and six toasts would train the reader to dismiss the
       family before it had said anything true (``SNAG-UNITS-002``'s
       argument for not shipping fifteen rows).  The estate guards the
       *empty* parse on its side and errors rather than reporting zero
       findings; a partial parse is the gap that leaves.

    3. **The port comes from ``detail['port']``, never from ``subject``.**
       ``subject`` is producer-written prose (``"port 3300"`` today) and
       rule 2 keeps variable text out of titles.  A port number is not
       the free text that rule is about — two unclaimed ports are two
       faults and deserve two rows, unlike one dead seam spelled with two
       exception classes — but the *integer* is stable where the sentence
       around it is not.  A finding whose port will not parse is skipped
       rather than titled from the sentence, because the fallback is
       precisely the forkable title.

    4. **The title carries no ``code``.**  ``unclaimed_listener`` is the
       only ``breach`` the ports check emits today, and a title built from
       the code would fork the row the day a second one is added for the
       same port.  The producer's own ``summary`` is the message, so its
       wording can change without moving the identity.

       ``details['code']`` is read for that day and is **``None`` on
       every payload the estate can serve today** — measured, not
       assumed (Session 54).  ``Finding.code`` is a real field on the
       producer's dataclass, folded into ``fingerprint`` — as its last
       ``:``-separated segment for every check but ``wiring``, which
       appends an ``aspect`` after it since their ADR-0102 — and then
       dropped: ``AuditFinding`` has no
       ``code`` column and the findings route publishes none.  It is
       ``SNAG-ESTATE-002``'s shape one surface over — a value the
       producer computes and the wire discards — and it is filed as
       ``SNAG-ESTATE-006`` rather than worked around here, because the
       only workaround available is splitting ``fingerprint``, which is
       this repository parsing a format the estate owns.  Meanwhile
       ``details['fingerprint']`` carries it where a human can read it.
       ``tests/test_estate_surface_payloads.py`` asserts the absence, so
       the day the estate publishes ``code`` the suite says so and this
       line stops being true by itself.

       The two rules together also make a same-title collision possible
       in principle: two ``breach`` codes for one port are two findings
       and one title.  That is the *agent's* problem rather than this
       module's — a judgement list is allowed to hold two rows the
       lifecycle must merge — and ``EstateJudgeAgent._execute`` now
       counts a title as taken the moment it raises it.

    **``attribution`` is Session 26c's half, and it is the answer to
    the question this family could not previously ask.**  A breach says
    *"port 3300 is listening and no row claims it"* and stops short of
    the holder — which is the sentence a reader has to go and resolve by
    hand before they can do anything.  This paragraph read *"the estate's
    check runs ``ss`` deliberately without ``-p``"* until 2026-09-13;
    their ADR-0166 added ``-p`` and joins the pid to ``/proc/<pid>/cwd``,
    resolving a registry **tree**, which is a different answer from a
    unit and is why the sentence below still holds.  The unit sweep already reads
    ``/proc/<pid>/cgroup`` for every listener, so the holder is a
    lookup rather than a second subprocess.  Two rules: it is added to
    ``details`` and **never to the title or the message**, because the
    identity of this row belongs to the producer and a holder that
    changes between sweeps must not fork it; and it carries
    ``observed_at``, since the sweep runs six-hourly and the judge
    hourly, so the attribution can legitimately be five hours older
    than the breach it annotates.  Absent attribution changes nothing —
    the family behaves exactly as it did before, at ``warning``.

    5. **A transient holder is quietened, never suppressed.**  The only
       two rows this family has ever produced are Alfred dev servers
       launched from an editor — ``uvicorn --reload`` on 8110 and
       ``nuxt dev`` on 3110, both in ``app-code-oss-26348.scope``,
       standing since 2026-08-16.  The estate's finding is *literally
       correct*: no registry row claims either port.  The remedy is the
       half that does not apply, because an editor's dev server is not
       a service the next project could collide with and it leaves when
       the window closes.

       So such a breach is raised at :data:`TRANSIENT_HOLDER_SEVERITY`
       rather than dropped.  **Dropping it was the obvious
       implementation and is wrong for this family's founding reason**:
       Session 26b-A exists because a ports breach was detected,
       correct, machine-readable and never said out loud, and a
       consumer that silently declines to judge a published finding
       rebuilds precisely that — with the extra property that nothing
       records the decision, which is ``SNAG-CFG-001``'s shape.
       Quietening keeps the row in ``GET /api/sysadmin/alerts`` and
       takes it out of the notification path; the roll-up takes the
       loudest rung it swallows (Session 52's rule), so one real breach
       among six dev servers still speaks.

       What this removes is a *recurrence*, not a single toast.  The
       tray clears ``notified_this_episode`` only when a
       ``{severity}:{title}`` pair is absent from a poll, so closing the
       editor resolved both rows and re-opening it raised two fresh
       ``warning`` rows with fresh fingerprints — two toasts per
       development session, indefinitely, and one restatement per row
       per day in between since ``reminder_hours`` landed in Session 53.

       **The quietening is only as good as the attribution's age, and it
       says so.**  The sweep runs six-hourly and this agent hourly, so a
       dev server started inside a sweep window is unattributed, reads
       as an ordinary breach and is raised at ``warning``.  Accepted
       rather than fixed: the alternative is running ``ss`` here, which
       ``EstateJudgeAgent._attribution`` refuses for the reason it
       states — two answers to one question at two moments, with neither
       surface saying which it used.  Filed as ``SNAG-ESTATE-009``.

       Note the shape of the defect this fixed, which was **not** that
       the signal was missing.  :attr:`Listener.transient` has named
       these listeners since Session 26c; ``PortReport.unit_ports``
       dropped them for its own consumer's correct reason and
       ``unattributed_ports`` never held them (a session scope *is*
       attributed), so the port fell out of the stored blob entirely and
       ``holder`` came back ``None`` — indistinguishable here from
       5432's genuine unattributability.  That is ``ports_checked``'s
       rule one layer down: zero-because-clean must not be served as
       zero-because-blind.

    ``standing_days`` and ``runs_observed`` are carried through because
    the estate computes them and this module owns no clock — the same
    reason every age here arrives in the payload.  ``age_truncated``
    marks a first-seen at the retention edge, so ``standing_days`` is a
    lower bound, the rule ``at_window_edge`` already applies on
    ``/api/projects/next``.
    """
    findings = payload.get("findings")
    if not isinstance(findings, list):
        return []

    breaches: list[tuple[int, dict[str, Any]]] = []
    for finding in findings:
        if not isinstance(finding, dict):
            continue
        if finding.get("check") != PORTS_CHECK:
            continue
        if finding.get("severity") != JUDGED_AUDIT_SEVERITY:
            continue
        port = _port_of(finding)
        if port is None:
            continue
        breaches.append((port, finding))

    if not breaches:
        return []

    breaches.sort(key=lambda pair: pair[0])
    ports = [port for port, _ in breaches]
    # Looked up once and shared by both branches: the roll-up needs the
    # same holders the per-port rows would have carried, and computing
    # them twice is two statements about one observation.
    holders = {
        port: (attribution.of(port) if attribution is not None else None)
        for port in ports
    }
    # What the sweep *knew*, beside who it named. Read off the same
    # object in the same call as `holders`, so the two cannot disagree
    # about one observation — the reason `holders` is looked up once and
    # shared by both branches, applied to the second question.
    readings = {port: _reading_of(attribution, port) for port in ports}

    if len(breaches) > max_rows:
        return [
            Judgement(
                surface="audit_findings",
                title="Estate port registry breach",
                severity=_rollup_severity(holders.values()),
                message=(
                    f"{len(breaches)} ports are listening with no row in the "
                    "estate's port registry. That many at once is the registry "
                    "itself being wrong — moved, truncated or re-formatted — "
                    "rather than that many services. Check "
                    "estate-manager/docs/guides/monitorable-project.md against "
                    "the audit at :8400/api/audit/findings."
                ),
                details={
                    "ports": ports,
                    "breach_count": len(breaches),
                    "max_rows": max_rows,
                    # Keyed by the port *as a string*. JSONB keys are
                    # strings, so an int-keyed dict comes back from the
                    # database with string keys and a consumer comparing
                    # against ``details['ports']`` would silently miss
                    # every one. Written that way here rather than
                    # discovered on a read.
                    "holders": {
                        str(port): holder
                        for port, holder in holders.items()
                        if holder is not None
                    },
                    # Every port, unlike `holders` — a reading is never
                    # absent, so filtering it would be the collapse it
                    # exists to remove, one branch over.
                    "attribution": {str(port): r for port, r in readings.items()},
                },
            )
        ]

    return [
        Judgement(
            surface="audit_findings",
            title=f"Estate port {port} registry breach",
            message=_breach_message(port, finding),
            details={
                "port": port,
                "code": finding.get("code"),
                "fingerprint": finding.get("fingerprint"),
                "standing_days": finding.get("standing_days"),
                "runs_observed": finding.get("runs_observed"),
                "age_truncated": finding.get("age_truncated"),
                "first_seen_at": finding.get("first_seen_at"),
                "audit_summary": finding.get("summary"),
                "holder": holders[port],
                "attribution": readings[port],
            },
            severity=_breach_severity(holders[port]),
        )
        for port, finding in breaches
    ]


def _reading_of(attribution: Any, port: int) -> dict[str, Any]:
    """What the stored sweep knew about this port — always a record.

    **The sixth rule, and it moves no rung.**  ``holder`` is ``None``
    for four different reasons and this says which: the sweep held a
    unit, held a session scope, *saw the port and could not name it*, or
    never saw it at all.  Until 2026-08-29 the last two were one answer,
    so a breach raised on a sweep that predates its listener read
    exactly like one the sweep had looked straight at — which is
    ``SNAG-ESTATE-009``'s claim of indistinguishability, and the honest
    annotation the entry has said it ships since Session 57 without
    having it.  ``details['holder']['observed_at']`` cannot carry the
    evidence's age when ``holder`` is ``None``, which is precisely the
    case that needed it.

    **It is an annotation and deliberately not a rung.**  Quietening an
    unattributed breach because the sweep predates it was considered and
    refused on correctness rather than cost, which is what separates it
    from the entry's two standing refusals.
    :meth:`~sysadmin.estate.agent.EstateJudgeAgent._attribution` fails
    **open** in writing — "the enrichment is not allowed to become a
    dependency of the alert" — and making absence of evidence quieten
    inverts that: ``observe_listeners`` failing returns no listeners at
    all, so *every* port would read unswept and the whole family would
    drop below ``tray.notify_min_severity``.  A ports breach detected,
    correct, machine-readable and never said out loud is this family's
    founding defect (Session 26b-A), and that would rebuild it at full
    scale as the fix for a seven-hour window.  It would also be a guess
    :func:`~sysadmin.units.ports.attribution_from_blob` already refuses
    in a milder form, where a port held by two units is *dropped* rather
    than attributed to whichever sorted first.

    Duck-typed for the reason :func:`_breach_severity` is: this module
    holds no clock and no configuration, and an attribution is whatever
    the agent read.  An absent one is answered by an **empty**
    :class:`~sysadmin.units.ports.PortAttribution` rather than by a
    string written here, because "nobody supplied evidence" and "the
    stored sweep cannot answer" are the same fact and a second spelling
    of ``unknown`` in this module is ``SNAG-DB-003``'s shape — two
    statements of one vocabulary, free to drift in the direction nobody
    notices.  The import is function-local so this module's dependencies
    at import time are unchanged; the path is unreachable in production
    in any case, since ``_attribution`` returns an empty attribution
    rather than ``None`` when there is no stored sweep.
    """
    reader = getattr(attribution, "reading", None)
    if callable(reader):
        return reader(port)

    from sysadmin.units.ports import PortAttribution

    return PortAttribution().reading(port)


def _breach_severity(holder: Any) -> str:
    """``info`` for a breach held by a session scope, else ``warning``.

    Reads the holder dict rather than re-deriving transience from the
    unit name here.  A second ``endswith(".scope")`` test in this module
    would be a second definition of what "transient" means, and the two
    would drift in the direction nobody notices — the argument
    ``COLLISION_KINDS`` makes for living in :mod:`sysadmin.units.ports`
    rather than in its agent.
    """
    if isinstance(holder, dict) and holder.get("transient"):
        return TRANSIENT_HOLDER_SEVERITY
    return DEFAULT_SEVERITY


def _rollup_severity(holders: Iterable[Any]) -> str:
    """The loudest rung the roll-up swallows — Session 52's rule.

    Collapsing rows must not also quieten them: six dev servers and one
    genuine unclaimed listener is one row that still has to be heard,
    and taking the quietest (or the first) would make the fix for noise
    the reason the one entry that earned a toast never got one.
    """
    return max(
        (_breach_severity(holder) for holder in holders),
        key=lambda level: SEVERITY_ORDER.get(level, 0),
        default=DEFAULT_SEVERITY,
    )


def _port_of(finding: dict[str, Any]) -> int | None:
    """The port a finding is about, or ``None`` if it cannot be trusted.

    Accepts the int the estate's ``ports`` check writes and the digit
    string a JSON round trip through a looser producer could yield;
    refuses everything else, including a port recoverable only by
    splitting ``subject``.  See rule 3.
    """
    detail = finding.get("detail")
    if not isinstance(detail, dict):
        return None
    port = detail.get("port")
    if isinstance(port, bool):
        return None
    if isinstance(port, int):
        return port
    if isinstance(port, str) and port.isdigit():
        return int(port)
    return None


def _breach_message(port: int, finding: dict[str, Any]) -> str:
    """The producer's sentence, with how long it has stood appended.

    The summary is taken verbatim rather than rewritten: the estate owns
    the ``ports`` contract and its wording explains the fault better than
    a paraphrase that has to be kept in step with it.
    """
    return _with_standing(
        str(finding.get("summary") or f"port {port} is listening unclaimed"), finding
    )


def _with_standing(summary: str, finding: dict[str, Any]) -> str:
    """``summary``, plus how long the producer says it has stood.

    Shared by both audit families rather than copied into the second
    one.  The rule it encodes is not about ports: a first sighting is
    stamped ``standing_days: 0.0`` by the estate, and *"Standing 0
    days"* is true, reads as a rounding artefact, and says nothing the
    row's own ``created_at`` does not.  That was found by driving the
    real producer (Session 45) and applies to every finding it ages.
    """
    standing = finding.get("standing_days")
    if not isinstance(standing, (int, float)) or isinstance(standing, bool):
        return summary
    days = f"{standing:.1f}".rstrip("0").rstrip(".")
    if days in ("0", ""):
        return summary
    edge = " at least" if finding.get("age_truncated") else ""
    return f"{summary}. Standing{edge} {days} days."


# --- the audit's hook wiring ---------------------------------------------


def judge_audit_wiring(payload: dict[str, Any]) -> list[Judgement]:
    """The audit's hook-wiring findings — the second family, and the last.

    **Admitted 2026-08-30, and the admission is narrow**: see
    ``docs/adr/0006-wiring-joins-ports.md``, which answers
    estate-manager's message ``8462bcc5`` and their ADR-0068 §4.  Their
    argument is that every clause of :data:`JUDGED_AUDIT_CHECKS`' test
    transfers from a port to ``~/.claude/settings.json``, and on
    2026-08-30 it did — the file was in no repository at all, it carries
    the hook entries binding all thirteen, the estate may not alert, only
    the owner could repair it (their ADR-0024), and they measured on
    2026-08-29 that
    **nobody says it at all**: no code in any repository under
    ``~/projects`` reads ``estate/audit/findings/{check}``, and the one
    consumer of ``GET /api/audit/findings`` was this module, scoped out
    by a single string.

    So this is Session 26b-A's founding defect, one check over: a
    finding that is detected, correct, machine-readable and never said
    out loud.  The estate's own hooks cannot report it — they fail open
    by design, so a dead hook and a silent one are the same observation
    from inside a session — and on 2026-08-25 a paste took
    every hook on this box down, the blocking ``Stop`` one included,
    with nothing able to say so.

    Five rules, three of them the opposite of the obvious
    implementation:

    1. **The identity is ``subject`` plus ``detail['event']``, which is
       the reverse of the ports family's rule 3.**  There, ``subject``
       is producer prose (``"port 3300"``) and the machine-stable half
       lives in ``detail``.  Here ``subject`` **is** the machine-stable
       half — the estate's :class:`DeclaredHook` documents it as the
       filename precisely because it is "stable across moves of the
       repository in a way an absolute path is not" — and ``detail``
       carries the qualifier.  Rule 2 is satisfied either way; what
       changes is which field to trust, and it is read off the producer
       rather than assumed to match the sibling family.

    2. **The kind is discriminated by the shape of ``detail``, never by
       ``code``.**  ``code`` is computed by the producer, folded into
       ``fingerprint``, and then dropped — ``AuditFinding`` has no column
       for it (``SNAG-ESTATE-006``), verified again against the live
       payload on 2026-08-30.  A ``warn`` finding carrying
       ``detail['event']`` is about one hook; one without is about the
       file.  That is a fact this module can read, where ``code`` is a
       field it would have to invent a source for.

    3. **Only ``warn`` is judged, and the excluded rung is excluded for
       the producer's own stated reason.**  ``wiring`` emits exactly one
       ``info`` code, ``hook_wired_undeclared``, and the estate's check
       says in writing that *"an extra event is the owner's prerogative
       over their own config, and the estate records it rather than
       judging it"*.  A consumer that judged it would be a second
       opinion on a policy the producer already declined to hold — and
       ``info`` is below ``tray.notify_min_severity`` here, so the row
       would be silent in any case.  ``claimed_tool_default``'s
       treatment one check over.

    4. **There is no roll-up, and that is a measured difference rather
       than an omission.**  ``judge_audit_findings`` rule 2 collapses
       above ``max_rows`` because the port population is unbounded — any
       listener on the box — so many at once means the registry itself
       is wrong.  This population is bounded by the estate's own
       ``hooks/`` directory: four scripts, each declaring exactly one
       event on 2026-08-30, and **six on 2026-09-08** (estate ADR-0132
       wired the sixth), so the ceiling is six rows and each names a hook
       a human can act on.  The argument is a ceiling rather than a
       number and survives the count moving; it is re-dated rather than
       re-derived, because a figure this repository restates about
       another repository's tree is exactly the kind that went stale
       once already.  The collapse case is also already the
       producer's: an unparseable ``settings.json`` short-circuits its
       check to a *single* finding rather than one per hook.  What is
       left uncollapsed is the 2026-08-25 shape — a well-formed block
       pasted at the top level, which parses and wires nothing, so every
       declared hook files — and four rows naming four hooks is not the
       fifteen ``SNAG-UNITS-002`` refused to ship.  A threshold here
       would be invented against a population that has never exceeded
       it.

    5. **``critical`` was considered and refused.**  An unparseable
       ``settings.json`` does take the blocking ``Stop`` hook down,
       which is the one fault on these surfaces that is genuinely about
       *this* box rather than about the estate being a day behind — so
       :data:`DEFAULT_SEVERITY`'s "nothing here is an outage of this
       box" is narrower than it reads, and this is the exception.  It
       still gets ``warning``: ``critical`` breaks the DND windows by
       configuration and is what the tray leaves on screen, reserved for
       a fault costing something *now*, and a dead hook costs the *next*
       session rather than the running one.  The estate refused ``breach``
       for this check on exactly that shape of argument — not borrowing
       an instrument built for a different rule — and taking ``critical``
       here would be that borrowing performed in this repository.

    **The limit this rule filed is closed at the producer, and the
    answer is a fourth part rather than either option both sides had
    counted** (2026-09-03; estate-manager's ADR-0102, announced as
    message ``b96a337c`` *before* the commit carrying it — their rule
    that a change to a published surface is filed at its measured
    readers first).  This paragraph read: *the producer's*
    ``fingerprint`` *is* ``<check>:<subject>:<code>`` *and carries no
    event, so two events declared by one hook would share one
    fingerprint and therefore one* ``standing_days``.  A ``wiring``
    finding's fingerprint is ``wiring:<hook>:<code>:<event>`` now —
    ``Finding`` gained a declared ``aspect`` field, appended only when a
    check sets one, and ``wiring`` is its only setter, so the other
    twelve checks keep the exact three-part string they had and no age
    restarts.

    **Nothing in this module changed, and they measured that here rather
    than promising it.**  ``detail['event']`` is still a non-empty
    string on every per-event finding and ``subject`` is still the bare
    hook filename, so rule 1's identity and rule 2's discriminator are
    untouched.  ``aspect`` is folded into the fingerprint and **not**
    published as a payload key — ``code``'s treatment one field over
    (:func:`judge_audit_findings` rule 4).  They refused folding the
    event into ``subject``, the shape five of their checks use for a
    composite identity, *because* this module composes its per-hook
    title as ``Estate hook {subject} not wired for {event}`` and a
    folded subject would have made that title say the event twice.

    **Both repositories had recorded a two-option choice and both
    options were wrong**, which is the part worth carrying.  This
    paragraph called it the estate's identity to change; their entry
    framed it as *admit* ``detail`` *to the identity* or *forbid a hook
    declaring two events*.  The second cannot close it, and the half
    neither side had counted is that the two codes share one subject:
    ``hook_not_wired`` iterates the hook's own declaration, which their
    grammar could bound, but ``hook_wired_undeclared`` iterates
    ``~/.claude/settings.json``, whose cardinality is not theirs to
    bound — the owner's, and outside their authority altogether until
    estate ADR-0132 gave them the ``hooks`` key on 2026-09-08, and
    *still* not bounded by any grammar of theirs.  The conclusion is
    unmoved and its ground is narrower than it was.  Only re-measuring
    the check to answer the filing surfaced the second loop.

    **Read from their source, because the wire cannot show it.**
    ``wiring`` has filed **zero** findings in the whole history — 938
    findings across 262 runs since 2026-08-13 — so no ``standing_days``
    that exists was restarted, and on 2026-09-03 ``GET
    /api/audit/findings`` served three findings, every one three-part
    (``ports`` ×2, ``docs`` ×1).  Verified instead in their tree, at
    ``65f7156``: ``Finding.fingerprint`` appends ``aspect`` and
    ``checks/wiring.py`` is the only file that sets one — **committed,
    which is not the same as deployed on 8400**.  ``standing_days`` is
    carried as evidence here and never as identity, so the row was
    correct on either side of the change.
    """
    findings = payload.get("findings")
    if not isinstance(findings, list):
        return []

    judged: list[Judgement] = []
    for finding in findings:
        if not isinstance(finding, dict):
            continue
        if finding.get("check") != WIRING_CHECK:
            continue
        if finding.get("severity") != JUDGED_AUDIT_CHECKS[WIRING_CHECK]:
            continue

        subject = finding.get("subject")
        if not isinstance(subject, str) or not subject.strip():
            # Rule 1 makes ``subject`` half the identity, so a finding
            # without a usable one is skipped rather than titled from
            # the summary — ``_port_of``'s refusal, applied to the field
            # this family trusts instead.
            continue
        subject = subject.strip()

        event = _wiring_event(finding)
        if event is None:
            # **A finding with no usable event is skipped, and both of the
            # things that can produce one get that single treatment
            # because the wire cannot tell them apart.**  ``code`` is the
            # only field that would separate them and ``AuditFinding`` has
            # no column for it (``SNAG-ESTATE-006``), so one rule must
            # cover both.
            #
            # Cause one is a **file-level** finding, and it is deliberately
            # not judged here.  **Nothing but this comment records that
            # this is a decision rather than an oversight** — the shape
            # ``SNAG-CFG-001`` is, which is why it is a comment and not a
            # silence. Since 2026-09-08 that fault is detected locally by
            # :mod:`sysadmin.estate.hook_wiring` and judged by
            # :func:`judge_hook_wiring`, because it is the half of the
            # estate's check that takes no statement of the estate's as
            # input and can therefore be held independently of the party
            # that now writes the file (their ADR-0132;
            # ``docs/adr/0008-the-file-half-of-the-wiring-check.md``).
            #
            # Judging it *as well* would put two owners on one lifecycle:
            # both rows carry :data:`WIRING_FILE_TITLE`, so dedup keeps it
            # to one row, and the two surfaces' sweeps would then disagree
            # about when to close it — a successful pull of 8400 resolving
            # a fault the local read still sees, which is the defect this
            # package's docstrings name at several scales.
            #
            # Cause two is a **malformed per-hook** finding, and skipping
            # it reverses a posture this family had: the old fallback row
            # failed *open*, on the ports family's rule that missing
            # evidence costs the qualifier and never the alert.  The
            # reversal is affordable because the population is empty by
            # the **producer's** construction rather than by observation
            # — read from their ``checks/wiring.py``: ``declared_hooks``
            # drops empty tokens, so ``DeclaredHook.events`` holds only
            # non-empty strings, and ``hook_not_wired`` is emitted inside
            # ``for event in hook.events``.  A third title for a shape the
            # producer cannot emit would be machinery invented against
            # zero, which ``ADR-0006`` §7 refused for the roll-up.
            continue

        judged.append(
            Judgement(
                surface="audit_findings",
                title=f"Estate hook {subject} not wired for {event}",
                message=_with_standing(
                    str(
                        finding.get("summary")
                        or f"{subject} declares it belongs behind {event} and "
                        "nothing in ~/.claude/settings.json resolves to it"
                    ),
                    finding,
                ),
                details=_wiring_details(finding, subject, event=event),
            )
        )

    return judged


def judge_hook_wiring(payload: dict[str, Any]) -> list[Judgement]:
    """``~/.claude/settings.json`` does not present a JSON object.

    The one fault in this package that is **read** rather than pulled,
    and the only judge here whose payload this repository produced
    itself — :func:`sysadmin.estate.hook_wiring.read_settings`, whose
    docstring holds why the split falls where it does.

    Four rules, three of them decided by what the caller already owns:

    1. **It judges a fault and never an absence.**  A payload reaches
       here only when the file was opened and read; a file that could
       not be opened is an *unread surface* and never arrives, so this
       function has no "cannot look" case to get wrong.  That is
       :class:`~sysadmin.estate.client.SurfaceResult`'s division doing
       the work, which is the whole reason a local read was made to
       return one.

    2. **The severity is not re-argued.**  ``docs/adr/0006-wiring-joins-ports.md``
       §3 rule 4 already considered ``critical`` for *this exact fault*
       and refused it: an unparseable ``settings.json`` does take the
       blocking ``Stop`` hook down, which makes it the one fault on these
       surfaces genuinely about this box, and it still gets ``warning``
       because ``critical`` breaks the DND windows by configuration and
       is what the tray leaves on screen, reserved for a fault costing
       something *now* — and a dead hook costs the **next** session
       rather than the running one.  The fault has not changed; only who
       observes it has, so the rung is cited rather than recomputed.

    3. **The remedy's trap is carried in the alert** —
       :mod:`sysadmin.monitor.collation` rule 4.  The trap is one day
       old: since 2026-09-06 this path is a symlink into
       ``~/projects/dotfiles``, so the obvious fix edits a file whose
       changes are tracked in a repository the editor was not told
       about.  Named only when the read actually resolved somewhere
       else, so the sentence cannot assert a symlink that is not there.

    4. **A payload it cannot read is not a fault.**  ``fault`` must be a
       non-empty string, and anything else returns nothing — this fails
       *open*, ``monitor/collation.py``'s posture rather than
       ``schema_guard``'s, because a false positive here says *every hook
       on this box is down* to an owner whose hooks are fine, and a
       family that cries wolf once is one nobody reads twice.  What makes
       that affordable is that the producer is in this repository and
       directly driven, so the guard is its tests rather than this
       branch.
    """
    fault = payload.get("fault")
    if not isinstance(fault, str) or not fault.strip():
        return []

    path = str(payload.get("path") or "~/.claude/settings.json")
    message = (
        f"{path} does not present a JSON object ({fault.strip()}), so every "
        "hook on this box is down — the blocking Stop hook included — and "
        "none of them can report it, because they all fail open."
    )
    target = payload.get("resolves_to")
    if isinstance(target, str) and target.strip():
        message += (
            f" It is a symlink to {target.strip()}, so the edit that fixes it "
            "lands in a tracked repository."
        )

    return [
        Judgement(
            surface="hook_wiring",
            title=WIRING_FILE_TITLE,
            message=message,
            details=dict(payload),
        )
    ]


def judge_settings_path(payload: dict[str, Any]) -> list[Judgement]:
    """The estate's wiring check and this repository read different files.

    ``SNAG-CFG-007``: two green surfaces about ``settings.json`` prove
    nothing jointly unless they read one file.  The payload is
    :func:`sysadmin.estate.hook_wiring.compare_settings_paths`', which
    has already refused every case where the comparison could not be
    made, so this judges a disagreement and never an absence.

    Three rules:

    1. **``warning``, and not re-argued.**  A disagreement makes one of
       the two checks audit a file the harness may not load, which costs
       the *next* session if that file breaks unseen — the same argument
       :func:`judge_hook_wiring` rule 2 cites for its rung.

    2. **Neither side is blamed**
       (:func:`~sysadmin.estate.hook_wiring.compare_settings_paths`
       rule 3).  The message names both files and where each is set.

    3. **It fails open on a payload it cannot read** — ``same_file``
       must be exactly ``False`` — for :func:`judge_hook_wiring` rule 4's
       reason: the producer is this repository's own and directly
       driven, so the guard is its tests rather than this branch.
    """
    if payload.get("same_file") is not False:
        return []
    ours = payload.get("ours_target")
    theirs = payload.get("theirs_target")
    message = (
        f"estate-manager's wiring check read {theirs} while this monitor read "
        f"{ours}, so their two clean results are about different files and "
        "one of them is auditing a file the harness may not load. This "
        "repository's path is the constant hook_wiring.SETTINGS_PATH; the "
        "estate's is WiringConfig.settings_file in their audit config — "
        "file it at estate-manager rather than editing either blind."
    )
    return [
        Judgement(
            surface="settings_path",
            title=SETTINGS_PATH_TITLE,
            message=message,
            details=dict(payload),
        )
    ]


def _wiring_event(finding: dict[str, Any]) -> str | None:
    """The event a wiring finding is about, or ``None`` for a file-level one.

    Rule 2's discriminator.  A non-empty string is required rather than
    truthiness alone, because ``detail`` reaches here through JSONB and
    an ``event`` that arrived as a number or a list would otherwise be
    formatted into a title — the forkable-title fallback rule 1 of
    :func:`judge_audit_findings` refuses one field over.
    """
    detail = finding.get("detail")
    if not isinstance(detail, dict):
        return None
    event = detail.get("event")
    if not isinstance(event, str) or not event.strip():
        return None
    return event.strip()


def _wiring_details(
    finding: dict[str, Any], subject: str, event: str
) -> dict[str, Any]:
    """Everything the row carries as evidence rather than as identity.

    ``event`` is present on **every** row and is written unconditionally
    rather than only where it is interesting: a key that appears only
    sometimes makes "the estate did not say" and "this row is not about
    one hook" the same observation for a consumer — ``ports_checked``'s
    rule, at the size of a dict key, and the collapse ``_reading_of``
    exists to remove one family over.

    **It was ``str | None`` until 2026-09-08.**  The ``None`` spelling
    marked a file-level row, and those left this family for
    :func:`judge_hook_wiring` when that fault stopped being pulled and
    started being read (``docs/adr/0008-the-file-half-of-the-wiring-check.md``).
    The key stays; only the case that made it nullable has gone.

    **The key is ``subject`` and not ``hook``, which the live drive
    corrected.**  It was written as ``hook`` and reads correctly on
    three of the four specimens; on the fourth — an unparseable
    ``settings.json`` — the producer's subject is the *config file's
    path*, so the key would have promised a hook name and delivered a
    file.  One field meaning two things by row shape is
    ``UnitFinding.enabled``'s trap, and naming the producer's own field
    is what makes it impossible rather than merely unlikely.  That fourth
    specimen has not reached here since 2026-09-08 and the rule it taught
    is why the key is still named for the producer's field rather than
    for what this family happens to put in it today.
    """
    return {
        "subject": subject,
        "event": event,
        "code": finding.get("code"),
        "fingerprint": finding.get("fingerprint"),
        "standing_days": finding.get("standing_days"),
        "runs_observed": finding.get("runs_observed"),
        "age_truncated": finding.get("age_truncated"),
        "first_seen_at": finding.get("first_seen_at"),
        "audit_summary": finding.get("summary"),
        "audit_detail": finding.get("detail"),
    }


# --- the queue -----------------------------------------------------------


#: The gauge the starvation predicate reads, since estate message
#: ``d1939cf7``.  ``oldest_waiting_seconds`` is the same number with
#: ``behind_holder`` **not** masked out; it is still published by the
#: estate, still carried in ``details``, and no longer judged.
UNEXPLAINED_WAIT_KEY = "oldest_unexplained_wait_seconds"

#: How the row opens, per gauge.  The two readings are different claims
#: about the same seconds and the message must not spell them the same
#: way: one is a wait nothing explains, the other is every wait there
#: was, because the producer did not publish the discriminator.
_WAIT_SUBJECT = {
    "unexplained": "The oldest unexplained GPU lease request",
    "total": "The oldest GPU lease request",
}

#: The producer's ``waiting_reason`` vocabulary, minus ``behind_holder``
#: — which cannot reach here, because it is exactly what the masked
#: gauge removes.  ``None`` and any value not in this map fall through
#: to the two-cause sentence: a reason this repository does not
#: recognise is a producer that has moved, and naming it from a guess is
#: how :func:`_port_of`'s refused ``subject`` fallback would have read.
_WAIT_CAUSES = {
    "holder_overdue": (
        "A holder is past its hold deadline, which the arbiter expires "
        "before doing anything else — so its tick loop is mid-tick or dead."
    ),
    "nothing_granted": (
        "Nothing holds a lease at all, so the arbiter's tick loop has "
        "stopped granting, or its GPU sampler is pinned by undeclared load."
    ),
}

#: Said only on the fallback path, and it is the whole reason that path
#: is distinguishable from the masked one.
_UNDISCRIMINATED = (
    "Either a holder never released, or the arbiter's tick loop has "
    "stopped granting."
)

_NO_DISCRIMINATOR = (
    f" This surface published no {UNEXPLAINED_WAIT_KEY}, so a legitimate "
    "wait behind a declared holder cannot be ruled out."
)


def _starvation_gauge(payload: dict[str, Any]) -> tuple[float | None, str]:
    """Which oldest-wait number to judge, and which one it was.

    The distinction is between a key that is **absent** and a key that
    is ``None``, and collapsing them is ``ports_checked``'s rule: a
    producer that masked the wait and a producer that does not publish
    the field are the same ``payload.get(...)`` and opposite facts.
    Masked means *looked at and explained*; absent means *not asked*,
    and answering it with silence would retire this family the day the
    estate rolls back — a monitor going quiet about a surface it cannot
    read, which is the direction this repository refuses.

    So an absent key falls back to ``oldest_waiting_seconds`` and says
    so in ``details['wait_gauge']`` and in the message.  That is
    deliberately the **pre-fix** behaviour rather than a refusal: it
    over-reports on a Monday, and over-reporting is the failure this
    module can survive.

    The masked field is read rather than derived.  ``waiting_reason ==
    "behind_holder"`` plus ``oldest_waiting_seconds`` reconstructs the
    same number, and reconstructing it would make this a second
    implementation of the producer's own derivation — ``SNAG-DB-003``'s
    shape, ``max_priority_for`` against ``PRIORITY_MAP``.  One
    statement, and it is theirs.
    """
    if UNEXPLAINED_WAIT_KEY in payload:
        return payload[UNEXPLAINED_WAIT_KEY], "unexplained"
    return payload.get("oldest_waiting_seconds"), "total"


#: The arbiter's last floor reading, since estate message ``a3923a29``
#: (their ADR-0189).  Both operands and no verdict: the comparison is
#: this repository's, and it is made against the producer's own
#: ``threshold_percent`` — never ``llm.gpu_busy_threshold``, which is a
#: second binding of the same number and would make this a third.
GPU_FLOOR_KEY = "gpu_floor"

#: The comparison's four outcomes.  Only the first puts the fault on the
#: card's load; the other three are readings the busy floor grants on,
#: so a waiter nothing is granting to means the tick loop has stopped —
#: **unless the VRAM floor holds it**, which is :func:`_vram_verdict`'s
#: question and was not one before ADR-0202 (``SNAG-GPU-006``).
FLOOR_OVER_THRESHOLD = "over_threshold"
FLOOR_WOULD_GRANT = "would_grant"
FLOOR_UNREADABLE = "unreadable"
FLOOR_UNSAMPLED = "unsampled"


def _is_integer(value: Any) -> TypeGuard[int]:
    """An integer operand — a percent or a MiB figure — refusing ``bool``,
    because ``isinstance(True, int)``."""
    return isinstance(value, int) and not isinstance(value, bool)


def _floor_verdict(payload: dict[str, Any]) -> str | None:
    """Which limb of ``nothing_granted`` the arbiter's own reading names.

    ``nothing_granted`` had two causes and until ADR-0189 no surface
    could separate them: *the tick loop has stopped granting*, or *the
    sampler is pinned above threshold by undeclared load*.  The arbiter
    samples on every tick in which a waiter exists and nothing is
    granted, and **the busy floor** declines only when ``busy is not
    None and busy > threshold`` (``Arbiter.tick``) — so exactly one
    reading of *this* floor explains a waiter it declines.

    **It is no longer the only floor** (estate ADR-0202,
    ``SNAG-GPU-006``).  The same tick then asks whether free VRAM
    covers the waiter's net need plus headroom, and holds it if not.
    This sentence read *"grants unless busy > threshold"* until
    2026-09-26, which was the whole grant rule when written and became
    half of it; a reading this function calls ``would_grant`` is one the
    busy floor grants on, and whether the lease was granted is
    :func:`_vram_verdict`'s to say as well.

    Four rules, three of them the opposite of the obvious reading:

    1. **The operator is the producer's, strictly greater.**  At
       ``percent == threshold_percent`` the arbiter grants, so a waiter
       stranded at that reading is the tick loop's fault and never the
       card's.  ``>=`` is what anyone types and it names the wrong limb
       on exactly the boundary.
    2. **The comparand is ``threshold_percent``, read.**  The estate
       publishes it so a consumer need not transcribe it; comparing
       against this repository's copy would make the verdict agree with
       the arbiter only while two configs happen to agree.
    3. **An absent key is not a ``null`` reading** — ``ports_checked``'s
       rule, :func:`_starvation_gauge`'s argument one key over.
       ``reading: null`` is a producer that looked and has sampled
       nothing in this process, which is evidence the loop has not run
       with a waiter present; no ``gpu_floor`` at all is a producer that
       does not publish it, which is evidence of nothing.  The second
       returns ``None`` and the message keeps the disjunction.
    4. **A shape it does not recognise is not guessed at.**  A
       ``reading`` outside the published vocabulary, or a ``sampled``
       reading without two integer operands, returns ``None`` — the
       vocabulary is the estate's, the ``_WAIT_CAUSES`` refusal.
    """
    floor = payload.get(GPU_FLOOR_KEY)
    if not isinstance(floor, dict) or "reading" not in floor:
        return None
    reading = floor["reading"]
    if reading is None:
        return FLOOR_UNSAMPLED
    if reading == "unreadable":
        return FLOOR_UNREADABLE
    if reading != "sampled":
        return None
    percent, threshold = floor.get("percent"), floor.get("threshold_percent")
    if not (_is_integer(percent) and _is_integer(threshold)):
        return None
    return FLOOR_OVER_THRESHOLD if percent > threshold else FLOOR_WOULD_GRANT


#: The arbiter's last VRAM floor reading, since estate message
#: ``4ef705e8`` (their ADR-0202).  ``gpu_floor``'s posture exactly: the
#: operands and the arbiter's own ``headroom_mib``, and no verdict.
VRAM_FLOOR_KEY = "vram_floor"

#: :class:`VramReading`'s published ``state`` vocabulary, and ``None``
#: for "nothing read in this process".  Only ``sampled`` carries two
#: numbers; the other four are floors the arbiter grants open on.
VRAM_STATES = frozenset(
    {None, "sampled", "nothing_to_start", "unreadable", "undeclared", "table_unreadable"}
)

#: The two answers to "did the VRAM floor hold the lease".  A reading
#: that cannot answer it is ``None``, never a guess at either.
VRAM_HOLDS = "holds"
VRAM_CLEAR = "clear"


def _vram_verdict(payload: dict[str, Any]) -> str | None:
    """Whether the arbiter's VRAM floor is what holds the oldest waiter.

    The predicate is the producer's, applied to the producer's operands:
    ``VramReading.holds`` is ``free_mib < need_mib + headroom_mib`` with
    ``need_mib > 0`` — the net need can be zero or negative, when a grant
    frees at least what it starts, and then there is nothing to hold for.
    ``headroom_mib`` is **read**, never transcribed, for
    :func:`_floor_verdict` rule 2's reason.

    ``holds`` itself tests no ``state``: it gates on ``need_mib`` being a
    positive number, which only ``sampled`` publishes.  Requiring
    ``state == "sampled"`` here is therefore the same answer on today's
    producer and the only safe one on tomorrow's — a sixth state carrying
    numbers is one this repository was not told about.

    :func:`_floor_verdict`'s rules 3 and 4 transfer unchanged, and are
    the reason there are three answers rather than two:

    3. **An absent key is not a null reading.**  ``state: null`` is a
       producer that has read nothing in this process, so the floor
       cannot have held anything — ``clear``.  No ``vram_floor`` at all
       is a producer predating ADR-0202, whose only floor was the busy
       one — ``None``, and the message keeps what it said before.
    4. **A shape it does not recognise is not guessed at.**  A ``state``
       outside :data:`VRAM_STATES`, or ``sampled`` without three integer
       operands, is ``None``.
    """
    floor = payload.get(VRAM_FLOOR_KEY)
    if not isinstance(floor, dict) or "state" not in floor:
        return None
    state = floor["state"]
    if state not in VRAM_STATES:
        return None
    if state != "sampled":
        return VRAM_CLEAR
    free, need, headroom = (
        floor.get("free_mib"),
        floor.get("need_mib"),
        floor.get("headroom_mib"),
    )
    if not (_is_integer(free) and _is_integer(need) and _is_integer(headroom)):
        return None
    return VRAM_HOLDS if need > 0 and free < need + headroom else VRAM_CLEAR


def _ago(read_at: Any, now: datetime) -> str:
    """``", taken N ago"`` for the reading's instant, or nothing.

    The age is **stated and never judged**.  A live loop refreshes
    ``read_at`` every tick while ``nothing_granted`` holds, so an old
    reading is itself news — but the tick cadence is not published, and
    a staleness threshold here would be a number invented against it.
    The reader gets the age; the verdict stays on the reading.
    """
    if not isinstance(read_at, str):
        return ""
    try:
        instant = datetime.fromisoformat(read_at)
    except ValueError:
        return ""
    if instant.tzinfo is None:
        return ""
    seconds = max(0.0, (now - instant).total_seconds())
    if seconds < 120:
        return f", taken {int(seconds)} seconds ago"
    return f", taken {_hours(seconds)} ago"


#: Appended where the producer publishes a VRAM floor this repository
#: cannot read: the busy-floor sentence may still be right, and a lease
#: held for room on the card is the limb it can no longer rule out.
_VRAM_UNRECOGNISED = (
    " Its VRAM floor reading was not one this monitor recognises, so a "
    "lease held for want of room on the card cannot be ruled out."
)


def _vram_holds_cause(vram: dict[str, Any], now: datetime) -> str:
    """The third limb, in the producer's operands."""
    profile = vram.get("profile")
    subject = f" for {profile}" if isinstance(profile, str) and profile else ""
    ago = _ago(vram.get("read_at"), now)
    return (
        f"Nothing holds a lease at all, and the arbiter's last VRAM floor "
        f"reading{subject}{ago}{',' if ago else ''} found "
        f"{vram['free_mib']:,} MiB free against a need of "
        f"{vram['need_mib']:,} MiB plus {vram['headroom_mib']:,} MiB "
        "headroom, so it is waiting for room on the card."
    )


def _nothing_granted_cause(
    verdict: str | None,
    floor: Any,
    vram_verdict: str | None,
    vram: Any,
    vram_published: bool,
    now: datetime,
) -> str:
    """The ``nothing_granted`` sentence with the limb named, when it can be.

    The order is ``Arbiter.tick``'s: the busy floor is asked first and a
    reading over threshold returns before the VRAM floor is consulted,
    so ``over_threshold`` keeps its sentence whatever the VRAM floor
    says (``details['vram_verdict']`` still records it).  Anywhere else
    a holding VRAM floor is sufficient on its own to explain the wait —
    whether or not the busy reading could be read — and names the limb.

    A VRAM floor that did **not** hold leaves every busy-floor sentence
    exactly as it was, because excluding the third limb is what makes
    *"its tick loop has stopped granting"* true again.  One that was
    published and could not be read appends :data:`_VRAM_UNRECOGNISED`
    rather than silently keeping a conclusion it can no longer support;
    one that was not published at all is a pre-ADR-0202 producer and
    changes nothing.
    """
    if verdict != FLOOR_OVER_THRESHOLD and vram_verdict == VRAM_HOLDS:
        return _vram_holds_cause(vram, now)
    cause = _busy_floor_cause(verdict, floor, now)
    if verdict != FLOOR_OVER_THRESHOLD and vram_published and vram_verdict is None:
        cause += _VRAM_UNRECOGNISED
    return cause


def _busy_floor_cause(verdict: str | None, floor: Any, now: datetime) -> str:
    """The sentence the busy floor alone supports."""
    if verdict is None:
        return _WAIT_CAUSES["nothing_granted"]
    ago = _ago(floor.get("read_at"), now)
    if verdict == FLOOR_UNSAMPLED:
        return (
            "Nothing holds a lease at all, and the arbiter has taken no GPU "
            "floor reading since it started, so its tick loop has stopped "
            "granting."
        )
    if verdict == FLOOR_UNREADABLE:
        return (
            f"Nothing holds a lease at all, and the arbiter's last GPU floor "
            f"reading{ago} found the counter unreadable, which it grants on — "
            "so its tick loop has stopped granting."
        )
    operands = (
        f"{floor['percent']}% against its own threshold of "
        f"{floor['threshold_percent']}%{ago}"
    )
    if verdict == FLOOR_OVER_THRESHOLD:
        return (
            f"Nothing holds a lease at all, and the arbiter's last GPU floor "
            f"reading was {operands}, so it was declining on GPU load no "
            "lease declares."
        )
    return (
        f"Nothing holds a lease at all, yet the arbiter's last GPU floor "
        f"reading was {operands} — a reading it grants on — so its tick "
        "loop has stopped granting."
    )


def _starvation_cause(gauge: str, reason: Any) -> str:
    """The sentence naming why, when the producer said which.

    ``waiting_reason`` answers the question the old message could only
    pose as a disjunction, and leaving it unread would be
    ``SNAG-UNITS-004``'s defect — under-reading a field the producer had
    already filled in.
    """
    if gauge == "total":
        return _UNDISCRIMINATED + _NO_DISCRIMINATOR
    return _WAIT_CAUSES.get(reason, _UNDISCRIMINATED)


def judge_queue_invariants(
    payload: dict[str, Any],
    max_depth: int,
    max_wait_seconds: float,
    now: datetime | None = None,
) -> list[Judgement]:
    """GPU lease arbitration, judged on its two gauges only.

    Rule 1 of the module docstring: ``dropped_total``, ``expired_total``
    and ``grants_total`` are lifetime ``count(*)`` values over
    ``gpu_leases`` and are carried into ``details`` without a rule
    attached.

    ``active_lease.hold_deadline`` was considered and **rejected**, and
    the reason is worth keeping.  A deadline set by the producer is the
    one threshold here that would not have to be invented — but the
    arbiter's own ``tick()`` calls ``_expire_if_overdue`` before doing
    anything else, so an overdue lease visible to a poller means the tick
    loop is between ticks or dead, not that the lease is a problem.
    Judging it would need a grace period long enough to clear the race,
    which is an invented number after all, and the condition it detects
    surfaces anyway: a lease nothing expires blocks the queue, and
    waiters pile up behind it as ``depth`` and the oldest-wait gauge.
    One symptom with two derived thresholds beats three with an extra.
    Note what the estate did with that same deadline: it is now their
    ``holder_overdue`` discriminator, asked of the database against the
    clock that set it, and published as a *classification* rather than
    as a column for a consumer to threshold.  The rejection stands and
    the condition is named anyway, which is the better end of it.

    Both thresholds **are** judgements rather than measurements, and say
    so in config: nothing on this box records what a normal queue depth
    is, because until Session 3 there was no queue.  They are defaults to
    be moved once the shape of a busy day is known.

    **The busy day arrived, and the threshold was the wrong half.**
    estate-manager's message ``d1939cf7`` (their ADR-0076/0077, filed
    before the commit that carried it) announced that their weekly
    review now *takes* a GPU lease instead of sampling a counter, so it
    queues behind ``venture-enrich-nightly`` every Monday 05:30 and
    waits **915-1038 s** across the five nights they measured — over
    this 900 s threshold every time.  Against a queue in which nothing
    had ever waited: 29 leases in 19 days, longest wait 6.7 s, mean
    4.2 s.  So the first alert would have arrived on a Monday morning,
    said the queue was starved, and been wrong.

    Four rules, three of them the opposite of the obvious
    implementation:

    1. **The threshold did not move; the gauge did.**  Raising 900 is
       the fix anyone would reach for and it buys nothing: at a bigger
       number the number still cannot tell a normal Monday from a stuck
       queue, it only says so later — and the Monday wait is bounded by
       another repository's timer, so any threshold clearing it is one
       schedule change from being wrong again.  What changed is that a
       *third* cause exists — the queue working exactly as designed —
       and this message names two.  ``oldest_unexplained_wait_seconds``
       is ``oldest_waiting_seconds`` with that third cause masked out,
       so the existing sentence is true again at the existing number.

    2. **The mask is read, never recomputed** — :func:`_starvation_gauge`.

    3. **Absent is not masked** — the same function, and
       ``ports_checked``'s rule.  A payload with no such key falls back
       to the old gauge and labels the row, because the alternative is
       this family retiring itself in silence the day the producer rolls
       back.  ``tests/fixtures/estate_queue_invariants.json`` holds a
       real specimen of that shape: it was captured 2026-08-16, before
       these fields existed, and is kept **as** the legacy-producer
       specimen rather than re-captured.

    4. **The reason is named, because the producer names it.**  The old
       message posed a disjunction; ``waiting_reason`` answers it, and
       the two values that can still reach a row are precisely the
       disjunction's two limbs.  An unrecognised value falls back to the
       disjunction rather than being rendered — this repository does not
       parse a vocabulary the estate owns beyond the members it was
       told about.

    ``oldest_waiting_seconds`` stays in ``details`` beside the masked
    number.  Dropping it would make a row unable to say how long the
    request had actually been queued, which is the figure a human goes
    to the arbiter with.

    **``nothing_granted`` names its limb now** (estate message
    ``a3923a29``, their ADR-0189).  ``gpu_floor`` is the reading that
    decided the state, and :func:`_floor_verdict` makes the comparison
    the producer deliberately left to this side.  It changes the
    *message* and never the *title* — the row's identity is the fault,
    and which limb is live can change hour to hour without it being a
    second fault.  ``details['gpu_floor']`` carries the object verbatim
    and ``details['floor_verdict']`` the comparison, which is ``None``
    wherever the disjunction is still what the message says.

    **And a third limb since ADR-0202** (estate message ``4ef705e8``,
    ``SNAG-GPU-006``).  The arbiter holds a waiter when free VRAM is
    short of its net need plus headroom, so a game left open overnight at
    low busy reached this judgement as ``would_grant`` and was blamed on
    a stopped tick loop — the right row with the wrong sentence.
    :func:`_vram_verdict` reads ``vram_floor`` beside ``gpu_floor`` and
    :func:`_nothing_granted_cause` lets a holding floor name itself;
    ``details['vram_floor']`` and ``details['vram_verdict']`` sit beside
    their busy-floor counterparts.  The title does not move, for the
    reason above.
    """
    now = now or datetime.now(UTC)
    out: list[Judgement] = []
    totals = {
        "dropped_total": payload.get("dropped_total"),
        "expired_total": payload.get("expired_total"),
        "grants_total": payload.get("grants_total"),
    }

    depth = payload.get("depth") or 0
    if depth > max_depth:
        out.append(
            Judgement(
                surface="queue_invariants",
                title="Estate queue backlog",
                message=(
                    f"{depth} requests are waiting for a GPU lease "
                    f"(threshold {max_depth}). The single 24 GB card is "
                    "shared, so a backlog means callers are blocked rather "
                    "than slow."
                ),
                details={"depth": depth, "max_depth": max_depth, **totals},
            )
        )

    waiting, gauge = _starvation_gauge(payload)
    reason = payload.get("waiting_reason")
    if waiting is not None and waiting > max_wait_seconds:
        floor = payload.get(GPU_FLOOR_KEY)
        vram = payload.get(VRAM_FLOOR_KEY)
        verdict = None
        vram_verdict = None
        cause = _starvation_cause(gauge, reason)
        # Only under ``nothing_granted``: with a lease active the tick
        # expires or waits on the holder and never samples, so a floor
        # reading beside ``holder_overdue`` is older than the state and
        # explains nothing about it.  Both floors, for the same reason.
        if gauge == "unexplained" and reason == "nothing_granted":
            verdict = _floor_verdict(payload)
            vram_verdict = _vram_verdict(payload)
            cause = _nothing_granted_cause(
                verdict, floor, vram_verdict, vram, VRAM_FLOOR_KEY in payload, now
            )
        out.append(
            Judgement(
                surface="queue_invariants",
                title="Estate queue starved",
                message=(
                    f"{_WAIT_SUBJECT[gauge]} has waited {_hours(waiting)} "
                    f"(threshold {max_wait_seconds / 60:.0f} minutes). "
                    f"{cause}"
                ),
                details={
                    "oldest_waiting_seconds": payload.get("oldest_waiting_seconds"),
                    UNEXPLAINED_WAIT_KEY: payload.get(UNEXPLAINED_WAIT_KEY),
                    "waiting_reason": reason,
                    "wait_gauge": gauge,
                    GPU_FLOOR_KEY: floor,
                    "floor_verdict": verdict,
                    VRAM_FLOOR_KEY: vram,
                    "vram_verdict": vram_verdict,
                    "max_wait_seconds": max_wait_seconds,
                    "depth": depth,
                    "active_lease": payload.get("active_lease"),
                    **totals,
                },
            )
        )

    return out


# --- scheduled sessions --------------------------------------------------

#: The three outcomes of ADR-0264 §8.2 that page the owner: his ruling of
#: 2026-11-25 (working-weeks question 14), "a scheduled session failed,
#: hung or ran out of usage", and §8.4 hands the judgement to this
#: repository because the estate does not alert on its own runs.  The
#: other four (``merged``, ``waiting``, ``no_change``, ``skipped``) are
#: the scheduler working; a ``waiting`` pull request reaches him through
#: the Review tab, not a page.
JUDGED_SESSION_OUTCOMES: tuple[str, ...] = ("failed", "hung", "out_of_usage")

#: How the outcome reads in a title, a sentence for a human.
_SESSION_OUTCOME_WORDS = {
    "failed": "failed",
    "hung": "hung",
    "out_of_usage": "ran out of usage",
}


def _instant(value: Any) -> datetime | None:
    """An offset-carrying ISO instant, or ``None``."""
    if not isinstance(value, str):
        return None
    try:
        instant = datetime.fromisoformat(value)
    except ValueError:
        return None
    return instant if instant.tzinfo is not None else None


def session_run_title(outcome: str, repo: str | None, run_id: str) -> str:
    """``Scheduled session failed: home-manager (40831bb3)``.

    **The run's id is in the title, and that is rule 2 kept rather than
    broken.**  The title is the row's identity, and here the identity
    *is* the run: one row per run, so a run raised once stays one row
    for as long as it is judged, and the next run that fails is a second
    row and a second page, which is what the owner asked to hear.  The
    first eight hex digits of a version-4 id are 32 random bits, which
    at a few dozen runs a day will not collide in the window.  The full
    id is in ``details``.
    """
    words = _SESSION_OUTCOME_WORDS.get(outcome, outcome)
    return f"Scheduled session {words}: {repo or 'no repository'} ({run_id[:8]})"


def judge_session_runs(payload: dict[str, Any], window_hours: float) -> list[Judgement]:
    """Phone item 4: a scheduled session that failed, hung or ran out of usage.

    One ``critical`` row per run, off ``GET /api/estate/sessions/runs``
    with ``live=false``.  Four rules, the first three the opposite of
    what this module does elsewhere.

    1. **A run's outcome is an event, so the row is held for a window
       and then let go.**  Every other family here judges a *state*,
       and its row closes when the state clears.  A failed run never
       clears: the row would stand for ever, restated by
       ``reminder_hours`` every day.  So a run is judged while it
       ended less than ``window_hours`` before the payload's
       ``generated_at``, and the agent's sweep closes the row on the
       first pull after, which is ``window_hours`` after the raise on
       an undisturbed hourly pull and at most an hour more after a
       restart.  So the window is 22, two hours under the desk's
       24-hour reminder; at 24 the close and the reminder were a dead
       heat (driven 2026-12-06).  The cost, stated: the desktop
       understudy's "recovered" notice, if it spoke the row, reads
       oddly of a run that ended and did not recover.
    2. **Both clocks are the producer's.**  The age is
       ``generated_at - ended_at``, both stamped by 8400, the rule this
       module's docstring states for ``age_seconds``.  ``ended_at`` of
       a ``hung`` row is when the launcher's next firing reconciled it,
       not when the unit died (``launcher.py``, ``row.ended_at = now``),
       so a run hung overnight is judged from the morning's first
       firing, never already outside the window.
    3. **An unreadable clock judges the row, never drops it.**  A
       payload with no parseable ``generated_at``, or a row with no
       parseable ``ended_at``, is judged as inside the window.  Dropping
       it would empty ``current`` on a surface that *was* read, and the
       sweep would close every open session row as if it had cleared:
       a recovery nobody observed.  Over-holding a row costs a day.
    4. **``critical``, and the only family here that raises it.**  The
       agent's ladder is two-runged on purpose (``agent.py``'s
       docstring, ``SNAG-ESTATE-003``) because ``critical`` breaks DND
       and is kept for faults on this box.  This is the owner's ruled
       exception, not a third rung: the phone hears only ``critical``
       (``notifications.mqtt.min_severity``), and he ruled this a push.
       ``details`` carries ``alert_kind: scheduled-session`` so the bus
       payload's ``kind`` tells it apart, as items 1 and 2 are.

    ``truncated`` is not a fault: half-hourly ``skipped`` firings fill
    the route's 500-row cap in about eighteen days (28 firings a day), newest first, so a cut
    list still holds the whole window.  Taps are judged with coding and
    housekeeping runs, since §8.4 excludes no kind; the kind is in the
    message.
    """
    now = _instant(payload.get("generated_at"))
    out: list[Judgement] = []
    for run in payload.get("runs") or ():
        if not isinstance(run, dict):
            continue
        outcome = run.get("outcome")
        if outcome not in JUDGED_SESSION_OUTCOMES:
            continue
        run_id = str(run.get("id") or "")
        if not run_id:
            continue
        ended = _instant(run.get("ended_at"))
        if now is not None and ended is not None:
            if (now - ended).total_seconds() > window_hours * 3600:
                continue
        repo = run.get("repo")
        kind = run.get("kind") or "unknown"
        words = _SESSION_OUTCOME_WORDS[outcome]
        reason = run.get("reason")
        where = run.get("pull_request") or run.get("branch")
        message = (
            f"A scheduled {kind} session on {repo or 'no repository'} "
            f"{words}, ended {run.get('ended_at') or 'at an unknown time'}"
            f"{f': {reason}' if reason else ''}."
            f"{f' Its work: {where}.' if where else ''}"
            f" The run's row: GET /api/estate/sessions/runs/{run_id}."
        )
        out.append(
            Judgement(
                surface="session_runs",
                title=session_run_title(outcome, repo, run_id),
                message=message,
                severity="critical",
                details={
                    ALERT_KIND_DETAIL: SCHEDULED_SESSION_KIND,
                    "run_id": run_id,
                    "repo": repo,
                    "run_kind": run.get("kind"),
                    "outcome": outcome,
                    "reason": reason,
                    "started_at": run.get("started_at"),
                    "ended_at": run.get("ended_at"),
                    "branch": run.get("branch"),
                    "pull_request": run.get("pull_request"),
                    "unit": run.get("unit"),
                    "window_hours": window_hours,
                },
            )
        )
    return out

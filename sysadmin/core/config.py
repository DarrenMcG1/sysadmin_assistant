"""Configuration loader — YAML file validated through Pydantic models."""

import logging
from pathlib import Path
from typing import Literal

import yaml
from estate.gpu import DEFAULT_BUSY_THRESHOLD, DGPU_PCI_SLOT
from estate.registry import DEFAULT_DEPTH
from pydantic import BaseModel, Field, model_validator

from sysadmin.core.config_keys import KeyReport, report_for_file
from sysadmin.core.defaults import DEFAULT_API_HOST, DEFAULT_API_PORT

logger = logging.getLogger(__name__)


# --- Nested config sections ---


class ApiConfig(BaseModel):
    """API authentication settings.

    ``auth_token`` unset/empty → auth disabled (backwards compatible);
    a warning is logged at startup.  When set, state-changing endpoints
    require ``Authorization: Bearer <token>``.
    """

    auth_token: str | None = None


class ServiceConfig(BaseModel):
    name: str = "sysadmin-service"
    port: int = DEFAULT_API_PORT
    host: str = DEFAULT_API_HOST
    log_level: str = "info"
    log_format: str = "json"  # json | text
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"]
    )


class DatabaseConfig(BaseModel):
    url: str = "postgresql+asyncpg://gaddi@/projects?host=/run/postgresql"
    sync_url: str = "postgresql+psycopg2://gaddi@/projects?host=/run/postgresql"
    schema_: str = Field(default="sysadmin", alias="schema")

    model_config = {"populate_by_name": True}


class PersonalAssistantConfig(BaseModel):
    """Outbound integration with the PersonalAssistant app (retired 2026-07-24).

    PA is gone and Alfred, its replacement, exposes no inbox — no
    notification, briefing or digest endpoint.  Setting ``enabled: false``
    (as config.yaml now does) makes :class:`~sysadmin.monitor.notifier.Notifier`
    skip both the morning-briefing POST and the v2 notification sends
    without emitting a warning or an alert per attempt.

    The default stays ``True`` so a config predating this flag behaves
    exactly as before.  The code and its tests are kept deliberately: this
    is a dormant feature flag, not a deletion, so it can be repointed at
    Alfred if Alfred ever grows an inbox.

    There is no ``api_prefix``, and its absence is not part of PA's
    retirement.  The two endpoints are **absolute paths** that already
    carry ``/api``, and :mod:`sysadmin.monitor.notifier` builds a URL as
    ``url + endpoint`` — so a reader of a prefix would have produced
    ``/api/api/v2/...``.  It was unreadable from the first commit and
    from the spec that commit was written against, which is why
    repointing at Alfred does not want it back: edit ``url`` and the two
    endpoints.
    """

    enabled: bool = True
    url: str = "http://localhost:8000"
    notify_endpoint: str = "/api/v2/notifications/send"
    briefing_endpoint: str = "/api/v2/intelligence/briefing/data"


class LLMConfig(BaseModel):
    """llama.cpp (llama-server) settings — OpenAI-compatible API.

    llama-server serves a single loaded model, so ``model`` is largely
    informational (recorded with summaries, passed through in requests).
    """

    url: str = "http://localhost:8081"
    model: str = "dria-agent-a-3b.Q4_K_M.gguf"
    timeout_seconds: float = 120.0
    # The GPU idle-gate (ADR-0004 as amended 2026-08-12): defaults come from
    # the estate so a third transcription of slot/threshold never happens.
    # An empty slot disables the gate; an unreadable counter fails open.
    gpu_pci_slot: str = DGPU_PCI_SLOT
    gpu_busy_threshold: int = DEFAULT_BUSY_THRESHOLD


# --- Agent sub-configs ---


class Thresholds(BaseModel):
    """Absolute limits :meth:`SysAdminAgent._check_thresholds` alerts on.

    **CPU is deliberately absent, and it is the one resource here that is
    watched by history rather than by a limit.**  The pair that used to
    sit between RAM and GPU — ``cpu_sustained_percent: 90`` and
    ``cpu_sustained_minutes: 10`` — was declared in the first commit and
    never read by anything, in either direction, across the whole
    history.  It could not have been read as written: ``_check_thresholds``
    is handed a single :class:`ResourceSnapshot`, so *sustained over ten
    minutes* is not a question its argument can answer, and the
    instrument that can — :mod:`sysadmin.monitor.anomaly`, a z-score over
    ``resource_snapshots`` — has owned CPU since Session 17.

    Removed on 2026-09-14 because the measurement inverts the obvious
    reading.  A fixed 90% rule is not a missing safeguard on this box, it
    is the wrong one: across 3,497 snapshots the CPU median is **1.7%**
    and the longest run at or above 90% is **one** five-minute sample
    against a declared ten minutes — an empty population — while
    ``Unusual CPU usage`` has been raised **67** times, firing at 24-26%
    and catching the 98.7% spike itself at 7.2 sigma.  A leaf that reads
    as an armed alarm and arms nothing is worse than an absent one, which
    is ``SNAG-CFG-001``'s shape with the consumer and the record the
    other way round.  The argument for an absolute *backstop* — a box
    that drifts to a permanent 95% makes that its own normal and goes
    quiet under a z-score — survives on ``ideas.md`` rather than here,
    where it would be configuration for a check nothing performs.
    """

    disk_warning_percent: int = 80
    disk_critical_percent: int = 90
    ram_warning_percent: int = 85
    gpu_temp_warning_c: int = 90
    gpu_vram_warning_percent: int = 90


class AnomalyConfig(BaseModel):
    """Z-score anomaly detection over ``resource_snapshots`` history.

    Complements the fixed :class:`Thresholds` — flags values that are
    unusual *for this machine* even when they sit below a hard limit.

    - ``window_days``   — how much history the rolling mean/stdev uses
    - ``min_samples``   — cold-start guard; fewer snapshots → no flagging
    - ``min_stdev``     — near-constant series would produce huge/infinite
      z-scores, so a series flatter than this is skipped entirely
    """

    enabled: bool = True
    window_days: int = 7
    z_threshold: float = 3.0
    min_samples: int = 30
    min_stdev: float = 1.0
    severity: str = "warning"


class ReliabilityGradeBands(BaseModel):
    """Score thresholds mapping a reliability score (0-100) to a grade.

    Set higher than the *repository* health bands on purpose.  Those left
    with the projects domain on 2026-08-13 (ADR-0005) and are
    estate-manager's now — this docstring named the local
    ``HealthGradeBands`` class until Session 236 deleted it with the rest
    of the organiser's unread configuration, and a ``:class:`` reference
    to a class that no longer exists is worse than the plain noun.  The
    comparison itself is unaffected: a repository scoring 80 is tidy
    enough, while a service unavailable for a fifth of the week is not
    "healthy" by any reading, so the reliable band starts at 95 — roughly
    "no more than one bad check-run this week".
    """

    reliable_min: int = 95
    degraded_min: int = 85
    unreliable_min: int = 60


class ReliabilityConfig(BaseModel):
    """Per-service reliability scoring (Session 25, Tier 1).

    ``window_days`` is capped in practice by ``service_health``'s
    retention (30 days by default): a longer window silently narrows to
    however much history survives the nightly purge, so widening this
    means widening retention too.
    """

    enabled: bool = True
    window_days: int = 7
    grade_bands: ReliabilityGradeBands = Field(default_factory=ReliabilityGradeBands)


class ServiceActionsConfig(BaseModel):
    """Ranked service advice (Session 25, Tier 2) — ``GET /api/services/actions``.

    Advice only.  Nothing here restarts, re-times or edits anything; the
    endpoint is GET-only and a test asserts it, for the reason
    ``/api/units/*`` is — the remedy for an unreliable service is a fix
    in the service or an edit to a hand-curated file.

    **``flap_min_episodes`` is invented and says so**, unlike
    ``timer_stale_multiplier`` below.  One outage is an outage and two
    could be one fault with a brief recovery in the middle, so three is
    where a repeat starts looking like a pattern — but nothing on this
    box measures where that line actually falls, and the honest
    comparison would need a labelled set of "this was one fault" against
    "these were separate".  It is ``NOISE_MIN_OCCURRENCES``'s status,
    stated the same way: a number picked to be defensible rather than one
    derived from anything.

    **``timer_stale_multiplier`` is derived, and derived by reuse.**  It
    is :attr:`SelfMonitorConfig.stall_grace_multiplier`'s 3.0, for that
    field's own argument: a schedule that has missed *one* firing is
    merely late and clears itself on the next tick, so flagging at 2x
    charges faults that were about to fix themselves, and an alarm that
    cries wolf stops being read.  Two misses is a pattern.  Writing a
    second number here would be a second statement of one judgement that
    can drift from the first — ``max_priority_for`` against
    ``PRIORITY_MAP``'s rule, one config section over.

    **``timer_lookback_days`` is deliberately not
    ``ReliabilityConfig.window_days``**, and the two genuinely disagree.
    A cadence is a property of the schedule rather than of the scoring
    window: ``estate-manager-review-timer`` is weekly, so a 7-day window
    observes one firing and therefore *zero* intervals, and a staleness
    rule built on the scoring window would be structurally blind to every
    weekly timer on this box.  Capped in practice by ``service_health``
    retention exactly as ``window_days`` is.
    """

    enabled: bool = True
    #: Separate outages before a service is called flapping.  Invented.
    flap_min_episodes: int = 3
    #: Multiples of the observed cadence before an armed timer that has
    #: stopped firing is reported.  ``stall_grace_multiplier``'s number.
    timer_stale_multiplier: float = 3.0
    #: How far back to observe timer firings.  Wider than the scoring
    #: window on purpose — see the class docstring.
    timer_lookback_days: int = 30
    #: Rows returned by default.  ``total_available`` reports what
    #: existed before the cut, so a saturated list cannot read as
    #: "that is all there is".
    limit: int = 20


class CollationCheckConfig(BaseModel):
    """Stale-collation detection (``SNAG-DB-002``).

    One knob, and only one.  Severity is fixed in
    :data:`sysadmin.monitor.collation.COLLATION_SEVERITY` rather than
    exposed here: ``critical`` breaks through the DND windows by
    configuration and ``info`` sits below ``tray.notify_min_severity`` on
    this box, so two of the four values turn the check into either an
    interruption or silence, and the reasoning for ``warning`` belongs
    beside the code that acts on it.

    There is no per-database allowlist either.  Deciding which of the
    cluster's databases "matter" needs a second registry of estate facts
    living in this repository, which is the duplication
    ``~/projects/estate-manager`` exists to prevent — and a test database
    is where a wrong-ordering bug is cheapest to find.
    """

    enabled: bool = True


class JournalHorizonConfig(BaseModel):
    """The journal's window and the core-dump loops that shorten it.

    See :mod:`sysadmin.monitor.journal_horizon`.  Severity is fixed there
    for collation's reason.

    ``min_window_days`` is 7 because a weekly timer's records must
    survive until it next fires, or every reader that looks for its last
    run finds nothing: Session 413's three red push-gate tests were that.
    ``loop_count`` is 10 an hour per executable: three dumps from three
    programs in the day to 2026-10-23, and 11,963 from one in baloo's
    worst hour, so 10 sits far from both.

    ``flood_lines`` is 250,000 an hour per identifier: the busiest
    program that is not a fault peaked at 112,538 in a trailing hour and
    Steam's flood at 682,662, measured 2026-12-13 over the whole retained
    journal (the module's rule 5).
    """

    enabled: bool = True
    min_window_days: float = Field(default=7.0, gt=0)
    loop_count: int = Field(default=10, ge=1)
    loop_window_minutes: int = Field(default=60, ge=1)
    flood_lines: int = Field(default=250_000, ge=1)
    flood_window_minutes: int = Field(default=60, ge=1)


class SysAdminAgentConfig(BaseModel):
    """Monitoring agent settings.

    The service list is deliberately absent. Per-service topology lives in
    services.yaml, keyed by project id — see
    :mod:`sysadmin.monitor.services`. It was in two places before this
    (here and projects.yaml), which is how seven project units ended up
    filed under "sysadmin" with comments explaining why.
    """

    enabled: bool = True
    health_check_interval_seconds: int = 300
    thresholds: Thresholds = Field(default_factory=Thresholds)
    anomaly: AnomalyConfig = Field(default_factory=AnomalyConfig)
    reliability: ReliabilityConfig = Field(default_factory=ReliabilityConfig)
    service_actions: ServiceActionsConfig = Field(
        default_factory=ServiceActionsConfig
    )
    collation: CollationCheckConfig = Field(default_factory=CollationCheckConfig)
    journal_horizon: JournalHorizonConfig = Field(
        default_factory=JournalHorizonConfig
    )
    #: Weekly LLM-narrated system health review (Session 25, Tier 3) —
    #: ``GET /api/sysadmin/review``.  Named on this agent rather than in
    #: ``schedules`` beside its clock because that is where the other two
    #: reviews' enable flags live (``agents.file_organiser.weekly_review``,
    #: ``agents.log_aggregator.weekly_review``), and a third convention
    #: for one kind of switch is a reader's problem rather than a
    #: writer's.
    weekly_review: bool = True


class FileActionsConfig(BaseModel):
    """Mutating filesystem actions (``POST /api/files/organise``, ``/clean/*``).

    Every action defaults to a dry run; the caller must send ``confirm: true``
    to touch the filesystem.  These settings bound *what* an action may do:

    - ``enabled`` — master kill switch; false → every action endpoint 409s
    - ``category_folders`` — category → destination folder, relative to the
      agent's ``scan_root`` (absolute paths are also accepted).  Retarget a
      category here rather than in code.
    - ``allow_permanent_delete`` — defence in depth.  Deletion normally means
      "move to the XDG trash".  When the trash is unusable (e.g. the file is
      on another filesystem) the operation is *skipped* unless the request
      sets ``force_delete: true`` **and** this flag is true.
    - ``max_operations`` — hard cap on the size of a single action's manifest.
    """

    enabled: bool = True
    category_folders: dict[str, str] = Field(
        default_factory=lambda: {
            "images": "Pictures",
            "videos": "Videos",
            "documents": "Documents",
            "audio": "Music",
            "books": "Books",
            "archives": "Archives",
        }
    )
    downloads_dir: str = "Downloads"
    archive_dir: str = "Archives/Downloads"
    duplicate_strategy: str = "newest"  # newest | largest
    # PDF routing heuristic — see sysadmin/services/file_actions.py
    pdf_book_min_pages: int = 50
    pdf_book_min_mb: float = 5.0
    max_operations: int = 200
    allow_permanent_delete: bool = False
    # Freedesktop trash location. Empty → <scan_root>/.local/share/Trash,
    # the spec default for $XDG_DATA_HOME/Trash (no env vars are read).
    trash_dir: str | None = None
    # Code files sitting loose in the scan root are *flagged only*, never moved
    code_extensions: list[str] = Field(
        default_factory=lambda: [
            ".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".c", ".cpp",
            ".h", ".hpp", ".java", ".rb", ".sh", ".php", ".lua", ".sql",
        ]
    )


class FileOrganiserConfig(BaseModel):
    enabled: bool = True
    scan_interval_hours: int = 24
    scan_root: str = "/home/gaddi"
    # No ``output_dir``: this agent's findings land in ``file_audits`` and
    # are served from ``/api/files/*``.  The leaf came across in the port
    # from ``home_audit.py``, whose ``CONFIG`` dict this class mirrors
    # field for field and which does write a markdown report to a
    # directory — the evolved agent replaced that destination with a
    # table and the setting arrived anyway.  Removed 2026-09-14, unread
    # since the first commit.
    stale_days: int = 180
    downloads_stale_days: int = 30
    large_file_mb: int = 100
    similarity_threshold: float = 0.75
    # Weekly LLM-narrated disk review (Session 24 Tier 3).  Generation
    # falls back to a deterministic digest when llama-server is down, so
    # disabling this stops the *schedule*, not just the inference.
    weekly_review: bool = True
    # Reclaimable-space milestones (MB) for the /api/files/trends forecast —
    # the endpoint projects the date each one will be reached.  Absolute,
    # never counted from today's total, and a ladder so the rungs above
    # that total are always some (docs/design/files.md, Session 342).
    reclaimable_milestones_mb: list[int] = Field(
        default_factory=lambda: [1024, 5120, 10240, 25600, 51200, 102400]
    )
    skip_dirs: list[str] = Field(
        default_factory=lambda: [
            ".git", ".cache", ".local", ".config", ".var",
            ".mozilla", ".steam", "node_modules", "__pycache__", ".venv",
        ]
    )
    actions: FileActionsConfig = Field(default_factory=FileActionsConfig)


class PortCheckConfig(BaseModel):
    """Session 26c — who actually holds each port (SNAG-UNITS-001's other half).

    Runs inside the unit sweep because it needs what the sweep already
    computed: which project each unit belongs to.  It is the one part of
    that sweep that shells out, which is why the code lives in
    :mod:`sysadmin.units.ports` and not in the deliberately pure
    :mod:`sysadmin.units.scan`.

    ``document`` points into **another repository**, and that is the
    unusual thing about this config block.  estate-manager's port
    registry is a markdown table in ``monitorable-project.md``; their
    audit reads it as its source of truth and so does this.  Reading it
    is a pointer, not a write — the estate rule that bites is about
    writing into another repository.  A moved or unreadable document
    disables the two registry comparisons and says so in
    ``findings['ports']['error']`` rather than reporting a clean sweep,
    which is the failure mode their own check guards with "an empty
    parse is never a conformant registry".

    ``audited_ranges`` and ``ignore_ports`` **duplicate** the estate's
    ``PortRegistryConfig``, for the reason
    :attr:`EstateJudgeConfig.base_url` duplicates ``services.yaml``:
    deriving them across a repository boundary would make this check go
    silently quiet the day the other side reorganises its config.  A
    test asserts the two agree, which is a failure someone reads rather
    than a lookup nobody sees fail.
    """

    enabled: bool = True
    #: The estate's port registry table.  Absolute, because this service
    #: runs with ``WorkingDirectory`` set to its own repository.
    document: str = (
        "~/projects/estate-manager/docs/guides/monitorable-project.md"
    )
    #: The registry's jurisdiction — application backends and frontends.
    #: Outside these, an unclaimed listener is sshd or Steam and means
    #: nothing.  Must match estate-manager's ``audit.ports.audited_ranges``.
    #:
    #: ``(1000, 1999)`` was added 2026-08-27 to follow estate-manager's
    #: ``e5c639c`` (their ADR-0056), which widened the band so the two
    #: third-party daemons their table had just claimed — 1716
    #: (kdeconnectd) and 1883 (the shared MQTT broker) — fall inside a
    #: jurisdiction rather than beside one.  ``SNAG-PORT-001``: the copy
    #: is deliberate and the drift was not, and the test below is what
    #: made the drift a failure someone reads.
    audited_ranges: list[tuple[int, int]] = Field(
        default_factory=lambda: [(1000, 1999), (3000, 3999), (8000, 8999)]
    )
    #: Ports inside a range that are deliberately not governed.  Each
    #: entry needs a reason in the yaml comment, or this becomes a place
    #: findings go to be forgotten.
    ignore_ports: list[int] = Field(default_factory=list)


class ServiceDiscoveryConfig(BaseModel):
    """Session 26 — cross-reference installed units against the estate.

    ``alert_threshold`` is a count of *actionable* findings (orphaned +
    unmonitored + host), and the alert it governs is a single rolled-up
    one, re-raised only when the count changes.  Per-unit alerts would
    repeat SNAG-AGENT-002.  Set to 0 to record findings and never alert
    — the Session 28 posture for a new detector whose first run lands
    twenty findings at once.
    """

    enabled: bool = True
    scan_interval_hours: int = 6
    user_unit_dir: str = "~/.config/systemd/user"
    # /etc/systemd/system only.  /usr/lib/systemd/system is the package
    # manager's territory and nothing there is ours to wire up; the
    # sweep additionally skips symlinks, which is how an *enabled* distro
    # unit appears in /etc.
    system_unit_dir: str = "/etc/systemd/system"
    alert_threshold: int = 5
    ports: PortCheckConfig = Field(default_factory=PortCheckConfig)


class EstateJudgeConfig(BaseModel):
    """Judging the estate's published surfaces (the judging swap).

    The estate manager publishes and never acts — it files audit
    findings rather than alerting, and it never grades its own scan
    (estate-manager ADR-0003, ADR-0004 §6).  This agent reads its five
    published surfaces on 8400 and decides what wakes a human.

    ``base_url`` duplicates the address already in ``services.yaml``
    under ``estate-manager-api``, and the duplication is deliberate
    rather than sloppy.  Deriving it from that entry would make this
    agent stop working when a service is renamed or given
    ``monitor: false`` — a silent failure with an unrelated cause, which
    is the shape this repository keeps filing snags about.  What keeps
    the two honest is a test
    (``tests/test_estate_judge_wiring.py``) asserting they agree, not a
    runtime lookup.

    **Which thresholds are measured and which are judgements** is worth
    knowing before moving one:

    - ``scan_max_age_hours`` / ``audit_max_age_hours`` are **derived**.
      ``estate-manager-scan.timer`` fires at 04:30 and
      ``estate-manager-audit.timer`` at 05:03, both daily, so 26 hours
      is one interval plus the two-hour margin the briefing already uses
      for ``facts.stale_sources``.  A shorter window alerts about a
      timer that is merely late.
    - ``queue_max_depth`` / ``queue_max_wait_seconds`` are **invented**,
      and say so here rather than in a docstring nobody opens.  Nothing
      on this box records what a normal GPU queue looks like, because
      until estate-manager's Session 3 there was no queue; these are
      starting points to be moved once a busy day has been observed.

      **The busy day arrived on 2026-08-30 and ``queue_max_wait_seconds``
      deliberately did not move.**  estate-manager's message
      ``d1939cf7`` announced that their weekly review now takes a GPU
      lease, so it queues behind ``venture-enrich-nightly`` every Monday
      and waits 915-1038 s — over this 900 every time.  Raising it is
      the obvious response and buys nothing: at any larger number the
      gauge still cannot tell a normal Monday from a stuck queue, and
      the Monday wait is bounded by another repository's timer, so the
      new number is one schedule change from being wrong again.  What
      moved was the *gauge* — ``judge_queue_invariants`` now reads
      ``oldest_unexplained_wait_seconds``, which is the same number with
      that cause masked out by the producer.  So this leaf is still
      invented and is now invented about a narrower question.

    - ``port_breach_max_rows`` is **invented** and is a shape guard
      rather than a tolerance — see its comment below.  It does not
      decide whether a breach is worth an alert (every one is); it
      decides when many of them stop being many faults.

    There is no threshold for ``dropped_total``, ``expired_total`` or
    ``grants_total``, and there must not be: they are lifetime
    ``count(*)`` values, so any rule on them raises a row no future
    state can clear.  See :mod:`sysadmin.estate.judgements` rule 1.
    """

    enabled: bool = True
    #: Must match ``estate-manager-api``'s entry in ``services.yaml``.
    base_url: str = "http://localhost:8400"
    #: Hourly: the producers change twice a day, and ``attention``
    #: re-walks ~26 manifests from disk per request, so a 300 s poll
    #: would have the estate reading the filesystem 288 times a day to
    #: serve unchanged data.  An hour is also the longest a nudge waits
    #: for its toast after the 04:30 scan.
    poll_interval_hours: int = 1
    scan_max_age_hours: float = 26.0
    audit_max_age_hours: float = 26.0
    queue_max_depth: int = 3
    queue_max_wait_seconds: float = 900.0
    #: Above this many unregistered listeners in one audit, the family
    #: collapses to a single roll-up row.  **Invented**, like the queue
    #: pair, and for a reason worth stating: this box has never had one.
    #: Every listening port today maps to a registry row, so the number
    #: is not "how many breaches are tolerable" but "how many at once
    #: stop being individual services and start being the registry
    #: itself" — a table moved, truncated or re-formatted.  Five is one
    #: more than the estate's whole check count and well under the
    #: fifteen ``SNAG-UNITS-002`` refused to ship as separate rows.
    port_breach_max_rows: int = 5
    #: Above this many health breaches, or this many idle nudges, in one
    #: poll, that family collapses to a single roll-up row.  The two are
    #: counted separately: they have separate producers inside the estate
    #: and fail separately, so one being broken must not hide the other.
    #:
    #: **Invented, and measured rather than guessed.**  The estate scores
    #: 26 projects, of which 12 are ``archived`` and therefore
    #: unreachable by construction (``effective_threshold`` returns 0 and
    #: the condition is ``score < 0``), leaving 14 that can breach; the
    #: eligible nudge population is 5.  Five therefore sits just under
    #: "every project that could" for both families, which is the
    #: question this number asks — not how many breaches are tolerable,
    #: but how many at once stop being repositories and start being the
    #: estate's arithmetic.  A fortnight away from the box makes every
    #: eligible project idle at once, and one row naming five is a better
    #: answer to that than five toasts.
    #:
    #: The same figure as ``port_breach_max_rows`` and for the same kind
    #: of reason, kept as a separate knob because the populations it is
    #: derived from are different and will move independently.
    attention_max_rows: int = 5
    #: How long a failed, hung or out-of-usage scheduled session stays an
    #: open ``critical`` row, phone item 4.  **Chosen, not measured**: a
    #: run's outcome is an event, so the row must close on a clock rather
    #: than on recovery (:func:`sysadmin.estate.judgements.judge_session_runs`
    #: rule 1).  22 hours closes it before the desk's 24-hour
    #: ``reminder_hours`` would restate it.  **Not 24**, though that was
    #: shipped first: the hourly poll drops the row at the first pull
    #: whose age passes the window, which at 24 is exactly 24 hours after
    #: the raise, a dead heat with the reminder (driven 2026-12-06 at
    #: three raise offsets), and a daemon restart moves the pull's phase
    #: by up to an hour.  At 22 the close comes by 23 hours after the
    #: raise whatever the phase.  Move it only with ``reminder_hours``.
    session_run_window_hours: float = 22.0


#: How a source's log records are encoded on the wire.
#:
#: ``text`` is one human-readable line and is the default, because it is
#: what fourteen of this box's fifteen journal sources emit.  ``json``
#: says the record is a JSON document whose ``message`` key holds the
#: human-readable part — a **declaration by the source**, never a guess
#: by the reader.
#:
#: A ``Literal`` rather than a free string so a typo fails at load, which
#: is the property ``services.yaml`` was built around: an id that names
#: nothing fails loudly, a path that names nothing fails silently.  It is
#: stated here rather than beside ``LogRef`` because both files funnel
#: into :class:`LogSource`, and a vocabulary written twice is the
#: ``chk_alert_agent``-against-``AGENT_NAMES`` shape.
LogFormat = Literal["text", "json"]


class LogSource(BaseModel):
    name: str
    type: str  # journalctl | file
    unit: str | None = None
    user: bool = False  # journal of a *user* unit (journalctl --user)
    path: str | None = None
    severity_filter: str = "warning"
    format: LogFormat = "text"


class LogNoiseEntry(BaseModel):
    """One fault signature the operator has judged to be noise.

    **Quietened, never suppressed** — Session 57's transient-holder rule,
    verbatim and for its reason.  A match still ingests, still counts,
    still appears in ``GET /api/logs/trends``, and still raises an alert
    row; what changes is that the row is ``info``, which is below
    ``tray.notify_min_severity`` on this box, so it stops interrupting.
    Dropping it instead would rebuild the defect that produced
    ``SNAG-CFG-001``: a decision taken by a consumer with nothing
    recording that it was taken.

    ``source`` **and** ``signature`` must both match, and the pair is the
    key rather than the signature alone.  ``Failed with result
    'exit-code'.`` is logged by six services on this box; marking it noise
    on the strength of one of them would silence a genuine failure in the
    other five.

    ``reason`` is a required field rather than a YAML comment, so
    ``GET /api/logs/actions`` can serve the operator's own justification
    back beside the row it silences.  The unit sweep keeps its reasoning
    in comments because nothing serves it; this is read by an endpoint,
    and a reason nobody can see is a reason nobody can review.
    """

    source: str
    #: The **normalised** signature, exactly as
    #: ``GET /api/logs/trends`` reports it — digit runs as ``N``, hex as
    #: ``0xN``.  Matching is exact and deliberately not a pattern: an
    #: over-broad regex here silences faults nobody chose to silence, and
    #: an exact match that stops matching because the wording changed
    #: fails *loud*, which is the safe direction.
    signature: str
    reason: str


class LogAggregatorConfig(BaseModel):
    enabled: bool = True
    poll_interval_seconds: int = 60
    sources: list[LogSource] = Field(default_factory=list)
    retention_days: int = 30
    #: Whether the weekly LLM-narrated log review runs (Session 27,
    #: Tier 3).  Replaces ``summarise_with_llm``, which gated
    #: ``LogAggregatorAgent.summarise()`` — a method with no caller in
    #: production, in the scheduler or in a test, so the flag was parsed
    #: by pydantic and read by nothing.  That is ``SNAG-CFG-001``'s
    #: shape, and this one is wired to a ``JobSpec`` whose presence a
    #: test asserts.
    weekly_review: bool = True

    #: How long a fault must go unobserved before its open alert is
    #: resolved.  This is the knob that makes a log alert a *state*: one
    #: row is raised per distinct fault signature and stays open while the
    #: fault keeps being logged, so the only honest recovery signal is
    #: silence.  Measured against the poll, not the fault — 15 minutes is
    #: 15 polls at the default ``poll_interval_seconds``, wide enough that
    #: an intermittent error is one incident rather than a flapping pair.
    #: Too short and a recurring fault is announced as recovered between
    #: occurrences, which is the flap the tray's cooldown exists to damp.
    alert_quiet_minutes: int = 15

    #: How long a declared signature's previous sighting still counts as
    #: "the last one", for the second-occurrence rung in
    #: :data:`~sysadmin.monitor.log_aggregator.CRITICAL_SIGNATURES`.
    #:
    #: **Invented, and it says so** — ``NOISE_MIN_OCCURRENCES``' and
    #: ``flap_min_episodes``' status, stated the same way.  What is
    #: measured is the population it has to separate: the three amdgpu
    #: MODE1 resets on 2026-09-03 fell at 11:24:55, 14:56:12 and
    #: 15:36:12, so the widest gap inside one bad session is **3 h 31 m**
    #: and the nearest previous reset is **five days** earlier
    #: (2026-08-29 22:00).  Every value between 4 h and ~100 h produces
    #: identical output on that population, so 24 h is chosen at the
    #: order-of-magnitude midpoint rather than fitted — and it is the
    #: same 24 h as ``self_monitor.escalate_after_hours`` and
    #: ``reminder_hours``, which is the only escalation gap this box
    #: otherwise has.
    #:
    #: Note what it deliberately is **not**: a window over which
    #: occurrences are summed.  A fault that fires twice inside one
    #: incident folds into one open row by ``alert_quiet_minutes``, so
    #: what this counts is *distinct raises* — a second incident, not a
    #: second line.
    critical_repeat_hours: float = 24.0

    #: Maximum entries taken from one read of one source.  A ceiling is
    #: unavoidable (this box has sustained 8.5 kernel messages a second
    #: for days); what was missing is that hitting it is now reported as
    #: ``details['truncated_sources']`` rather than showing up as a
    #: findings count that never moves (``SNAG-AGENT-005``).
    #:
    #: **Unchanged at 500 deliberately, because the number was never the
    #: problem.**  ``read_journal`` applied ``severity_filter`` in Python
    #: over lines this ceiling had already counted, so the budget was
    #: spent on entries about to be discarded: across the 2026-08-12
    #: kernel storm, 203,042 raw lines carried 81,216 storable ones —
    #: **40 %**.  Passing ``-p`` to journalctl makes it 100 % and stores
    #: an identical multiset, so the effective ceiling rose 2.5× with no
    #: edit here.  Raising it instead would have bought the same headroom
    #: at 2.5× the memory and left the waste in place.
    max_entries_per_read: int = 500

    #: Length of each half of ``GET /api/logs/trends``'s comparison, in
    #: days.  Seven because the ask was week-on-week, and because a
    #: 7 + 7 comparison fits inside ``retention_days`` (30) with room to
    #: spare — the rule ``reliability.window_days`` states one section
    #: down, that a window wider than retention silently narrows to
    #: whatever survives the nightly purge.
    trend_window_days: int = 7

    #: Ceiling on the number of distinct ``(source, severity, message)``
    #: groups the trend query returns.
    #:
    #: It exists because the collapse from rows to groups is a property
    #: of the data rather than a bound — a service embedding a request id
    #: in every line produces one group per line — and an unbounded
    #: ``SELECT`` over the table whose unboundedness is the problem is
    #: ``SNAG-AGENT-005``'s ``_open_alerts`` defect exactly.  Hitting it
    #: is reported as ``truncated``, never inferred.
    #:
    #: **It binds on this box.**  The first measurement was 44 groups;
    #: on 2026-09-30 it was 2,472, because ``kernel`` and one backend put
    #: a pid or a job id in every line.  What survives the cut is decided
    #: by :func:`sysadmin.monitor.log_query.trend_groups`' stated order,
    #: which keeps each message shape's oldest group first so that
    #: ``first_seen`` stays true (``SNAG-LOG-020``).
    #:
    #: **5,000, raised from 2,000 on 2026-09-30 after pricing it.**  At
    #: 2,000 the cut fell among groups with windowed rows: 2,582 groups,
    #: and the order needed 2,262 places to reach the last windowed one,
    #: so 9 signatures were served with a week's count too low.  The
    #: cost is the aggregate over every retained row, which the cap does
    #: not bound: 165 ms at 2,000 against 200 ms uncapped.  What it does
    #: bound is what is shipped and folded, about 5-7 µs a group: with
    #: 50,000 distinct messages added in a rolled-back transaction the
    #: report took 390 ms at 2,000, 405 ms at 5,000 and 450 ms at 10,000.
    #: So 5,000 keeps the bound and covers a burst that doubles today's
    #: windowed groups.  Past that, ``truncated`` says so again.
    trend_max_groups: int = 5000

    #: Signatures the operator has judged to be noise.  A match is raised
    #: at ``info`` instead of ``warning``/``critical`` — see
    #: :class:`LogNoiseEntry` for why quietening rather than dropping,
    #: and why the key is ``(source, signature)`` rather than the
    #: signature alone.
    known_noise: list[LogNoiseEntry] = Field(default_factory=list)


# projects.yaml was retired in Session 35 Phase 4.  Project identity,
# declared status and per-project alert thresholds now live in a
# ``.project.yaml`` manifest inside each repository, read through
# :mod:`estate.registry`; services live in services.yaml.  The file
# itself is kept as docs/projects-registry-legacy.yaml, because its
# comments were the only record of several decisions and those move into
# ``decisions:`` blocks by hand, one project at a time.


class DndScheduleWindow(BaseModel):
    """A time window during which DND is automatically active."""

    start: str = "23:00"  # HH:MM (24h)
    end: str = "07:00"


class DndConfig(BaseModel):
    """Do Not Disturb configuration."""

    enabled: bool = False  # manual toggle default (runtime-overridable)
    schedule: list[DndScheduleWindow] = Field(default_factory=list)
    allow_critical: bool = True  # critical alerts break through DND


class DesktopNotificationsConfig(BaseModel):
    """The daemon's own desktop notifications (``sysadmin/monitor/desktop.py``).

    Read by nothing between Phase 3 and 2026-08-11 (SNAG-CFG-001): the
    tray took over speaking, brought its own ``tray.notify_min_severity``
    key, and this section stayed in config.yaml looking like the knob
    that decided whether an alert was heard.  It now drives a real
    notifier — one that deliberately stays quiet whenever the tray is
    doing the job, so the two never both toast the same alert.

    ``min_severity`` therefore governs *the tray's understudy*, not the
    tray.  Raising it here silences the daemon and leaves the tray as
    loud as it was.
    """

    enabled: bool = True
    min_severity: str = "warning"  # info | warning | critical
    #: How recently the alerts route must have been polled for the daemon
    #: to consider the tray present and stay silent.  Three times the
    #: tray's 60-second ``alert_poll_seconds``, so one dropped poll (or a
    #: laptop resuming) does not produce a burst of daemon notifications
    #: for alerts the tray is about to show anyway.
    tray_grace_seconds: int = 180
    #: Hours a fault this daemon announced stays quiet before being
    #: restated (``SNAG-TRAY-007``).  ``0`` disables reminders entirely.
    #:
    #: The same 24 as ``sysadmin_tray``'s ``reminder_hours`` and derived
    #: the same way — it matches ``self_monitor.escalate_after_hours``,
    #: the only escalation gap configured on this box, so a family that
    #: owns a ladder reaches its loud rung as *news* before any reminder
    #: of its quiet rung is due.  Two speakers with different cadences
    #: would make the interval depend on which of them happened to be
    #: running, which is the thing the understudy exists to hide.
    reminder_hours: float = 24.0


class PaNotificationsConfig(BaseModel):
    enabled: bool = True
    min_severity: str = "critical"


class MqttNotificationsConfig(BaseModel):
    """Raised alerts published to the estate bus (``sysadmin/monitor/mqtt_alerts.py``).

    Session 39's "who watches the watchers" task, built 2026-10-01. The
    identity ``sysadmin-publisher`` is the estate's, declared in
    ``estate-manager/mqtt/dynsec.yaml`` with write access to
    ``estate/alerts/#`` only (role ``sysadmin-alerts-publisher``, their
    bug review M15, 2026-11-18; held by the broker alone since the owner
    deleted the shared ``estate-publisher`` role on 2026-11-27), so
    ``topic`` must stay under ``estate/alerts/`` or the broker drops the
    publish in silence; its password reaches this process as
    ``$CREDENTIALS_DIRECTORY/<credential>`` through ``LoadCredential=``
    on ``sysadmin.service`` (ADR-0003), so nothing here is a secret.

    **Off by default in the model, on in config.yaml.** A process started
    outside the unit — the suite, ``run-dev.sh`` — has no credentials
    directory, and a default that published from there would log a
    failure for every critical a test raises.
    """

    enabled: bool = False
    #: ``critical`` because it is measured, not because it is loud: 4
    #: critical rows in the seven days to 2026-10-01, every one a distinct
    #: title, against 111 warnings over 48 titles. The bus carries one
    #: message per raised row, so ``warning`` would be about sixteen a day.
    min_severity: str = "critical"  # info | warning | critical
    host: str = "127.0.0.1"
    port: int = 1883
    username: str = "sysadmin-publisher"
    #: The ``LoadCredential=`` id, not a path: the file is
    #: ``$CREDENTIALS_DIRECTORY/<credential>``.
    credential: str = "mqtt"
    topic: str = "estate/alerts/raised"
    #: ``mosquitto_pub`` runs off the event loop, so this bounds a thread,
    #: not every request on :8500.
    timeout_seconds: float = 5.0


class TrayNotificationsConfig(BaseModel):
    """The slice of ``notifications.tray:`` the *backend* needs.

    The tray owns this section and parses config.yaml itself
    (``sysadmin_tray/config.py``); its calm tunables — flap cooldown,
    escalation polls, digest mode — are presentation and never reach the
    backend, so they are deliberately absent here and ignored on load.

    ``mute_services`` is the exception.  It is not merely a toast
    suppressor: it is the only place a service contributed by
    projects.yaml can be declared *expected down*, because those entries
    are generated by ``ManagedProject.to_monitored_services`` and have no
    ``mute`` flag of their own.  Reliability scoring waives deductions
    for an expected-down service, so it has to read this list or half the
    estate could never be waived.
    """

    mute_services: list[str] = Field(default_factory=list)


#: Keys in config.yaml that belong to another parser, and which this
#: process must therefore neither declare nor judge (``SNAG-CFG-004``).
#:
#: ``config.yaml`` is read by two programs. The backend parses it through
#: the models in this file; ``sysadmin_tray/config.py`` parses the same
#: file for itself, with ``.get()`` walks, and owns the whole ``tray:``
#: section plus nine calm tunables under ``notifications.tray:``. Neither
#: model set is a superset of the other, which is why ``services.yaml``
#: can set ``extra="forbid"`` and this file cannot: that file has one
#: modelled owner and no foreign region.
#:
#: **Exempted by leaf, not by subtree.** ``mute_services`` is the one key
#: under ``notifications.tray:`` the backend genuinely reads — reliability
#: waives deductions for an expected-down service and this is the only
#: place a service contributed by a project manifest can be declared one
#: — so a subtree exemption would make ``mute_servicess`` silent, which is
#: the defect rebuilt inside its own fix. ``tray:`` is exempt whole,
#: because nothing here reads anything under it and holding a model of
#: another parser's section is the second-owner defect.
#:
#: Hand-written because :mod:`sysadmin.core` must not import the tray
#: (``tests/test_import_boundary.py``). Pinned instead against the tray's
#: own key lists by ``tests/test_config_keys.py`` — import where you can,
#: pin where you cannot, the treatment ``syslog_priority`` gets against
#: ``journal.PRIORITY_MAP``.
FOREIGN_KEYS: frozenset[str] = frozenset(
    {
        "tray",
        "notifications.tray.flap_cooldown_minutes",
        "notifications.tray.escalation_polls",
        "notifications.tray.coalesce_threshold",
        "notifications.tray.snooze_minutes",
        "notifications.tray.digest_mode",
        "notifications.tray.digest_interval_minutes",
        "notifications.tray.respect_desktop_dnd",
        "notifications.tray.reminder_hours",
        "notifications.tray.backend_unreachable_grace_seconds",
    }
)


class NotificationsConfig(BaseModel):
    desktop: DesktopNotificationsConfig = Field(
        default_factory=DesktopNotificationsConfig
    )
    tray: TrayNotificationsConfig = Field(default_factory=TrayNotificationsConfig)
    pa_notify: PaNotificationsConfig = Field(
        default_factory=PaNotificationsConfig
    )
    mqtt: MqttNotificationsConfig = Field(default_factory=MqttNotificationsConfig)
    dnd: DndConfig = Field(default_factory=DndConfig)


class SchedulesConfig(BaseModel):
    """Local times (server timezone) for the daily cron jobs in main.py."""

    briefing_hour: int = 6
    briefing_minute: int = 0
    retention_hour: int = 3
    retention_minute: int = 0
    # The weekly day shared by all three review jobs below. It is read by
    # each of them and named generically because that is now accurate:
    # one day, three readers. It carried a `review_hour`/`review_minute`
    # pair until 2026-08-30, scheduling the weekly *project* review; that
    # review left for estate-manager on 2026-08-13 (ADR-0005) and the two
    # leaves were parsed by pydantic and read by nothing for the
    # seventeen days between (SNAG-CFG-002). They are not reused: each
    # review names its own hour, so a leaf saying "review" generically
    # while scheduling one review among three is the ambiguity that
    # entry was about.
    review_day_of_week: str = "mon"
    # How long before the briefing the review chain's lease budget ends.
    #
    # **One number, three budgets.** Each weekly review derives its own
    # ``wait_seconds`` at dispatch as *deadline minus now*, where the
    # deadline is the briefing above less this margin — 55, 40 and 10
    # minutes from the 05:00, 05:15 and 05:45 slots. Three independent
    # budgets were refused: the estate's arbiter grants **one lease at a
    # time, FIFO on ``requested_at``, across every profile**, so all three
    # reviews are waiting for the same instant (the holder's release) and
    # a single deadline is what says so. Three leaves would be three
    # spellings of one boundary, free to drift apart.
    #
    # Derived rather than written as a clock time: the boundary is the
    # briefing, so a briefing moved to 07:00 moves the budget with it. A
    # literal ``"05:55"`` would go on being obeyed after it had stopped
    # relating to the thing it was chosen for.
    #
    # Five minutes is ~15x the worst observed chain: a generation here
    # takes 0.78-5.85 s and the arbiter ticks every 5 s, so three
    # serialised grants and their generations land inside ~20 s.
    review_lease_margin_minutes: int = 5
    # Weekly disk review — last of this repository's three, and still
    # ahead of the 06:00 briefing that carries their narratives. It was
    # placed here to sit *after* the weekly project review at 05:30 so
    # the 3B model did one generation at a time; that review left on
    # 2026-08-13 (ADR-0005) and 05:30 is not free either —
    # estate-manager-review.timer fires `Mon *-*-* 05:30:00` on this box
    # (re-verified 2026-08-30 with `systemctl --user cat`), another
    # repository's generation on the same 24 GB card. So the spacing
    # still holds for the reason it was chosen, against a different
    # neighbour.
    disk_review_hour: int = 5
    disk_review_minute: int = 45
    # Weekly log review — *ahead* of the other two rather than after
    # them, because the briefing at 06:00 is the fixed end of the chain
    # and 05:45 → 06:00 is the only gap left. The spacing is the one the
    # existing pair already assumes is enough for one generation: 15
    # minutes, 05:15 → 05:30 → 05:45 → 06:00, one llama-server
    # generation in flight at a time on a single shared card.
    log_review_hour: int = 5
    log_review_minute: int = 15
    # Weekly system health review — Session 25, Tier 3. At the *front* of
    # the chain, which is the only direction left. The 06:00 briefing is
    # the fixed end, 05:45 is the disk review, 05:15 is the log review,
    # and 05:30 is not free either: estate-manager-review.timer fires
    # `Mon *-*-* 05:30:00` on this box (verified 2026-08-25), and that is
    # another repository's llama-server generation on the same 24 GB
    # card. So the chain grows backwards and keeps the 15-minute spacing
    # the existing three already assume is enough for one generation:
    # 05:00 → 05:15 → 05:30 → 05:45 → 06:00.
    health_review_hour: int = 5
    health_review_minute: int = 0
    # Daily reliability snapshot — 02:00, an hour ahead of the 03:00
    # retention purge so the day's score is written before anything is
    # deleted from under it. Nothing reads these rows to serve a request
    # (GET /api/services/reliability recomputes live); they exist so the
    # score becomes trendable.
    reliability_hour: int = 2
    reliability_minute: int = 0
    # APScheduler's IntervalTrigger puts the *first* fire at now + interval,
    # so an agent whose interval exceeds the service's uptime between
    # restarts never runs at all (this is why file_organiser, at 24h, had
    # zero recorded runs). Hours-scale agents therefore get an explicit
    # first run shortly after startup.
    agent_first_run_delay_seconds: int = 60


class SelfMonitorConfig(BaseModel):
    """Self-monitoring of the agents themselves (``/api/sysadmin/self``).

    An agent is considered *stalled* when the time since its last recorded
    run exceeds ``interval × stall_grace_multiplier`` (floored at
    ``min_stall_grace_seconds`` so short-interval agents are not flagged
    by a single restart). The interval comes from each agent's own config
    section — the same values ``main.py`` registers with the scheduler.

    **``escalate_after_hours`` is the Session 39 knob, and it does not
    change detection at all.** A stall is alerted at ``warning`` the
    moment it is detected, exactly as before; this decides how long that
    warning may stand *unresolved* before the fault is restated at
    ``critical`` — the only severity the tray renders as a notification
    that persists on screen rather than expiring unseen. Lowering it
    makes the persistent alarm arrive sooner; it cannot make detection
    faster, which is ``stall_grace_multiplier``'s job. See
    :mod:`sysadmin.monitor.stalls`.

    24 hours is chosen against the *slowest* agent rather than the
    fastest. ``file_organiser`` and ``service_discovery`` run on 24-hour
    intervals, so a stall of theirs that is merely late — a restart, a
    missed tick — recovers within one interval. A gap shorter than that
    escalates faults that were about to clear themselves, and an alarm
    that cries wolf is how the persistent rung stops being read.
    """

    enabled: bool = True
    stall_grace_multiplier: float = 3.0
    min_stall_grace_seconds: int = 300
    recent_runs: int = 10
    #: Hours a ``warning`` stall may stand open before it is re-raised as
    #: ``critical``. 0 means "critical from the first detection".
    escalate_after_hours: float = 24.0
    #: Consecutive failed runs before :mod:`sysadmin.monitor.failures`
    #: speaks. **A count of runs, deliberately not a duration** — the
    #: opposite unit from ``escalate_after_hours`` two lines up, because
    #: ``agent_runs`` records a run rather than a schedule and "failing
    #: for three hours" cannot tell an agent that is failing apart from
    #: one that is not running. The latter is the stall family's
    #: question, and a time-based threshold here would silently merge
    #: the two.
    #:
    #: 2 rather than 1 because the news is "reproducible", not
    #: "happened": a single failure clears on the next run, which for
    #: ``log_aggregator`` is 60 seconds later. The trade is that a count
    #: is fast for a frequent agent (2 minutes) and slow for a daily one
    #: (2 days); raising it slows the daily agents further.
    failure_alert_threshold: int = 2

    @model_validator(mode="after")
    def _escalation_gap_is_not_negative(self) -> "SelfMonitorConfig":
        if self.escalate_after_hours < 0:
            raise ValueError(
                f"self_monitor.escalate_after_hours ({self.escalate_after_hours}) "
                "must be >= 0; a negative gap would escalate before it warned"
            )
        return self

    @model_validator(mode="after")
    def _failure_threshold_is_at_least_one(self) -> "SelfMonitorConfig":
        """0 would alert on every *successful* run.

        ``_consecutive_failures`` returns 0 for a healthy agent, and the
        family's test is ``>= threshold`` — so a threshold of 0 makes
        every agent permanently "failing", which is five criticals and a
        muted monitor rather than an obviously-wrong config.
        """
        if self.failure_alert_threshold < 1:
            raise ValueError(
                "self_monitor.failure_alert_threshold "
                f"({self.failure_alert_threshold}) must be >= 1; 0 would "
                "match every agent, including the ones that are fine"
            )
        return self


class EventsConfig(BaseModel):
    """Server-Sent Events stream (``GET /api/sysadmin/events``).

    ``heartbeat_seconds`` sets how often an SSE comment is written to an
    idle stream so proxies and clients do not drop it. ``max_queued_events``
    bounds each connected client's buffer — a client that cannot keep up
    loses its oldest events rather than stalling the publisher.
    """

    heartbeat_seconds: float = 20.0
    max_queued_events: int = 100
    retry_ms: int = 5000


class GameDetectorConfig(BaseModel):
    """The game detector (ADR-0016): which games it can see, and how often.

    ``games`` is the owner's list, executable name to game name, for
    games Steam does not launch.  A Steam launch needs no entry: its
    ``AppId`` names it from the app's manifest under ``steam_root``.
    """

    enabled: bool = True
    poll_interval_seconds: int = 60
    steam_root: str = "~/.local/share/Steam"
    games: dict[str, str] = Field(default_factory=dict)


class AgentsConfig(BaseModel):
    sysadmin: SysAdminAgentConfig = Field(default_factory=SysAdminAgentConfig)
    file_organiser: FileOrganiserConfig = Field(default_factory=FileOrganiserConfig)
    log_aggregator: LogAggregatorConfig = Field(default_factory=LogAggregatorConfig)
    service_discovery: ServiceDiscoveryConfig = Field(
        default_factory=ServiceDiscoveryConfig
    )
    estate_judge: EstateJudgeConfig = Field(default_factory=EstateJudgeConfig)
    game_detector: GameDetectorConfig = Field(default_factory=GameDetectorConfig)


# --- Root config ---


class AppConfig(BaseModel):
    service: ServiceConfig = Field(default_factory=ServiceConfig)
    api: ApiConfig = Field(default_factory=ApiConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    personal_assistant: PersonalAssistantConfig = Field(default_factory=PersonalAssistantConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    notifications: NotificationsConfig = Field(default_factory=NotificationsConfig)
    schedules: SchedulesConfig = Field(default_factory=SchedulesConfig)
    self_monitor: SelfMonitorConfig = Field(default_factory=SelfMonitorConfig)
    events: EventsConfig = Field(default_factory=EventsConfig)

    #: Where the estate's repositories live.  Top level since 2026-10-01
    #: (Session 308): until then it sat under ``agents.project_organiser``,
    #: an agent that left for the estate's 8400 service on 2026-08-13
    #: (ADR-0005), and none of its seven readers was that agent.  They are
    #: ``main.py`` and ``reload.py`` (the registry ``services.yaml`` is
    #: checked against), ``units/agent.py`` twice and ``units/router.py``
    #: (the root unit sweeps resolve projects through),
    #: ``monitor/routers/projects_managed.py``, and ``files/router.py``,
    #: where it is the file actions' safety fence.  ``reload.py`` lists it
    #: in ``LIVE_AT_STARTUP``: read at startup *and* rebuilt on every
    #: reload, so an edit owes no restart.
    projects_root: str = "/home/gaddi/projects"
    #: How deep registry discovery may look for project markers, handed
    #: to ``load_registry`` beside :attr:`projects_root`.  1 = immediate
    #: children only; 2 lets a *category* directory (one with no markers
    #: of its own, e.g. ``apps/``) hold projects.  Directories that ARE
    #: projects are never descended into, whatever the depth.  Handed to
    #: **every** ``load_registry`` call — ``main.py``, ``reload.py``,
    #: ``units/agent.py`` twice, ``units/router.py`` and
    #: ``monitor/routers/projects_managed.py`` — and an AST sweep in
    #: ``tests/test_services_registry.py`` refuses a call that leaves it
    #: out.  Until 2026-10-01 only ``units/agent.py`` passed it and the
    #: other four took the library's default, so setting the key to 1
    #: would have given the unit sweep a different project set from the
    #: registry ``services.yaml`` is checked against — the drift
    #: ``load_registry`` exists to remove.  Set in no shipped
    #: ``config.yaml``, so a sweep of the *file* reads it as dead — it
    #: is not.
    #:
    #: The default is the estate's, as ``gpu_pci_slot``'s is (Session
    #: 316).  It was a literal 2 until the estate went to 3 on 2026-10-01
    #: (their ADR-0235, message ``262209cd``): below level 2 a directory
    #: counts only if it carries ``.project.yaml``, so the extra level
    #: admits declared repositories and no plain clones.  At 2 this
    #: registry lacked ``work/clyde-automation/automation-side-income``,
    #: which the estate's has — two answers to "which repositories exist"
    #: on one box.  Following the constant rather than writing 3 means the
    #: next move needs no sitting here to agree.
    discovery_depth: int = DEFAULT_DEPTH

    agents: AgentsConfig = Field(default_factory=AgentsConfig)


# --- Singleton loader ---

_config: AppConfig | None = None


#: Repository root — this module sits at ``<root>/sysadmin/core/config.py``,
#: so config.yaml and projects.yaml are two levels up.  Kept as a named
#: constant because the depth changed when core/ was introduced and a bare
#: chain of ``.parent`` gives no clue what it is counting.
REPO_ROOT = Path(__file__).resolve().parents[2]


def default_config_path() -> Path:
    """config.yaml at the repository root, beside services.yaml."""
    return REPO_ROOT / "config.yaml"


def parse_config(config_path: Path | None = None) -> AppConfig:
    """Read and validate config.yaml **without** touching the singleton.

    Split out of :func:`load_config` for the reload path
    (:mod:`sysadmin.reload`), which must know whether the new file is
    valid *before* it replaces the one currently being served. A loader
    that validates and installs in one step can only fail halfway: the
    process ends up running a file nobody wrote, which is strictly worse
    than the restart the reload exists to avoid.
    """
    if config_path is None:
        config_path = default_config_path()

    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path) as f:
        raw = yaml.safe_load(f)

    return AppConfig.model_validate(raw or {})


def unknown_config_keys(config_path: Path | None = None) -> KeyReport:
    """Keys in config.yaml no model declares (``SNAG-CFG-004``).

    Reports; never refuses — see :mod:`sysadmin.core.config_keys` rule 1.
    Callers run this *after* a successful :func:`parse_config`, so an
    unknown key here is a line that was accepted and dropped rather than
    one that failed, and the report is the only thing that will ever say
    so out loud.
    """
    if config_path is None:
        config_path = default_config_path()
    return report_for_file(config_path, AppConfig, foreign=FOREIGN_KEYS)


def set_config(config: AppConfig) -> AppConfig:
    """Install an already-validated config into the process-wide slot."""
    global _config
    _config = config
    return _config


def load_config(config_path: Path | None = None) -> AppConfig:
    """Load and validate config from YAML file."""
    return set_config(parse_config(config_path))


def get_config() -> AppConfig:
    """Get the loaded config, loading from default path if needed."""
    global _config
    if _config is None:
        return load_config()
    return _config

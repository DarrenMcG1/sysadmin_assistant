# Ideas & Feature Requests

> **Quick Reference**: See [STATUS.md](STATUS.md) for overall project status
>
> **Related**: [tasks.md](tasks.md) | [snag_list.md](snag_list.md)
>
> **Last Updated**: 2026-12-27

---

## v2 — open since 2026-12-07

The feature freeze after 1.0 was lifted at the owner's word on
2026-12-07 (`CLAUDE.md`, "1.0, then a feature freeze, lifted
2026-12-07"); these lines may now be built, picked with the owner. The
inbox below predates the freeze.

- Honour a declared updater's window: while `alfred-live.service` is active, excuse the three Alfred timers it stops and hold `auto_restart` on `alfred` (Session 476, 2026-12-02, from estate message `de2b6d71`; judged in tasks.md's Session 476 rows, removed by Session 487 and readable at `51ae4b1`; both readings ship as known issues until one bites; Alfred said on 2026-12-02 that interrupting their migration is safe today, unenforced). **Picked by the owner on 2026-12-14** (Session 524). **Built 2026-12-14** (Session 525) as `updated_by`, keyed on the unit. Alfred deploys through the unit since 2026-12-15 (their `af1a5da1`); none was made by hand from then to 2026-12-26 (Session 562; `docs/design/services.md`, "The update window").
- Read the certificate served on 443 and alert ahead of its expiry, as a second witness beside `estate-manager-cert-timer`'s unit result (Session 455, 2026-11-17; *Explored & Rejected* below turned it down when every service was on localhost).

---

## Ideas Inbox

_Capture ideas here as they come up. Promote to tasks.md when ready to implement._

### 🧠 2026-10-01 — hold a `sysadmin*.service.d/` drop-in to git as well

Left out by Session 306 when it extended `tests/test_tray_launcher.py`'s
drift check to `/etc/systemd/system`. The check compares installed unit
*files*, so a drop-in directory beside one, in either unit directory, is
passed over, and a drop-in changes what systemd runs without the unit
file's bytes differing. None exists on this box today, and the repository
tracks no drop-in, so the rule would be "no `sysadmin*.service.d/` may
exist" until one is wanted. Promote it the day someone reaches for
`systemctl edit sysadmin`.

### 🧠 2026-09-29 — watch the broker's persisted state for a loss, not its crashes

Filed by Session 290 when it kept mosquitto's boot core dump at
`critical`. The dump is not a sign of the lost state: the loss followed
a *completed* exit-time save on a failed bind, twice with no crash at
all (2026-08-22 and 08-23), and the crash is what preserved the store on
seven other boots. A direct check would compare each start's `Restored N
retained messages` and `Restored N subscriptions` lines with the
previous start's, and raise when a count falls to zero from above zero.
It stays an idea because estate ADR-0216's gate removes the known cause,
and because the log aggregator judges one line at a time, so a
comparison across two starts would be a new kind of check, not a
declaration. Promote it if a post-gate boot shows a loss anyway.

### 🧠 2026-09-14 — an **absolute** CPU backstop, the check the deleted thresholds named

Filed by Session 237 when it removed `agents.sysadmin.thresholds.`
`cpu_sustained_percent` and `.cpu_sustained_minutes` from both halves of
the configuration. The leaves were declared in the **first commit** and
no commit since has ever given or taken away a reader, so nothing was
regressed by their removal — but the *question* they were pointing at is
real and is recorded here rather than in configuration for a check
nothing performs.

**What is already covered, and why the deletion was right.**
`_check_thresholds` is handed a single `ResourceSnapshot`, so *sustained
over ten minutes* was never a question its argument could answer. CPU is
watched instead by `sysadmin/monitor/anomaly.py`, a z-score over
`resource_snapshots` — which on this box is the better instrument by a
wide margin. Measured 2026-09-14 over 3,497 snapshots (2026-06-16
onward): CPU median **1.7%**, p95 **23%**, p99 **26.8%**; **two**
samples at or above 90%, both isolated, longest consecutive run **one**
five-minute sample against a declared ten. The declared check had an
**empty population across 90 days**. The z-score path raised `Unusual
CPU usage` **67** times in the same window, fires at **24–26%** — an
order of magnitude below the deleted 90% — and caught the 98.7% spike
itself at **7.2σ**.

**What is genuinely not covered, and it is a property of the code rather
than a worry.** A z-score is a *relative* instrument, so a box whose
baseline drifts up makes the new baseline its own normal. That is the
familiar half. The sharper half is `anomaly.py`'s flat-series guard:

```python
sigma = stdev(series)
if sigma < config.min_stdev:
    continue          # flat series — a z-score here would be meaningless
```

A machine pegged at a steady 95% has a *small* σ, so CPU is not merely
un-alerted, it is **dropped from the sweep entirely** — no row, no
`details`, nothing to read. `min_stdev` is 1.0 and this box currently
sits at σ **6.85**, so the guard is nowhere near firing; it is the exact
shape a backstop would exist to cover, and it is one line of code rather
than a hypothesis.

**Why this is an idea and not a task.** A family tuned against zero
observations is a guess with a number on it, which
`estate/judgements.py` rule 6 refuses in writing for the port family and
which `NOISE_MIN_OCCURRENCES` and `flap_min_episodes` both declare their
status about. There is nothing here to derive a threshold *from*: 90%
was invented, and so would 95% be.

Four things to settle before building it, none of them measured:

1. **Where it lives.** Not `_check_thresholds`, which cannot see
   history — the shape is `anomaly.py`'s, reading a window of
   `resource_snapshots`, which means it is a second reader of that
   table and needs a reason not to be a second owner of CPU's
   lifecycle.
2. **How it avoids speaking twice.** The anomaly family already raises
   `Unusual CPU usage` and `_threshold_keys` exists precisely so one
   family's suppression cannot manufacture a duplicate in the other. A
   backstop firing beside a z-score row about the same CPU is the
   second-owner defect this repository has found at six scales.
3. **Its resolve path.** A sustained condition recovers, so it needs
   either a `RESOLVABLE_TITLE_PATTERNS` entry or its own lifecycle —
   and `SNAG-AGENT-004`'s 24,097 resource rows are what a threshold
   family with no resolve path cost last time.
4. **A trigger, so it is re-opened by a count rather than by an
   argument.** The honest one is a measured non-empty population: any
   run of consecutive snapshots at or above some level lasting past one
   sample, or a 7-day CPU σ approaching `min_stdev` from above. Both
   are one query against `resource_snapshots` and neither needs this
   entry re-read to notice.

### ✅ Built 2026-09-13 — read the estate's three timer journals, now that their warnings are legible *(raised 2026-08-31; gate lifted by measurement and built the same day, see SETTLED below)*

Raised by estate-manager in message `76e0438b` §3 and **explicitly left
to us**: *"the estate is not asking for it and will not judge whether
they are there."* Filed rather than built, because the trade changed
today and the population is still empty.

`estate-manager-scan.service`, `-audit.service` and `-review.service`
have **no `log:` block at all** in `services.yaml`, so this repository
reads none of them. Until 2026-08-31 that cost nothing and the reason is
worth keeping: every line they wrote sat at `PRIORITY=6`, so a
`severity_filter: warning` entry would have read zero rows and looked
exactly like a working one. Their ADR-0079 puts a `<N>` prefix on the
records, so `llm_gpu_busy` and
`project_review_llm_unavailable_used_fallback` now arrive at priority 4
with their `extra=` numbers attached — the two records their ADR-0075 is
about.

**What makes this an idea and not a snag**: we already watch both timers
as `kind: timer`, which asserts the schedule is armed. Reading their
journals is a *different* question — whether the run did its job — and
that is `ideas.md`'s standing "silent-degradation detection" entry
arriving with a concrete first instance rather than a new defect.

Three things to settle before building it, none of them measured yet:

1. **The three units are `Type=oneshot`.** The sweep's own rule is that
   a oneshot is reported under its **timer**; a `log:` block hangs off
   the service, which holds no `[Install]`. Whether the two conventions
   collide here is unchecked.
2. **`format: json` would need the same live witness the API entry now
   has**, and its population would be genuinely empty rather than merely
   untriggered — the API's journal at least carries JSON at
   `PRIORITY=6`, and a weekly review's does not until it next runs.
3. **The 2026-09-07 scheduled action reads these by hand.** It says to
   read the `review_lease_*` warnings out of the review's journal with
   `journalctl --user`, so the first evidence about whether ingest is
   worth having arrives that morning **for free**. Building before then
   would be guessing at a population one already-scheduled reading will
   measure.

**Do not build this before 2026-09-07.** The scheduled action is the
measurement, and this repository has filed three entries whose ranking
was wrong because the population was assumed rather than counted.

**Measured 2026-09-13 by Session 223, which narrowed the gate to a
witness.** Over 14 days `estate-manager-scan.service` wrote **243**
lines, `estate-manager-audit.service` **277** and
`estate-manager-review.service` **221**, with `-p 4` returning **0** for
all three. It read that as the mechanism being *unwitnessed* and asked
for one non-INFO record from these three, carrying a `<N>`, before
building.

---

**SETTLED 2026-09-13 (Session 224) — the gate lifts, and it was asking
the wrong journals.**

**The witness existed, and has since 2026-08-31.** It is not in these
three and was never owed from them: the prefix is a property of the
estate's shared `configure_logging`, which **all four** of their entry
points call — `api.py:76`, `projects/cli.py:71`, `audit/cli.py:88` and
`summaries/cli.py:115`, the last three carrying an explicit `# ADR-0079`.
`resolve_format` picks the prefixing formatter by a **tty test**, so
every unit under systemd takes the same branch; none of the four
declares `ESTATE_LOG_FORMAT`. Asking three journals for evidence a
fourth had already supplied is what made this the fourth derivation.

Witnessed three ways, each measured on the box rather than read off
their ADR:

1. **In our own database.** `estate-manager-api.service` has had a
   `log:` block with `format: json` since 2026-08-31 (`services.yaml`),
   and `log_entries` holds **3,150** rows whose `raw_line` carries
   `PRIORITY=4` and **2** carrying `PRIORITY=3`, all in September, all
   from `estate_service.arbiter` and psycopg through that formatter.
   August's 26 are systemd's own `Failed with result 'exit-code'.`
   lines — precisely the "28 stored rows" that entry's comment predicted
   as the whole pre-ADR population.
2. **In the three journals, at INFO.** The handoff's premise that *"a
   level prefix is only observable on a record above INFO"* is **false**,
   and that is the correction worth carrying: `PRIORITY` is not the only
   observable, `MESSAGE`'s first byte is the second. The JSON formatter
   prepends `<N>` unconditionally
   (`return f"<{syslog_priority(record.levelno)}>{line}"`), yet **zero**
   records in the three journals begin with a literal `<N>` — which
   excludes `SyslogLevelPrefix=no` and leaves journald having consumed
   it. Measured, not assumed: `SyslogLevelPrefix=yes` and
   `StandardOutput=journal` on all four units.
3. **At the boundary.** The three carry **378** JSON records with the
   formatter's exact key order (`message`, `level`, `logger`,
   `timestamp`) and **zero** text records after the first JSON one —
   scan crossing 2026-08-31 08:00, audit 2026-09-01 05:03, review at its
   next weekly firing 2026-09-07 05:30. The boundary matches estate
   commit `b87869a` (2026-08-31), whose tree is clean, so the source read
   here **is** the source deployed.

**So neither option the handoff offered was the answer.** Deferring for
a non-INFO record from these three tests a property units do not have.
Asking estate-manager would have been friction we manufactured — the
answer was in our own `log_entries` table, which is the standing rule to
measure a dependency locally rather than take its published band.

**What actually remains is the population, and it is thinner than 30
days of silence.** Post-ADR runs are **27** (scan), **15** (audit) and
**2** (review, of which **one** under the JSON formatter), with **0**
application records above INFO in any of them. But the population is
*reachable and untriggered*, not structurally empty: their three paths
carry **13** `logger.warning`/`logger.error` call sites, including both
records ADR-0075 §4 is about — `llm_gpu_busy`
(`projects/llm.py:230`) and `project_review_llm_unavailable_used_fallback`
(`projects/review.py:456`), both on the **review** path, the one with a
single run behind it. A `severity_filter: warning` block would therefore
be a working monitor waiting for its first fault, which is what this
repository ships routinely and says so — the ports family and the estate
judge family both shipped with zero rows.

**Item 1 dissolves and item 2 is settled.** `LogRef.unit` is optional
and documented as inheriting `systemd.unit` *"rather than repeating
it"*, so a `log:` block on the existing `kind: timer` entry names
`unit: estate-manager-scan.service` explicitly and reads the service's
journal while the entry goes on asserting the timer's schedule. No
convention collides; it would be this file's first use of the field.
Item 2's live witness is the 378 JSON records above.

**The payoff is dated and was measured while settling this.** On
2026-09-07 05:30 the estate's review took GPU lease 56, POSTed to
llama-server on 8081, got **200 OK** and emitted no fallback warning —
the same morning our 05:00 health review recorded `llm_used = false`
(`SNAG-SCHED-004`). Their journal is an independent, timestamped witness
of another consumer's LLM outcome in the same slot window, and reading
it by hand is how that was learned today.

**Promoted to `tasks.md` and built the same day.** The gate that said
*"do not build this before 2026-09-07"* lifted on the measurement above,
and the three `log:` blocks went into `services.yaml` on the owner's
go-ahead — the file's first use of `LogRef.unit`, installed by SIGHUP
reload with `requires_restart: []`.

**The override turned out to be necessary rather than tidy**, which is
the one thing the settlement above had argued from the code rather than
from the box: the three *timer* journals carry **16** records each and
**zero** written by anything but systemd, so inheriting `systemd.unit`
would have ingested nothing and reported clean — this entry's own trap,
in the form nobody had looked for it in.

**Verified at the real reader rather than at the route.** Driven through
`read_journal` with each source's own declaration: **0** entries at the
declared `severity_filter: warning` and **414 / 500 / 239** one rung down
at `info`, so the zero is *zero-because-clean*. The `format: json`
declaration unwraps live — `message` reads
`weekly_project_review_generated` where `raw_line` keeps the envelope.

So the entry closes having shipped **untriggered**, exactly as the api
entry did on 2026-08-31, and for a reason that is measured rather than
assumed. The payoff below remains the first thing it should catch. See
`tasks.md`, Session 224, for the tests and the six mutations.
### ⛔ 2026-08-30 — split the GPU gate so the waiterless callers can take the window — **DEAD 2026-08-31, premise removed by the lease fix**

Announced by estate-manager in message `df4113cb` (their ADR-0074 §2) and
**not adopted** when that message was closed on 2026-08-30. Filed rather
than declined, because the remedy is sound and only the arithmetic is
against it.

**What it is.** `estate.gpu.sustained_busy` takes the minimum of four
reads half a second apart, which discards the ~1-in-120 transient the
single `ensure_gpu_idle` read cannot tell from real contention. The
library licenses it wherever nobody waits on the answer. Our three
`run_weekly_review` jobs qualify; the three `POST …/review/generate`
routes that reach the same function do not — so adopting it means pushing
the choice up to the six callers rather than classifying the function,
which is estate-manager's own remedy for `SNAG-ESTATE-090`.

**Why not now.** The full reasoning and every figure live in
`LLMClient.generate`'s docstring
([sysadmin/core/llm_client.py](../../sysadmin/core/llm_client.py)) — a
pointer rather than a copy, so the two cannot come to disagree. The
headline: it would rescue roughly one narrative every forty weeks.

**What would change the answer.** The routes ceasing to hold the request
open — dispatched to a task, answered 202 — which makes every invocation
waiterless and the window the intended use.
`tests/test_gpu_gate_invocations.py` is what notices.

---

**DEAD 2026-08-31 (Session 142), and it is the premise that went rather
than the arithmetic.** `SNAG-SCHED-003`'s fix gave the three
`run_weekly_review` jobs a GPU lease, and a lease-holder passes
`gpu_lease_held=True` and **skips the gate entirely** — the arbiter has
already read the card on its behalf, as a retry rather than a refusal,
and holds it until release. So the sentence above that *"our three
`run_weekly_review` jobs qualify"* is false as of `53342dd`: the
waiterless invocation no longer reaches the gate at all.

**Three consequences, and the middle one is why this is dead rather than
deferred.**

1. `sustained_busy`'s population here is now **empty** — what is left in
   the gate is the three `POST …/review/generate` routes alone, which is
   precisely the class the single read is *right* for. The refusal
   recorded in `LLMClient.generate` is therefore **stronger** than when
   it was written, not weaker.
2. The window's entire benefit was rescuing the ~1-in-120 transient on
   the waiterless path. That path is gone, so the benefit is not smaller
   — it is **zero**, and no arithmetic can move it.
3. The "what would change the answer" clause above is stale in its own
   right. The routes going 202 would now make every invocation waiterless
   *and leaseless*, which argues for extending the lease rather than
   adopting the window.

**Not deleted, and not reopened as a task.** The estate announced it
(message `df4113cb`, their ADR-0074 §2) and this repository declined it
with a measurement; deleting the entry would take the record of that
exchange with it, and a future sitting reading their ADR would have no
answer here. What it must not stay is an idea that reads as available —
a document stating what is owed after it stopped being owed is
`SNAG-ESTATE-008`'s shape, and `ideas.md` is the one roadmap file with no
claims-checker over it, so nothing but a sitting would ever have said so.

### 🧠 2026-08-28 — adopt `estate.provenance.checkout()` for the cross-repo checks' evidence line

Recommended by estate-manager in message `8c1706d3` (their ADR-0057) and
**not adopted** when that message was closed on 2026-08-28. Filed rather
than declined, because the argument for it is one we have no counter to.

**What it is.** `estate.provenance.checkout()` reports the running
package's commit, the last commit to touch the package, and whether the
working tree is clean; `.describe()` renders that as one string.

**What we do instead.** `snag_claims.estate_module_state` reads *their*
tree — `git log` over the modules a probe is about to drive — and reports
whether those modules are committed. It exists because
`cross-repo-instrument-must-be-public` requires their commit state
recorded beside a verdict: a `mismatch` measured against a committed fix
means close the entry, one measured against an edit in flight means wait,
and the two have opposite remedies.

**Why theirs is stronger, measured rather than argued.** Ours reports
provenance of the *files on disk*; `checkout()` reports provenance of the
*code that answered*. Those part exactly when it matters — estate-lib is
an editable install with no rollout gate, so a running process can be
executing something the tree no longer says. They measured that
`checkout().describe()` would have read `DIRTY` at 14:12 on 2026-08-27,
which is inside the window our own probe was driving them.

**Why it is not a tail-end job.** Four cross-repo checks carry that
evidence line and each has falsifications pinned to its wording, so this
is a change to what every one of them *reports*, not to how one of them
reads. It also needs deciding whether the two readings are complementary
— their commit for the code that ran, ours for the modules a probe names
— rather than one replacing the other, because a probe driving a module
their running package does not import is a case `checkout()` alone cannot
speak about.

**Not urgent.** No verdict here has yet been wrong because of it; the
gap is that one could be, silently, and we would not be able to tell.


### ✅ Built elsewhere 2026-12-06 — the estate as the estate's central nervous system *(raised 2026-08-11)*

**Closed by Session 482 on audit J's check** (estate message
`222889ad-8ade-4fb6-a697-0f16bbf35a31`, ruling J2): all three tracks
were built in estate-manager. Inference arbitration is their ADR-0007
queue with the lease ADRs 0076, 0090 and 0202; project state moved by
their ADR-0004 (ADR-0005 here); the briefing is
`service/estate_service/projects/briefing.py` there, and this
repository keeps its contributor's half, `/api/sysadmin/briefing/preview`.
The entry below is the record as it stood.

Raised by the estate owner while ADR-0002 was still being written, and it
enlarges that ADR rather than sitting beside it — the decisions taken are
in the **[ADR-0002 amendment](../adr/0002-estate-manager.md#amendment-2026-08-11-the-estate-is-a-service)**,
and this entry holds the programme and the numbers.

**The shape.** The estate manager becomes a service, not a document
repository: it arbitrates inference across the box, owns project state,
and aggregates the briefing. Apps (venture-assistant, SportsAnalyser,
sysadmin) contribute; Alfred is the frontend that renders. Alfred's own
workload component reads project state and turns items into its own work
items — pulling, which is the boundary its ADR-0064 already drew.

**Three tracks, and they are not equally ready.**

1. **Inference arbitration** — the motivating case, and the one with a
   found ceiling rather than an assumed one. `Conflicts=` + `After=` +
   `ExecStopPost` was built per the 2026-08-06 decision and works; what it
   cannot do is queue. Its measured defect is that **restoration is
   hand-wired in the evictor**, so every new GPU consumer must know about
   every existing one — already duplicated at four consumers. Ladder:
   probe (exists) → game-start signal (needs a runtime) → queue (needs
   persistence).
2. **Projects extraction** — answers ADR-0001's open question. Cheap for
   code (files in repos, tested import boundary, own timer), **not cheap
   for the interface**: 2 tables in the `sysadmin` schema, ~13 modules, a
   dozen endpoints, and Alfred pulling `briefing/preview` whose two
   headline sections *are* project data. Implies the briefing producer
   moves too, which closes the never-built per-app `GET /api/briefing`
   fan-out from 2026-08-06.
3. **Briefing inversion** — falls out of (2) rather than being chosen: the
   estate aggregates, sysadmin becomes one contributor among several.

**Numbers, so the scale is on the record rather than assumed.** Measured
2026-08-11: **5 active projects** on the board, **4 GPU consumers**
(`alfred-inference`, `venture-chat`, `venture-chat-large`,
`venture-assistant-backend`), one 24 GB card. `stalled_count: 0`. An estate
of five active projects is small, and a queue for four consumers is a
different proposition from a queue for forty — worth re-reading before the
service grows features.

**The constraint that governs all three**: sysadmin publishes alerts
directly with its own credential, and the estate owns provisioning only,
never delivery — otherwise the estate dying silences the alarm about the
estate dying, which is the Session 39 defect rebuilt inside its own fix.
**sysadmin does not move**, and watches the estate like any other unit.
The monitor must not own the things it monitors.

**Answered 2026-08-11, with what the measurements did to each answer.**

**Who watches the queue for correctness? sysadmin does** — "exactly what
it's built for", per the owner. That is the split that follows from a rule
already taken: **the estate emits the invariants (queue depth, oldest
waiting request, dropped count) and sysadmin judges them**, because the
monitor must not own the things it monitors. Note what this asks of the
estate that liveness does not: an endpoint whose *numbers* can be wrong
while the service is perfectly up.

**The policy is not a thing to design. It is built, twice, and the two
copies have already drifted.** The metric is `gpu_busy_percent`, read from
sysfs **by PCI slot**, threshold **25** — and the implementations are:

| | Alfred | venture-assistant |
|---|---|---|
| Where | `alfred/inference/guard.py` | `app/llm/guard.py` |
| Sampling | **min of 4 samples over ~2 s** | **one sample** |
| Mid-run | `pause_until_idle`, 600 s cap | defer only |
| Config key | `inference_gpu_busy_threshold` | `GPU_BUSY_THRESHOLD` |

Line 18 of each file carries the **same glob string**, and both carry the
same log message: *"GPU guard: no readable gpu_busy_percent under %s/%s —
dispatching unguarded"*. It was copied. **And Alfred's own docstring
states the failure mode the copy still has** — *"`gpu_busy_percent` is
total utilisation, so a read taken immediately after our own call still
shows our work"*, which is why it takes the minimum of several spread
samples and treats only *sustained* load as somebody else's.

This is the estate manager's case made concretely, and far better than
`operator_profile` made it: one policy, two implementations, already
diverged, with the weaker one carrying a defect the stronger one
documents. It is also the answer to attribution — **the minimum-of-samples
trick decides "is someone else holding the GPU" without ever needing to
know who**, so no per-process attribution is required. (Just as well:
`rocm-smi --showpids` reports no KFD processes because the models run
through Vulkan, and DRM fdinfo exposes no `drm-engine` fields, so
attribution is not available on this box at all.)

Two things to carry into the design rather than rediscover:

1. **Resolve the device by PCI slot, never by `cardN`.** Verified
   2026-08-11: `card0` is slot `0000:47:00.0`, the **idle iGPU** at 0%,
   while the dGPU is `card1`, slot `0000:03:00.0`, reading 58% then 100%
   within a minute. Alfred's ADR-0052 F2 records this and an index-based
   guard "would silently poll the wrong GPU and never fire". A session
   measuring with `rocm-smi` indices fell into exactly that trap while
   writing this entry.
2. **Fail open.** Unreadable counter ⇒ dispatch with a warning. Deliberate
   in both copies: a mis-set slot must degrade to "no guard", never to "no
   inference".

The gaming case is also already real rather than hypothetical: on
2026-07-23 an eval run against a live game took it **from 220 fps to 20**,
and the harness *"had even sampled `gpu_busy_percent` first — and written
80% into its own report before running anyway. It observed the problem and
recorded it instead of acting on it."* That is the estate's recurring
motif, and the same sentence could describe Session 39's stall alert.

Priority order has a recorded policy the unit files contradict: 2026-08-06
chose *"queue and wait, Alfred takes precedence"*, while `Conflicts=`
encodes **whoever started last wins**. Two policies, and the written one
is not the implemented one.

**Has anyone asked venture-assistant or SportsAnalyser?** The owner's
evidence was `operator_profile` — believed to be data duplicated into
venture-assistant that Alfred already held. **Checked, and it is not
duplication**, which changes what it is evidence *for*. Alfred's own
ideas.md entry, captured the same day at venture's phase 7 sign-off,
concludes the two are adjacent but distinct — Alfred's skills data is
employment-facing (gaps vs role specs, market demand), venture's is
venture-fit-facing plus fields "Alfred will never own" (weekly hours, risk
appetite, growth interests) — and therefore **"a sync must map, not
mirror"**. `operator_profile` is migration 013 and was not built. No
schema was duplicated and no build was wasted.

**The finding is one line further in, and it is better evidence than
duplication would have been.** That entry cites *"estate rule: no cross-DB
queries"* — and **the rule exists nowhere central.** estate-map.md carries
"one database per app" as a convention with grandfathered exceptions,
which governs where data lives, not who may query across it. So a named
rule is invoked inside one app's roadmap with no canonical statement
anywhere, and the next app either rediscovers it or contradicts it without
either being visible.

That is a **documents** problem, fixed by phase 1, needing no runtime. The
catch also depended entirely on the owner remembering at sign-off; nothing
on the box would have raised it.

**Ranked honestly, the evidence for the estate manager is**: (1) the GPU
guard copied into two repos and already drifted — a policy with two
implementations; (2) an estate rule cited by name with no canonical
statement; (3) `operator_profile`, which turned out to be a near-miss
resolved correctly rather than a duplication. The first is the strongest
and is what the owner meant by "tried and tested in both".
- **`GET /api/projects/next` returning 200 has expired one of ADR-0064's
  three reasons for deferral.** That is a reason for Alfred to re-examine
  on its own side, not a reason to build here. Neither of its two counted
  triggers fires (`stalled_count` 0 of 2, `count` 5 of 12).

### ✅ Promoted 2026-08-05 — the project-manager tier pattern in other domains

Sessions 21–23's three-tier ladder (measure → advice as data → periodic LLM
narrative) generalises, and all four candidates captured here are now
**Sessions 24–27 in [tasks.md](tasks.md)**, where the full detail lives:

| Session | Domain | Note |
|---|---|---|
| 24 | File organiser tiers | Currency is reclaimable bytes; also promotes the forecast maths out of the tray |
| 25 | Service reliability scoring | Scores services from `health_checks`/`alerts` history, which nothing reads today |
| 26 | Service discovery — unmonitored-unit detector | Directly requested; the mechanical backstop for [guides/monitorable-project.md](../guides/monitorable-project.md) |
| 27 | Log aggregator tiers | Coupled to SNAG-AGENT-002 — signature fingerprinting fixes both |

The detector ideas parked below feed **Session 24** as new Tier 1 findings:
once a finding exists, the advice for it follows automatically, which is the
payoff of the advice-mirrors-findings design.

### ✅ Built 2026-12-06 — silent-degradation detection, a service that is up but not doing its job *(raised 2026-08-06)*

**Closed by Session 482 on audit J's check** (estate message
`222889ad-8ade-4fb6-a697-0f16bbf35a31`, ruling J2): each of the three
detectors below has a counterpart. The residency assertion is
`sysadmin/monitor/gpu_residency.py` (`08a2235`); the startup-log
assertion is estate-manager's eighth audit check, `vram` (their
`b4961f7`), which reads each named unit's own most recent start against
its declared residency, with ADR-0007's poisoned-context predicate in
`sysadmin/monitor/gpu_context.py` beside it; the budget is the estate's
lease waiting for room (their ADR-0202) and the `vram_floor` judgement
in `sysadmin/estate/judgements.py`. The entry below is the record as it
stood.

Captured 2026-08-06, from a real case: `alfred-inference`, `venture-chat`
and `venture-embed` had every model loaded into system RAM instead of VRAM
since installation. Every signal this repo collects said healthy — the unit
was `active (running)`, `/health` returned 200, the GPU sat idle so both
apps' busy-% guards were satisfied. The fault is now fixed at source
(`~/.local/bin/wait-for-dgpu`), but **nothing here would have caught it**,
and it will not be the last of its kind.

The general shape: a service can be *up*, *responsive* and *wrong*. Health
checks answer "is it listening"; they never answer "is it doing what it was
configured to do". Candidate detectors, cheapest first:

- **GPU residency assertion** — cross-reference `rocm-smi` VRAM occupancy
  against the inference services that are supposed to be resident. Three
  llama-servers up and ~3 GB of VRAM in use is arithmetically impossible;
  that is a finding with no per-app cooperation needed. Complements the
  existing `gpu_vram_warning_percent` threshold, which only fires when VRAM
  is *too full* — the opposite failure
- **Startup-log assertions** — a per-service optional `expect_log:` /
  `forbid_log:` pattern checked once after start. `CPU_Mapped model buffer
  size` in a unit meant to be GPU-resident is a one-line rule. The log
  aggregator already reads these journals for errors; this reads them for
  *absence of an expected line*, which no current agent does
- **VRAM budget vs declared residency** — sum what the units claim they
  hold against card capacity and warn when a scheduled job cannot fit. The
  02:00 collision found on 2026-08-06 (24B needing ~14.8 GB against ~12.4 GB
  free with granite resident) was arithmetic anyone could have done, and
  nobody did, because no one place knew all three numbers

Overlaps Session 25 (service reliability scoring) — reliability history and
"up but wrong" are the same question asked over different windows — and
wants the same unit-parsing sweep as Session 26, so it is probably cheapest
taken alongside one of them rather than as its own session.

### Housekeeping follow-ups from the 2026-08-04 ~/projects reorganisation

**Kept by Session 482 on audit J's check** (estate message
`222889ad-8ade-4fb6-a697-0f16bbf35a31`, ruling J2), for the BudgetApp
case alone, to the 2027-02-01 reading. Three of the four are gone:
`apps/oanIt` and `apps/habitTracker` no longer exist; the
`personal_assistant` schema was dropped on 2026-08-14 and stands as an
empty tombstone; and the loader warning is moot, since `projects.yaml`
is retired and a project's path now comes from its own `.project.yaml`.
**The audit's pointer was wrong on the fourth**: measured 2026-12-06,
`~/projects/archive/BudgetApp` still holds `.venv` (46M) and `.venv1`
(304M). The entry below is the record as it stood.

The Tier 2 recommendations engine landed 2026-08-04 (Session 22:
`GET /api/projects/{name}/recommendations` + `GET /api/projects/actions`)
and now surfaces **missing remotes natively** — the six unbacked repos
appear as `risk` items in `/api/projects/actions` after every scan, so
that follow-up no longer needs a doc entry. The rest stay parked because
the scanner has no finding for them yet; each is really a *detector idea*:

- **apps/oanIt vs apps/habitTracker** — habitTracker contains
  `oanIt_Frontend`/`oanIt_backend` dirs; both trees have real content.
  Needs a manual look. (Detector idea: name-similarity duplicate flag.)
- **apps/BudgetApp venv clutter** — carries both `.venv` and `.venv1`
  (~290M, recreatable). (Detector idea: multiple/oversized venvs as a
  `hygiene` finding — the file organiser already hunts stale caches.)
- **Config loader could warn on nonexistent managed paths** — would have
  caught SNAG-CONF-001 immediately (also noted in snag_list.md).
- **Database occupancy is invisible to the file organiser** (found
  2026-08-06). The `projects` database is 16 GB, of which the **retired**
  `personal_assistant` schema is 15 GB across 821 tables — PA was retired
  2026-07-24. That is larger than the entire filesystem reclaim estimate,
  and the file organiser cannot see it: from the filesystem it is opaque
  bytes inside PostgreSQL's data directory, attributable to no project.
  A `pg_namespace`/`pg_database` size query joined to the archived-project
  list would surface it as a `reclaimable` finding in the Session 24
  currency. Dropping the schema itself stays a manual, confirmed action —
  irreversible, and the repos are archived on purpose.

### Rebuild the sysadmin web UI inside Alfred's frontend

The web dashboard was built in PersonalAssistant and died with it (2026-07-24);
the PyQt6 tray is currently the only UI. Alfred — PA's replacement — ships a
**Nuxt frontend on :3100**, which is the obvious host for a rebuild.

Nothing on the backend needs to change to make this possible:

- **The API is unchanged.** The same 25+ endpoints the PA dashboard consumed are
  still served on :8500, and their response shapes are now pinned by
  `sysadmin/core/contracts.py` (the tray's contracts) rather than hand-copied — so a
  web client and the tray can't drift apart the way they used to.
- **`GET /api/sysadmin/events`** (SSE, Session 17) means a browser client can
  subscribe with `EventSource` instead of polling, which the tray still doesn't
  do — the web UI could be the first real consumer.
- **Mutating routes are bearer-auth protected** (Session 12: service actions,
  alert ack, DND, scans, file actions). A browser UI therefore needs the
  API token, a systemd credential since 2026-10-20 — and since it can't hold a
  shared secret safely, the sane
  shape is for Alfred's *backend* to proxy the mutating calls and hold the token
  server-side, leaving the browser to hit read-only GETs directly. Worth
  deciding before any UI work starts, not after.
- **CORS** already lists `http://localhost:3100` / `http://127.0.0.1:3100` in
  `service.cors_origins`, added during the PA→Alfred migration.

Scope worth having on day one: the Overview/resource charts, the alerts list with
ack, and the Projects tab — the parts that benefit most from a big screen. The
Files tab's action endpoints (Session 18) are the higher-risk surface and should
follow, not lead.

---

_Promoted 2026-08-05:_

- Tier pattern in other domains (file organiser, service reliability,
  service discovery, log aggregator) → **Sessions 24–27**

_Promoted 2026-07-24:_

- File organisation & cleanup → **Session 18**
- Dashboard enhancements → **Session 19**
- Project management (branch cleanup, per-project thresholds, TODO cap) → **Session 20**
- Developer experience (shared models, drift guard, smoke test) → folded into **Sessions 13–14**
- Self-monitoring (self endpoint, SSE, anomaly detection) → **Session 17**
- Notifications — less obtrusive → **Session 16**

### Explored & Rejected

- ~~**SSL cert expiry checks**~~ — not needed for localhost-only services

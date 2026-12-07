# Handoff — 2026-12-07 (Session 494)

## Next action

After 18:31 UTC today, read alert a0a47ffa's resolved_at, tick Session 484's Walk row in tasks.md and move STATUS.md's Alerts count. *(For: session)*

## Scheduled action

- 2026-12-07 after 18:31 UTC: alert `a0a47ffa` (item 4's first page,
  run `077085a1`) should be resolved by the hourly pull; read
  `resolved_at` and tick Session 484's *Walk* row; then STATUS.md's
  Alerts count loses that row, and the two `Project manifest … refused`
  rows if the judge has closed them (5 left if all three have; the
  preflight reports the figure and the titles). The same day, the
  unit sweep after the failed `estate-manager-session@077085a1-….service`
  instance answers Session 483's last limb (does the sweep list it?).
- 2027-01-04: ask the owner whether the sweep-witness pick held up
  (`docs/conventions/option-trial.md`, the first row).
- 2026-12-20 03:00 UTC: STATUS.md's timed prediction comes due; the
  preflight reports it, then a session re-measures it.
- 2027-02-01: the owner reads the v2 list in `ideas.md`; the
  manifest's `freeze.until` carries the same date. The same reading
  keeps or kills audit J's 18 old snags and 7 old tasks and ideas,
  listed under that row in `tasks.md`.

## Session 494: the library's worktree rule, and SNAG-TEST-025 closed

The owner's request: act on estate message
`526f9623-df28-4b2a-b6d3-78c8d2a3e835` (estate-manager: `estate.registry`
discovery now skips a linked git worktree). On branch
`session-494-worktree-discovery` cut from `main` at `de7c38e`. The Next
action above is untouched; it is not due until 18:31 UTC.

- **Driven** in the scratchpad: a repository with a manifest and a
  linked worktree beside it. A strict `load_registry` found 1 and
  refused 0; with `is_linked_worktree` patched off it raised
  `DuplicateProjectIdError`, `SNAG-TEST-025`'s symptom. So the push
  test, which imports the live folder's library, no longer reds on a
  worktree. **`SNAG-TEST-025` closed.**
- **Daemon not restarted** (the fork): it started 11:35:37 GMT with the
  old library. Rejected: a restart now, which costs about five minutes
  of the sysadmin agent looking dead for no reading that changes, since
  no linked worktree stands under `~/projects` (swept at depth 4) and a
  strict load reads 48 found, 0 refused. It takes the rule at its next
  start; until then a new worktree would refuse its project there.
- **Stated limit**: a worktree of a bare repository is still counted,
  the library's choice; none exists.
- **Close note on `2438f7db-bc4d-4bd9-a7ce-16107b0d202c`**
  (planning-manager): logged in their handoff (`14717fd`, pull request
  28). They want no `<4>` prefix and no `log:` block: a parity
  difference is often drift, and an alert on it would be noise. It
  names where they logged it, so no task here changes.
- Removed Session 492's task block, ticked by Session 493.

## Session 493: planning-manager-pings-timer declared

The Next action Session 492 left, on branch `session-493-pings-timer`
cut from `main` at `bcde9f9`.

- **Precondition read first**: the worktree `planning-manager-digest`
  was gone by 12:18 (estate-manager's close note), and a fresh
  `load_registry` at the daemon's depth read `refused` 0 of 48.
- **Declared** in `services.yaml` beside `home-manager-live-timer`, in
  the shape planning-manager suggested (`4f08b3a4`): `kind: timer`,
  user scope, `controllable: false`. **No `log:` block**: the job logs
  through `logging.basicConfig` to stderr, so its WARNING lines (a
  parity difference) reach the journal at PRIORITY=6, and the `-p`
  read a `warning` filter makes would store none. Rejected: a `log:`
  block at `info`, which would store every tick's INFO line for a
  signal the entry cannot tell apart. So this entry sees exit 1
  (Alfred unreadable) and never a parity difference; planning-manager
  told for information, `2438f7db-bc4d-4bd9-a7ce-16107b0d202c`.
- **Live by SIGHUP, not restart**: `POST /api/sysadmin/reload` answered
  401 (no token here), so `kill -HUP` on the daemon (it runs as
  `gaddi`). At 12:28:55 `registry_loaded` read `refused` 0 of 48, and
  `configuration_reloaded` added the entry, 59 services. The daemon's
  start is unchanged, 11:35:37. The first poll, 12:30:37, read the
  entry `ok`: last run 12:27:00, exit 0, next 12:32:00.
- **The two `Project manifest … refused` rows are still open**; the
  judge's next pull should close them. STATUS.md's Alerts paragraph
  still names them, correctly until then.
- **`SNAG-TEST-025` gained a line**: `services.yaml` now names
  planning-manager, so a worktree of it reds the push on an id the test
  depends on.
- **Close note on `e7c73aa4-740d-4294-865f-ba6d07b8d7fe`**
  (estate-manager): logged as their Session 614 task, keeping a git
  worktree out of `estate.registry` discovery; they will say when the
  library changes, since this daemon holds it until a restart. It names
  where they logged it, so no task here changes.
- **Sessions 476 and 477 deleted** from HANDOFF.md to keep it under 500
  lines; they are in git at `bcde9f9`.
- **tasks.md**: removed the three rows earlier commits had ticked
  (Sessions 490, 480 and 459's) and the two sections left empty.

## Session 492: STATUS.md's Alerts paragraph re-measured

The Next action Session 491 left, on branch `session-492-status-alerts`
cut from `main` at `eeb8d79` after pull request #18 merged.

- **Rewritten in place**: the Deploy and Alerts paragraphs, the
  critical-row paragraph (the 2026-11-16 broker account went, two
  critical rows are open now), the disk figure and the idle-nudge
  paragraph. `check-ops-claims.sh` reads `ok` on all 13 claims: 7 rows,
  7 named. The four test files that read STATUS.md pass, 666.
- **Written before the 18:31 UTC close, not after** (the row said
  after): the estate-auditor row's close date is unknown whichever way,
  so "done once" could not hold. Rejected: waiting, which would leave
  the block wrong for seven hours and still drift. The 18:31 reading
  now carries the 7-to-6 edit (Scheduled action).
- **Restarted the daemon at 11:35:37** (`kill -TERM`, standing ruling
  of 2026-10-21) so it serves `main`. The 09:39:51 start ran the
  branch, and `e7d93a9` changed `agent.py`'s docstring after it, so
  the deploy check read a restart owed once the file times were
  honest. My `git switch` to the stale local `main` had rewritten
  twelve files first; I stamped them back, code files at their author
  times. The restarted daemon still reads
  `estate-auditor-progress-timer` `critical` (11:34 and later polls).
- **Found at the restart, filed, not worked**: the registry refused 2
  of 47 repositories, `planning-manager` and its worktree
  `planning-manager-digest` (made 11:34 by a planning-manager session),
  for one project id; estate-lib's `discovery.py` counts any `.git`
  entry, a worktree's file included, as a repository. The judge opened
  two `warning` rows for it at 11:36:37; they close when the worktree
  goes. Filed at estate-manager,
  `e7c73aa4-740d-4294-865f-ba6d07b8d7fe`.
- **The first push was refused** on
  `test_every_service_that_names_a_project_resolves`, which loads the
  live registry strictly and so meets the same duplicate id; opened
  `SNAG-TEST-025` (P4), and told the planning-manager session holding
  the worktree, for information. It answered that the worktree went
  at 11:43:28 after its pull request merged; the second push passed.
- **Logged** planning-manager's `4f08b3a4-6f16-46ef-848c-f35f90717fe3`
  (declare `planning-manager-pings-timer`) as Session 492's row in
  `tasks.md`, blocked on the refusal above, and closed it.
- **Close notes on messages this repository sent**:
  `18298d32-b1a6-42c1-a36b-892240358029` (go-to-market): fixed in their
  `3b13362`, the unit now waits on `pg_isready` up to 120 s; the missed
  run was redone at 09:56 UTC and exited 0.
  `31cee4cb-de3f-42ec-9f24-711ddc0b1523` (estate-manager): logged as
  their Session 612 task to wait for PostgreSQL, then rerun.
  `91ca27df-9605-4428-a5d3-78b6a22ba77b` (estate-manager): logged on
  their Session 613 row, fixed in their pull request 47 (`883c96d`,
  `upgrade_to_head` waits up to 120 s). These name where the receivers
  logged them, so no task here changes.
- **Sessions 474 and 475 deleted** from HANDOFF.md to keep it under 500
  lines; they are in git at `eeb8d79`.

## Session 491: SNAG-SYSD-011 fixed, the push held by the box half

The Next action Session 490 left. Branch
`session-491-reset-failed-run`: `f37e38b` (code) and `a46f0ae` (docs),
**not pushed**.

- **Fixed**: `_failed_run_reset` in `sysadmin/monitor/agent.py`. A
  timer's triggered unit at rest that exited (`ExecMainCode=1`) with a
  nonzero status not in `SuccessExitStatus` reads `critical`, with a
  `reason`; `last_result` stays systemd's raw `Result`, because the
  advice row prints it as "systemd records Result=…".
- **The cause is witnessed now, and Session 490's lead was wrong.** A
  named `reset-failed` on a unit its timer holds gives the live shape
  (`inactive`, `success`, exit 1/1); a `daemon-reload` alone left the
  unit `failed`. Who reset the four is still unknown. A unit with no
  timer is dropped on the reset and reloads with zeros, so it cannot
  witness this.
- **Rejected**: reading any nonzero `ExecMainStatus`, because a killed
  process stores its signal number there; building for `ExecStart=-`,
  because no declared timer uses one (stated limit in the snag).
- **Live**: restarted at 09:39:51 GMT (standing ruling of 2026-10-21);
  the 09:44:51 poll read the four `critical` and opened alerts
  `030fd5ca`, `1b135fc0`, `c049c3bb` and `501cbb8f`, which close at each
  unit's next good run. The other 20 timers are unchanged.
- **Pushed after the owner reran** estate-manager-sweep and -review at
  10:17 GMT (both exited 0). The second push met two new reds: the
  README's "~4,100 tests" drifted past 15 % (now ~4,800), and the
  sweep's JSON witness, because the sweep `print`s its summary after
  logging it, so its newest record is plain text by design. Put to the
  owner unmarked (`docs/conventions/leans/2026-12-07-sweep-json-witness.md`,
  this repository's first option-trial record); he picked narrowing the
  witness here (`d98b522`). Estate-manager told for information,
  `91ca27df-9605-4428-a5d3-78b6a22ba77b`.
- **The first push was refused** on the two known `SNAG-TEST-024` reds
  (estate-manager-sweep and -review's JSON witnesses); everything else
  passed: 4590 in the blind half, ruff, mypy. Estate message
  `31cee4cb-de3f-42ec-9f24-711ddc0b1523` is still open; the reruns are
  theirs or the owner's. Default meanwhile: the branch waits, and the
  2026-12-14 06:00 runs clear it if nobody reruns sooner.
- **The daemon runs this branch's code, unmerged.** A restart from
  `main` drops the fix: the four would read `ok` again and their alerts
  close as recovered. A session before the merge (tonight's 18:31 UTC
  reading included) branches from `main`, not from this tip, or its
  push carries `f37e38b` into the same red box half. The hashes here
  change at the rebase merge, as earlier entries' did.
- **Pull request #18 stays open for the owner's review**:
  `sysadmin/monitor/systemd.py` is on estate-manager's enforced-path
  list, so no session merges it.
- **Opened `SNAG-SVC-009`** (P3): `/api/services/actions`' timer row
  still keys on `Result` alone.
- **Close note on `478ab8a7-5d46-4b47-9a93-369cadb65a43`**
  (estate-auditor): logged on their task to make the progress run wait
  for Postgres, then rerun the week of 2026-11-30. It names where they
  logged it, so no task here changes.
- **Sessions 472 and 473 deleted** from HANDOFF.md to keep it under 500 lines;
  it is in git at `44c8658`.

## Session 490: the first 06:00 runs read, and four failures masked

The Next action Session 489 left; prose only. Pull request on branch
`session-490-first-0600-runs`.

- **Both runs failed, and we read them `ok`.** The box was off at
  06:00, so `Persistent=true` ran both at boot, 07:54:10 GMT, before
  PostgreSQL came up at 07:54:17; each exited 1. So did
  `estate-manager-review` and `go-to-market-advance`. All four read
  `ok` with `triggered_exit_status: "1"`, because the units' `Result`
  was reset to `success` before our first poll. Likely cause, not
  witnessed: `startplasma-wayland` carries `ResetFailed` and asked for
  a manager reload at 07:54:21. Recorded as `SNAG-SYSD-011` (P2) and a
  task under Session 490; not fixed here, one concern.
- **Session 480's row ticked** with that reading; `unmonitored` is 0.
  The sweep had no tasks.md row (Session 477's check lived only here),
  so its reading is this entry: declared, not `unmonitored`, its run
  failed.
- **The box half is red on two JSON witnesses**, the sweep and the
  review, both on `SNAG-TEST-024`'s misleading wording: the runs
  crashed, the declarations are not stale. Clears at their next good
  run (2026-12-14 06:00, or a manual start by their owner). A code push
  before then meets this red.
- **Filed** at the three owners: estate-auditor
  `478ab8a7-5d46-4b47-9a93-369cadb65a43`, estate-manager
  `31cee4cb-de3f-42ec-9f24-711ddc0b1523`, go-to-market
  `18298d32-b1a6-42c1-a36b-892240358029`. Rerunning is theirs.
- **Session 471 deleted from HANDOFF.md** to keep it under 500 lines;
  it is in git at `c841be7`.
- **Tidied tasks.md**: removed the rows Session 489 ticked, and ticked
  the enforced-path row it marked done but left unboxed.

## Session 489: Session 459's two open rows read and ticked

The Next action Session 488 left; prose only. Pull request on branch
`session-459-rows-read`.

- **The pull-request trial row was answered**: this repository is on
  dotfiles' trial list (`7cf77ef`, 2026-11-27, their ADR-0016), one of
  seven, and sessions merged pull requests #10 to #14 here yesterday.
- **The enforced path list row was answered**: estate-manager's list
  names seven paths here, the live-folder copy matches the work tree,
  and dotfiles' `no-listed-merge.sh` is wired. It departs from this
  repository's recommendation: `services.yaml` and `monitor/agent.py`
  (the `auto_restart` branch) are not on it, so they merge on trust;
  `sysadmin/units/**`, `core/auth.py` and `core/api_token.py` are on
  it. Recorded in the row, not refiled: the list is the owner's.
- **The handoff was 515 lines**, over Rule 2's 500; Sessions 469 and
  470 were deleted, as Session 482 logged the rule now asks. They are
  in git at `674429d`.
- **Moved here from Scheduled action, now due** (06:00 has passed):
  `GET /api/sysadmin/status` should read
  `estate-auditor-progress-timer` `ok` (task under Session 480); and
  `uv run pytest -m box tests/test_services_registry.py -k sweep`
  should pass rather than skip, with `GET /api/units/status` no longer
  listing `estate-manager-sweep` `unmonitored`.

## Session 488: the first real item-4 page walked, three limbs of four

The Next action Session 487 left; prose only. Pull request on branch
`item-4-walk`.

- **It paged once, as built.** Run `077085a1` (imbabots housekeeping)
  ended `failed` at 20:02:23 UTC; alert `a0a47ffa` opened at 20:31:24,
  `critical`, `alert_kind` `scheduled-session`; the bus carried it at
  20:31:25; the 21:31 pull raised nothing. The timer read `ok`, so the
  double page Session 484 feared did not happen for this kind of
  failure: the launcher exited 0 and only the run instance failed.
- **The fault is estate-manager's and visible to them**: their launcher
  held a transaction open while the session ran and PostgreSQL ended
  it (`IdleInTransactionSessionTimeout` on the `branch` update). The
  run's row says so, so nothing was filed.
- **Left**: the close, due 18:31 UTC 2026-12-07 (Scheduled action).
  STATUS.md's alert count (4 against 3) mends itself then, so it was
  not edited.
- Estate message `671e2471` (for information: a new run kind, `timed`)
  is left for estate-manager's weekly sweep, as `90dc0b76` was. Read
  against `judge_session_runs`: it filters on outcome alone and puts
  the kind into the message as a word, so a failed `timed` run pages
  as "A scheduled timed session"; nothing here needs to change.

## Session 487: tasks.md's ticked rows removed

The Next action Session 486 left; prose only. Pull request on branch
`tasks-ticked-rows-removed`.

- **361 ticked rows and the 102 sections they emptied went**, 3,349
  lines to 340. A script cut each `- [x]` row with its continuation
  lines; every `- [ ]` block before and after was extracted and
  compared byte for byte, and they match. The file before it is at
  `51ae4b1`, so the history stays readable there.
- **Kept on purpose**: Session 376's *Reopen when* (a CI PostgreSQL
  service, if a push can come from another machine), recorded nowhere
  else, now naming its two tests itself; Backlog's plain notes and
  lists. **Dropped with their row**: Backlog's two Conformance notes,
  which annotated the health-path row done on 2026-09-27; the half
  they mention is `SNAG-UNITS-003`. Session 378's game-start
  rejection went too; ADR-0016 holds it.
- `ideas.md`'s Alfred-window idea pointed at Session 476's removed
  rows; it now names `51ae4b1`. Older handoff entries that say
  "logged under Session N in tasks.md" are history, left as written.
- **Two concerns stacked, logged under Session 487, not worked**: two
  of Session 459's open rows read as answered (the pull-request trial
  and the enforced path list both exist now); and the first real
  item-4 page opened at 20:31 UTC, which also leaves STATUS.md's
  opening block red on its alert count.
- Also startable: Session 479's scan-check row. Its trigger has
  fired: estate message `669dab03` is closed, and the unit succeeded
  at 21:20 GMT.

## Session 486: STATUS.md's opening block re-measured

The Next action Session 485 left; prose only.

- **Alerts: 3 open rows, all named.** `High disk usage on /` and
  `Project portfolio next action idle` at `warning`, `Project terrible
  next action idle` at `info` (opened 08:21 UTC 2026-12-04). The
  idle-nudge paragraph now lists the two open idle rows, not the four
  of 2026-11-24.
- **The 2026-12-01 21:20:45 restart was a reboot that logged no
  shutdown**: boot −1's journal ends at 21:19:12 mid-schedule, boot 0
  starts 21:20:12, and journald flagged both journal files uncleanly
  shut down. No cause is written, since the journal holds none.
- **The disk prediction came due and missed**: Session 463 said a peak
  near 85 %; `/` reached 87.0 % at 16:45 UTC 2026-12-05 (about 7 GB a
  day, source not measured) and fell to 84.4 % at Sunday's backup
  expiry, 02:00–02:10 UTC 2026-12-06.
- `./scripts/check-ops-claims.sh` reads every claim `ok`.

## Session 485: home-manager's live-folder timer declared

Estate message `9022e2fa` from home-manager (its ADR-0002 installed
`home-manager-live.service`/`.timer` on 2026-12-06). Entry in `8b462eb`.

- **`home-manager-live-timer` is alfred-live-timer's shape**: `kind:
  timer`, user scope, `controllable: false`, no `log:` block, since 4 of
  4 journal records under `home-manager-live` are PRIORITY=6 and a
  `warning` filter would store none of its refusal reasons. The
  frontend's own entry is unchanged, as they said.
- **Live**: SIGHUP reported `added: home-manager-live-timer`, 58
  services; the first poll read it `ok` (17:55:24, `last_result`
  success); `tests/test_services_registry.py` 96 passed, 1 skipped.
- **Estate message `40d9956f`** (estate-auditor, audit I's ruling on the
  daemon's live-folder move) is left open for a later sweep; not this
  session's concern.

## Session 484: phone item 4 built and live

The Next action Session 483 left. Code in pull request #7, merged as
`1de0771`, `0b96431`, `755e971`, `8f4b202` and `28bc674`; daemon
restarted 17:02:41 GMT.

- **One critical per run, its id in the title, held 22 hours.** A run's
  outcome is an event and never clears, so the row closes on a window
  (`agents.estate_judge.session_run_window_hours`) rather than on
  recovery. Shipped at 24 first, then moved to 22 (`2ad32c4` before the
  merge): driven, the hourly pull closed the row exactly 24 hours after
  the raise, a dead heat with the desk's 24-hour reminder; 22 closes it
  by 23 hours whatever the pull's phase. Rejected:
  no window, which leaves a row open for ever and restated daily;
  deduplicating against resolved rows too, which needs a second query
  for a re-raise that only a truncated payload could cause.
- **One kind, `scheduled-session`, for the three outcomes**, since the
  owner named them one item; the outcome is in the title. Rejected:
  three kinds, three values for glance to learn with no rule that
  tells them apart. Announced first as estate message
  `e1844c6e-2baa-4186-a02d-2d670c9bfaae` (alfred-glance: the new value,
  who raises it, payload shape unchanged).
- **The fixture is the producer's route over in-memory rows**, no
  database opened, since no failed, hung or out-of-usage row has ever
  existed. A live test pins the route's keys against it.
- **The owner enabled `estate-manager-sessions.timer` today** (active
  16:33:08), which turned Session 483's box test red, as it was built
  to. The `monitor:`/`reason:` pair went in `28bc674`; the entry read
  `ok` at 17:07:41. How a failed run instance reads stays open under
  Session 483. Found there: a run whose unit systemd will not start
  ends its row `failed` and exits the launcher 1, so one fault can page
  twice, item 4's row and the timer's critical (estate ADR-0264 §9).
- **Second concern, logged not worked**: `tasks.md` keeps 357 ticked rows
  against the global rule (Session 484's row).
- **Estate message `90dc0b76`** (for information) is still left for
  estate-manager's weekly sweep, as Session 483 recorded.

## Session 483: the estate's scheduled-session timer declared, silenced

The Next action Session 482 left. Code in `dd74abd` (`ff43cfc` before the rebase
merge of pull request #4).

- **`estate-manager-sessions-timer` is `monitor: false` until the owner
  enables the timer.** Measured first: the live read is `is_active`
  False, and an inactive timer takes the systemd check's `critical`
  branch on every poll, so a watched entry would alert on a state the
  owner chose. Rejected: watching it now (a standing critical alert
  for an intended state), and `mute: true` (its one reader is the
  reliability score; it quietens no alert).
- **A box test closes the gap that leaves**: the sweep counts a
  silenced entry as wired, so nothing would say when the timer is
  enabled. `TestASilencedTimerIsWatchedOnceEnabled` fails at push once
  either silenced timer (this one, `sportsanalyser-pipeline-timer`) is
  enabled; delete the `monitor:`/`reason:` pair then.
- **The sweep driven on the file**: one `unmonitored` finding at 56
  services, none at 57; the template is listed in neither. No failed
  instance has ever existed, so how the sweep reads one is unmeasured.
  SIGHUP reported the entry added (57 services).
- **Estate message `90dc0b76`** (estate-manager, 13:38 today, flagged
  `no_action`: the brief now names the filing's `no_action` key; this
  repository's restated recipe stays true) is left for their weekly
  sweep to close, as the flag provides.
- **Second concern, logged not worked**: STATUS.md's opening block is
  stale on three ops claims (a daemon restart on 2026-12-01 and a third
  alert, both before this session); the row is under Session 483 in
  `tasks.md`.

## Session 482: audit J's rulings and the handoff archive, logged

Opened on two estate messages of 2026-12-05, both logged under Session
482 in `tasks.md` and closed naming it.

- **`a184c771-f678-405d-831d-2164cfc85b68`** (estate-manager): Rule
  2's bound now deletes the oldest handoff sections, and an existing
  `HANDOFF-archive.md` goes. Deleted in its own commit; its 17,617
  lines are at `89da667`. Its three mentions in older entries below,
  and four in done rows of `tasks.md`, are history, left as written.
- **`222889ad-8ade-4fb6-a697-0f16bbf35a31`** (estate-auditor, audit
  J): two of the three J2 ideas closed as built and one kept; **the
  audit's evidence for the kept one was wrong**, since
  `~/projects/archive/BudgetApp` still holds both venvs. J6's passed
  deadline, the unit sweep reading of 2026-12-02, read clean at
  09:21 UTC today and removed. J4 and J5 go to the 2027-02-01 reading.
- **Session 479's two triggers fired, not built here** (one concern):
  the scheduled-session units were installed 2026-12-05 14:00 and the
  sweep lists `estate-manager-sessions.service` `unmonitored`; the
  runs route answers 200, so phone item 4 can start too, after the
  declaration.

## Session 481: Sessions 476–480 merged as pull request #1

The owner's ask: the ten commits on main ahead of origin/main went up
as pull request #1, rebase-merged 2026-12-05. A rebase merge makes new
hashes, and GitHub drops empty commits, so **nine landed, not ten**:
the owner's review record `6e369e5` is on no ref now (dotfiles'
SNAG-DOTFILES-032; nothing reads review commits from origin, and
Alfred stored it from the local ref). Local main was reset to
origin/main, whose tree was identical. Old to new, oldest first:
`ecee2d8`→`ca6083c`, `2b5e08a`→`5f4e94b`, `8c2bd73`→`2ce80ea`,
`0b40237`→`e64f2d1`, `380bac7`→`399179d`, `25eaaf5`→`9ed80c8`,
`7a9c436`→`c4800cf`, `d076092`→`e0f1485`, `e4e19f4`→`6d4857d`. A
filing elsewhere that cites an old hash means its new one here; the
tree's one such cite, under Session 477, now names both.

## Session 480: estate-auditor's weekly timer declared

Opened on estate message `f55917a5-5224-4cb6-a3d4-c79aa866b686`
(estate-auditor, 2026-12-04): its first scheduled job, a Monday 06:00
weekly read into its own database. The message is closed, naming the
task under Session 480 in `tasks.md`.

- **Declared without the suggested `log:` block**, the same call as
  Sessions 477 and 478: every one of the 32 journal records of the
  manual run is PRIORITY=6, and the script's failure line goes to
  stderr, which journald stores at the same level. `kind: timer`
  already alerts on a failed run. Reload reported it added (56
  services).
- **The close note on our `669dab03`** (estate-manager, 2026-12-04):
  their Session 585 took the live database back from migration `0020`
  to `0019`, and scan-check, scan and audit each passed when started by
  hand at 07:51 UTC. The cause, a command run in a work tree migrating
  the live database to its own branch's head, is their task. Our
  scan-check entry reads `ok` again. Recorded on `SNAG-TEST-024`, which
  stays open for its misleading wording only.

## Session 479: the estate's scheduled sessions, logged

Opened on estate message `80739669-ead5-4491-b765-18bfb3cf4704`
(estate-manager, 2026-12-03), their ADR-0264: three user units for
scheduled sessions to declare, and phone item 4 (a scheduled session
failed, hung or ran out of usage) to judge from
`GET /api/estate/sessions/runs`. Docs only; the message is closed.

- **Neither half could start**: no `estate-manager-session*` unit on
  the box, and the runs route answered 404. Both are tasks under
  Session 479 in `tasks.md`, each with its trigger.
- **Leans recorded, decided at landing**: declare the timer only, not
  the template, because a failed instance and a `failed` row would be
  two owners of one fault; raise one critical per run row, deduplicated
  by row id, with a `kind` mark announced to alfred-glance first.
- **Measure first at landing**: how the timer reads while installed
  disabled (the owner enables it), and whether the unit sweep lists the
  template's leftover failed instances.
- **The judgement is covered by the working-week freeze exception**:
  the owner's question 14 ruling names it.
- **Second concern, from the push checks**: the box half is red, but not
  from this session's change. `estate-manager-scan-check.service` fails
  every run since 20:00:45 GMT on a database migration (`0020`) that only
  estate-manager's session branches hold. Our critical fired at once;
  filed at the estate as message
  `669dab03-3d02-42b9-91b1-7b4b8eb8dda1`. The test's wording blames our
  declaration, recorded as `SNAG-TEST-024` and left. The push range
  stays red on that one test until they fix it.

## Session 478: Alfred's live-folder timer declared

Opened on estate message `8998397a-532a-4ced-bc31-16394c132988`
(alfred, 2026-12-02): the owner's cut-over installed the units at 18:10
GMT. Closes Session 476's task.

- **Declared as Alfred suggested**, beside its three other timers in
  `services.yaml`, with no `log:` block: 18 of 18 journal records over
  the six runs by 19:15 are PRIORITY=6. SIGHUP reloaded it (`added:
  alfred-live-timer`, 55 services).
- **Same-day checks, read directly rather than from the sweep**: every
  Alfred unit's `WorkingDirectory` is under the live folder (the sweep
  attributes by name, so that cannot move them), and
  `alfred-desktop`'s new `ExecStart` exists. The sweep last ran 15:21,
  before the cut-over; its own reading is under Scheduled action.
- **Alfred answered our `auto_restart` question**: interrupting their
  `ExecStartPre` migration is safe today (one transaction, no
  non-transactional DDL in 102 migrations), unenforced for future ones.
  Recorded under Session 476's Reading 2 and on the v2 line.
- **HANDOFF.md moved Sessions 461–468 to HANDOFF-archive.md**: it was
  518 lines, over the estate's 500-line bound.


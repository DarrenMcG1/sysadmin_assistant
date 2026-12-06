# Handoff — 2026-12-06 (Session 488)

## Next action

Read Session 459's two open rows (pull-request trial, enforced path list) against their sources and tick or reword them: Session 487's row. *(For: session)*

## Scheduled action

- 2026-12-07 after 18:31 UTC: alert `a0a47ffa` (item 4's first page,
  run `077085a1`) should be resolved by the hourly pull; read
  `resolved_at` and tick Session 484's *Walk* row. The same day, the
  unit sweep after the failed `estate-manager-session@077085a1-….service`
  instance answers Session 483's last limb (does the sweep list it?).
- 2026-12-07 after 06:00: `estate-auditor-progress.service` runs on
  its timer for the first time; `GET /api/sysadmin/status` should read
  `estate-auditor-progress-timer` `ok` (task under Session 480).
- 2026-12-07 after 06:00: `estate-manager-sweep.service` runs for the
  first time; then `uv run pytest -m box tests/test_services_registry.py
  -k sweep` should pass rather than skip, and `GET /api/units/status`
  should no longer list it `unmonitored`.
- 2026-12-20 03:00 UTC: STATUS.md's timed prediction comes due; the
  preflight reports it, then a session re-measures it.
- 2027-02-01: the owner reads the v2 list in `ideas.md`; the
  manifest's `freeze.until` carries the same date. The same reading
  keeps or kills audit J's 18 old snags and 7 old tasks and ideas,
  listed under that row in `tasks.md`.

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

## Session 477: estate-manager's sweep timer declared

The Next action Session 476 left. Code in `5f4e94b` (`2b5e08a` before
the rebase merge of pull request #1, Session 481).

- **Declared as the estate suggested**, beside its four sibling
  timers in `services.yaml`; SIGHUP reloaded it (`added:
  estate-manager-sweep-timer`, 54 services).
- **The JSON witness would have gone red until Monday.** The timer was
  enabled for the first time, so `LastTriggerUSec` reads 2026-12-01
  07:15 but the service has never started: no journal records, and the
  read's premise assertion fails. Added a skip when the service's
  `ExecMainStartTimestamp` is empty. Rejected: declaring `format: text`
  until it runs (a statement known to be false), and leaving it out of
  the witness sets (the set test pins exactly the declared names).
- **Not yet seen cleared**: the unit sweep runs every 6 hours and last
  ran 15:21, so `unmonitored` still lists it until about 21:21. Checked
  on Monday with the witness above.

## Session 476: Alfred's live-folder timer, logged to declare

Opened on estate message `de2b6d71-ac96-445f-ac43-f4f8e078dbae`
(alfred, 2026-12-01): their ADR-0255 adds `alfred-live.service` and
`alfred-live.timer`, to be declared the day the owner's cut-over
installs them. Docs only.

- **Not declared: the units are not on the box.** 0 unit files for
  `alfred-live*` and no `~/.local/share/alfred-live` at session start.
  Logged under Session 476 in tasks.md with their entry (no `log:`
  block, PRIORITY=6), the exit semantics and three triggers.
- **Both interactions judged, neither built** (freeze): a backend deploy
  can raise a one-poll `critical` on up to three Alfred timers, and our
  `auto_restart` can meet their retry only on a failed deploy. Numbers
  in the task; one v2 line in ideas.md covers both.
- **Found, not worked (second concern):** Session 475's trigger has
  fired. `estate-manager-sweep.timer` is listed (next Mon 2026-12-07
  06:00) and the unit sweep reports `estate-manager-sweep.service`
  as its one `unmonitored` unit. Made the Next action.
- Logged and closed the message, its note naming the task and the
  reading on interaction 2.

## Session 475: estate-manager's sweep timer, logged to declare

Opened on estate message `fe4258bb-779f-4d36-b854-3219c1f0c27f`
(estate-manager, 2026-11-30): their ADR-0265 §5 adds a weekly oneshot,
`estate-manager-sweep.service` behind `estate-manager-sweep.timer`, and
asks that `services.yaml` declare the timer the day it exists. Docs only.

- **Not declared yet: the timer is not on the box.** `systemctl --user
  list-timers estate-manager-sweep.timer --all` listed 0 timers at
  session start; their branch waits behind six others in the owner's
  push queue. Declaring a unit that does not exist would raise an
  alert for nothing. Logged as a task under Session 475 in tasks.md,
  with their suggested entry and log sites copied in.
- **Second trigger**: once the timer exists undeclared, the unit
  sweep's `unmonitored` category should list it (`GET /api/units/status`).
- **`last_sweep` is not judged here.** The four log sites above INFO
  each fail the unit with exit 1, so the declared timer's unit result
  already witnesses every failed run; the key would restate it. No v2
  line, because there is no gap to name.
- Logged and closed the message, its note naming the task.
- **Close note received** on `25f35b51-c0b0-426a-a560-4f4fcd526a9d`
  (Session 474's reply on the `schedule` marker): estate-manager logged
  it in their tasks.md Session 548, so their ADR-0264 §11 item 5 holds;
  the grammar commit is that section's second open row. It names only
  where they logged it, so no task here moves.
- HANDOFF.md was 507 lines at start-up; Sessions 459 and 460 moved to
  HANDOFF-archive.md.

## Session 474: the `schedule` marker is accepted as it stands

Opened on estate message `23a8cee5-20fc-46fd-9be7-006310f85f6f`
(estate-manager, 2026-11-29): their ADR-0264 adds `*(For: schedule)*`,
a Next action the estate's launcher may start without the owner, and
asks before the grammar commit whether this repository's strip takes it.

- **Yes, with no change.** `_FOR_MARKER` in `sysadmin/snag_claims.py`
  is their `_FOR_MARKER_LOOSE` less its capture group. Driven bare, with
  `~30 min` and with `at 2026-12-01 09:00`: each strips to the action.
- **Nothing here reads the value**: no file reads `next_action_for` or
  the marker's contents, by design (the pattern captures nothing).
- No test added: `tests/test_snag_claims.py` already drives the strip
  with an arbitrary value. The pin in `tests/test_handoff_shape.py` sees
  `schedule` only once a session here writes one.
- Answered by reply `25f35b51-c0b0-426a-a560-4f4fcd526a9d`; the message
  is closed. Acted on as the session's concern, so no tasks.md item.

## Session 473: Sunday's WAL re-measure

Opened on Session 472's Scheduled action. Docs only. The figures are
under Session 465 in tasks.md.

- **WAL fell about tenfold**: `pg_stat_wal` counts 2.3 GB a day since
  the 2026-11-26 baseline, against 22 GB a day over the month before.
  By LSN, the last two backup-to-backup days were 5.1 and 5.0 GB,
  against 86.3 and 59.2 GB on 2026-11-23 and -24.
- **The checkpoint lever's own share is unmeasured.** venture-assistant's
  fix `f4612d6` landed ten minutes before the reload, and their suite
  has hardly run since (no commit after 11:57 that day). 2026-11-24,
  before either change, was as quiet. Recorded as an open item
  triggered by their next day of suite runs, not a date. Rejected: a
  scheduled date, because no date decides it; and running their suite
  from here, because it writes their database.
- **The quiet-day floor is `archive_timeout` padding**: 300 s forces a
  16 MB segment switch, about 1.2 GB of LSN per six hours, which no
  checkpoint setting moves. That is why LSN distance ran 11.9 GB over
  `wal_bytes` in the window.
- **102 forced checkpoints** (`immediate force wait`, outside the
  three backups) came in working-hour clusters. Such a checkpoint runs
  whatever `checkpoint_timeout` says. Their sender is not attributed.
- **The disk forecast held, a little low.** `/` peaked at 87.7 %
  (88.4 % was predicted) and fell to 84.3 % at the expiry. It grows
  about 1.9 GiB a day with WAL quiet, most of it not WAL, and that is
  not chased under the freeze. STATUS.md's disk sentence is rewritten.
  The next peak should be near 85 % before 2026-12-06, not 89 to 90 %.
- No open estate messages at start-up.

## Session 472: gaming-rl counted as a reader of two surfaces

Opened on estate message `3f687e5f-8a69-43c4-8d99-6a45acde9500`
(gaming-rl, 2026-11-28): their core budget (`src/gaming_rl/cores.py`,
branch `core-budget`, unpushed) reads `GET /api/games/spans` and the
`game_detector` row of `GET /api/sysadmin/self`.

- **Checked in their code**, not taken from the message: the fields it
  names are the ones `cores.py` reads, and it keys on `last_status ==
  "completed"`. The live row answered `completed` at 22:50 GMT.
- **Recorded where a session changing either surface will look**: the
  `GameSpansResponse` and `AgentSelfHealth` docstrings (`262e70d`) and
  the two rows of CLAUDE.md's contract registry.
- **Readers swept across `~/projects`**, not assumed: the spans route
  is read by Alfred (`plan_games_url`) and gaming-rl; `/self` by the
  tray, gaming-rl and portfolio's factcheck, which counts agents by
  grepping `"name":"…","enabled"` and so depends on field order. Alfred
  does not read `/self`, though the close note says "as well as Alfred"
  of both; that half of the note is wrong for `/self`.
- **Daemon restarted** (TERM, 23:04 GMT): postflight found it older
  than the source, owed since Session 471's `mqtt_alerts.py` docstrings,
  not this session's. `game_detector` completed a run at 23:05.
- No code behaviour changed, so nothing was announced. Acted on as the
  session's concern, so no tasks.md item; message closed.

## Session 471: the shared publisher role is gone from the broker, read and closed

Opened on estate message `9f16af98-f465-4593-9864-b7ebd5f5ab57`
(estate-manager): on 2026-11-27 the owner detached and deleted the
shared `estate-publisher` role, so `sysadmin-publisher` holds
`sysadmin-alerts-publisher` alone and writes `estate/alerts/#` only.

- **Measured here as the daemon's identity**, with the delivered
  credential and `mosquitto_pub -V 5 -q 1 -n`: `estate/alerts/m15-probe`
  got PUBACK 16 (accepted, no subscriber), `estate/messages/m15-probe`
  got 135 (not authorised). The configured `estate/alerts/raised` is
  inside the grant.
- **Two docstrings corrected** (`791e652`): Session 458's clause
  *"until the owner reprovisions"* in `mqtt_alerts.py`'s module
  docstring and `MqttNotificationsConfig` now says the shared role was
  deleted on 2026-11-27.
- **Left as history**: ADR-0003's Context, as Session 458 left it.
- **Sessions 455 to 458 moved to `HANDOFF-archive.md`**, unedited, to
  bring this file back under estate rule 2's 500-line bound (it was
  511 at start-up).
- Acted on as the session's concern, so no tasks.md item; message
  closed.

## Session 470: estate_service installed from the live folder

Opened on estate message `e2d363cf-7e9c-4b87-9ecd-dacd62847d95`
(estate-manager, 2026-11-26): the live folder's service tree is safe to
install from, measured on their scratch clone. Code in `501d2d7`.

- **Reinstalled** with `uv pip install --no-deps -e
  ~/.local/share/estate-manager-live/service`. The library and the
  service now import from one commit, the live folder's `76d8ea1`; the
  work folder's `service/` was 11 files ahead of it, unreleased.
- **The part they left unmeasured was run here**: box half 121 passed,
  the non-box half exited 0, ruff and mypy clean, and the live clone's
  `git status --porcelain` stayed empty. No restart was owed, because
  the daemon never imports the package.
- **CI's install step names the same path**; on the runner it resolves
  through the existing link to the same checkout, so it installs the
  same tree as before. Untested on the runner until the next push.
- **Not done, logged as a task under Session 470:** three readers still
  name the work folder by path (`snag_claims.py`'s `ESTATE_SERVICE` and
  `ESTATE_PYTHON`, and two tests), so one commit holds for imports only.
- **Restore recipe moved.** After any `uv sync --all-extras`, which
  prunes the package, reinstall from the live folder path above, not
  the work folder.

## Session 469: estate-lib read from estate-manager's live folder

Opened on estate message `043b07ad-5ea2-47e6-9f7c-819093131277`
(estate-manager, their ADR-0262 step 5). Code in `4f56bb1`.

- **The path is relative**, `../../.local/share/estate-manager-live/lib`,
  not the absolute one the message named. No estate check reads the
  string (`consumers.py` reads `project.dependencies` only), the box
  resolves both alike, and CI can then link the same layout under the
  runner's own directory without sudo. Rejected: the absolute path,
  because CI would need `sudo` to create `/home/gaddi/...` on the
  runner, and the lock would carry a home path.
- **CI gained a link step** in `.github/workflows/ci.yml`, rehearsed in a
  scratch copy of its layout with `uv sync --locked`. The runner itself
  is untested until the next push.
- **Same library code.** The two `lib/` trees held the same source at
  the switch; the live folder was at `7257b35`, already holding the
  `live_folder:` parse the message said it lacked.
- **Restarted at 11:29:43 GMT**, PID 3563297, by `kill -TERM`. At boot
  the registry loaded 45 repositories and refused none, and the daemon
  loaded 53 services. The push checks ran green first: 121 box tests
  and 4,525 others passed, and ruff and mypy were clean. The first
  sysadmin poll completed at 11:34:43 with no warning, and the message
  was closed at 11:36:29 UTC.
- **The live clone stayed clean** after the sync, the checks and the
  restart (`git status --porcelain` empty), which matters because
  live-update refuses a dirty one.
- **`estate_service` stays on the work folder**: a hand install the
  tests alone import, which the message noted and did not ask about.
  Logged as a task under Session 469 in tasks.md.
- **Close note** on `97e26582` (estate-manager, 11:15:52 UTC): logged in
  their HANDOFF.md Scheduled action and their tasks.md Session 504
  step 4 and 5 rows. The step 4 restart condition was met at 11:05:56;
  they answered it with `043b07ad`, which this session acted on.

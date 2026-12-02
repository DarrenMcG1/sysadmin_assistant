# Handoff — 2026-12-02 (Session 477)

## Next action

Nothing is startable: Alfred's live timer waits on the owner's cut-over, and the sweep timer's first-run check is under Scheduled action. *(For: none)*

## Scheduled action

- 2026-12-07 after 06:00: `estate-manager-sweep.service` runs for the
  first time; then `uv run pytest -m box tests/test_services_registry.py
  -k sweep` should pass rather than skip, and `GET /api/units/status`
  should no longer list it `unmonitored`.
- 2026-12-20 03:00 UTC: STATUS.md's timed prediction comes due; the
  preflight reports it, then a session re-measures it.
- 2027-02-01: the owner reads the v2 list in `ideas.md`; the
  manifest's `freeze.until` carries the same date.

## Session 477: estate-manager's sweep timer declared

The Next action Session 476 left. Code in `2b5e08a`.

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

## Session 468: self-restart-three merged and live

Opened on Session 467's Next action. Merge `eb1dec5`.

- **The merge was the owner's word, asked for first.** The rulings make
  service control an always-review path that waits for his merge
  (`~/estate-audit/notes/working-weeks/rulings.md`, question 2). The
  Next action reached the session as its own text, so the session asked
  and he answered "merge".
- **Checked before the restart.** The push checks ran green on the
  merged main: 121 box tests and 4,525 others passed, ruff and mypy were
  clean. All five auto-restart units were active, so going live
  restarted nothing.
- **Restarted at 11:05:56 GMT**, PID 3205145, by `kill -TERM`. At boot
  the registry loaded 45 repositories and refused none, and the daemon
  loaded 53 services. The first sysadmin poll ran at 11:10:56 with no
  warning or error in the journal, and no service critical or
  unreachable.
- **Still owed:** a live `restart-failed`. None has been driven, because
  a deliberate failure would page the phone.
- **Close note** on `c61da678` (alfred-glance, 2026-11-26): logged in
  their ADR-0041 amendment, `1b6369c`. Nothing changes in glance. They
  note that the outage row and `restart-failed` come from one agent, so
  the second replaces the first in the same phone notification.
- **Told estate-manager** the parse is loaded: estate message
  `97e26582-58eb-4a71-a2bb-988fc6aa5bf9`, in reply to `97b41b41`.
- Left alone: Session 467's worktree, in that session's scratchpad, and
  the merged branch `self-restart-three`.

## Session 467: phone item 2 raised as its own critical, on the branch

Opened on Session 466's Next action. Code on branch `self-restart-three`
only (`356b6de`, `fdb9964`, `96a2515`, design docs `e2b04f3`, on merge
`d5f09c3`);
this entry and the task rows are on main.

- **A restart that did not bring a service back is now its own
  critical.** The title is `<service> restart-failed`, and the row
  carries `kind: "restart-failed"` on `estate/alerts/raised`. It is
  raised once a restarted service is still critical or unreachable a
  full streak after its restart: 3 polls, about 15 minutes. It is
  deduplicated, so it publishes once per outage. It closes on the
  first healthy poll, because the kind joined `SERVICE_ALERT_KINDS`.
- **Main merged into the branch first** (merge commit on the branch),
  because the `kind` field is on main only.
  - Rejected: a rebase, which would rewrite `27c3cc9` and `5e3dbee`,
    both cited by hash in this file and tasks.md.
- **Forks taken.**
  - Chosen: the same streak after the restart as before it, which is
    `auto_restart_after_checks`. Rejected: the first failed poll after
    the restart, 5 minutes on, because `alfred-inference` waits for the
    GPU before it starts and a slow start would page the phone.
  - Chosen: a row beside the outage row. Rejected: replacing it, which
    would let `_resolve_recovered` close the still-true outage row.
  - Chosen: `restart-failed` as a constant in `mqtt_alerts.py`, outside
    `OutageKind`. Rejected: widening `OutageKind`, which would let
    `services.yaml` declare a failed restart.
  - Not built: raising it at once when `systemctl` refuses to queue the
    restart. That case is still caught a streak later, and it already
    writes a warning saying "failed".
- **Tested in-process only**, with `raise_alert` and `restart_unit`
  mocked. Four new tests: the row on the right poll, none for an
  arbiter-stopped unit, none without a restart, and none written by a
  later run while it is open. The first goes red with the raise
  disabled. Branch suite in the worktree: 4,747 passed, 9 failed, all
  nine from its path or missing `.venv`. No real failed restart was
  driven, so the first live witness comes after the merge.
- **Announced first** to alfred-glance as estate message
  `c61da678-f6f8-426d-ba80-8d2dbd70e491`, in reply to `c2f77a4b`. The
  message says it is live only after the merge and a restart.
- **Close notes on this repository's filings**, both alfred-glance's,
  2026-11-26:
  - `c2f77a4b`: the owner ruled that glance keeps pushing every critical
    and decodes no `kind` yet (glance's ADR-0041, amended 2026-11-26).
    Glance keeps both units under "Alfred is down". It still wanted item
    2 announced, which `c61da678` does.
  - `caeb1df7`: logged in glance's handoff (their `64fbfd4`). Nothing in
    glance changes.
- **Logged** estate message `97b41b41` (estate-manager's `live_folder:`
  manifest key) as a task under Session 467. The daemon started 75 s
  before their parse landed, so the next restart is what loads it.
- **HANDOFF.md was 529 lines**: Sessions 449 to 454 moved to
  `HANDOFF-archive.md`, unedited.

## Session 466: Alfred's outages marked on the estate bus

Opened on Session 465's Next action. Code in `bbfd7e2`, a test fix in
`2783678`.

- **Every message on `estate/alerts/raised` now carries `kind`.** It is
  `"alfred-down"` for an outage of `alfred` or `alfred-frontend`, and
  null otherwise. Declared per entry as `outage_kind` in
  `services.yaml`, written to the row's `details.alert_kind`, read back
  by the publisher.
- **Forks taken.**
  - Chosen: a field on the existing payload. Rejected: a topic of its
    own, which breaks the module's one-topic rule and glance's
    topic-keyed renderers.
  - Chosen: carry the mark on the row. Rejected: threading it through
    `raise_alert`, which would touch `core/agent.py` too and leave the
    row without it.
  - Chosen: backend and frontend are "Alfred". Rejected: the backend
    alone, and every `project: alfred` entry, which would catch the
    non-critical bus and Telegram checks. alfred-glance or the owner
    may narrow it; it is one line.
- **Filed** estate message `c2f77a4b-48c6-4ee3-b403-51c9bd299588` to
  alfred-glance before the commit, in reply to `db66a2c0`. It tells
  glance to match `kind` together with `severity == "critical"`,
  because an arbiter-stopped row also carries the mark.
  Corrected in `caeb1df7-13a1-4b68-bc9e-0f200018397e`: live at the
  next restart, not after the owner's review.
- **Restarted by the owner at 10:00:16 UTC**, new PID 2069739,
  `/api/health` 200, 53 services loaded from the new file. The
  auto-mode classifier had refused the session's own restart, despite
  the standing permission of 2026-10-21.
  - Holding the restart was rejected: until it ran, a SIGHUP or
    `POST /api/sysadmin/reload` would have installed nothing. The old
    model rejects the `outage_kind` key, and a reload validates the
    whole file first (`sysadmin/reload.py`, rule 1).
  - STATUS.md's Deploy sentence carries the new start; the claims
    check reads every claim `ok`.
- **Read-back driven live**, read-only: `_committed` returned a dict
  for the newest real alert and `None` for a random UUID and for `x`.
  Not witnessed on the wire, which needs Alfred down.
- **Test fix, a second concern.** The game-spans route test fails on
  a fixed date: by arithmetic from 20:00 UTC on 2026-11-13. It now
  freezes the route's clock. Neither push half runs it, which is
  `SNAG-TEST-023`. The suite reads 4,772 collected, and STATUS.md says
  so.
- **Close notes on this repository's filings**, all 2026-11-26:
  - `555efccb` and `109f5867` (estate-manager): logged as their
    Session 516 open row, "decide whether the estate declares the
    cluster's settings". Their recommendation: write the two settings
    and their undo into `cluster-restore.md` now, and declaring them
    under `backup/` goes on their v2 list.
  - `bdca0861` (venture-assistant): the writer is their test suite
    against the live `venture` database. Their `f4612d6`, not yet
    pushed, cuts a run's WAL from 3.65 GB to 679 MB. Recorded under
    Session 465's re-measure task, since Sunday's figures now mix two
    causes.
- **Five commits are ahead of the upstream**, Session 465's docs among
  them, over the pre-push gate's two. They push in three goes.

## Session 465: checkpoints spaced, by the owner's hand

Opened on Session 464's Next action, the owner's WAL lever. Docs only.

- **The lz4 recommendation was withdrawn before the ask.** pgBackRest
  already compresses the archive at `compress-level=3`, about 5:1, so
  lz4 in the WAL would barely shrink it. Checkpoint spacing cuts
  full-page images at source instead.
  - 11,322 checkpoints in 31 days, one every 3.9 minutes.
  - PostgreSQL logged "checkpoints are occurring too frequently" 20
    times since 2026-11-25.
  - `venture` is 1,966 MB against about 86 GB of WAL in one day.
- **The owner chose** `checkpoint_timeout = 30min` and
  `max_wal_size = 16GB`, applied by `ALTER SYSTEM` from the owner's own
  prompt. It reloaded at 08:44:54 UTC, and a fresh connection reads both
  values from `postgresql.auto.conf`. That prompt's `SHOW` printed the
  old values, because a reload is asynchronous.
- **Forks taken.**
  - Rejected: `wal_compression`, for the reason above.
  - Rejected: applying the change through estate-manager. It would have
    waited for their session, and no repository declares
    `postgresql.conf` at all.
  - Rejected: waiting for venture-assistant to name the writer, which
    is still open as estate message `bdca0861`.
  - Rejected: lowering `repo1-retention-full`, the owner's ruling of
    2026-10-03.
- **Filed** estate message `555efccb-7090-444d-9b88-3c26dc85638b` to
  estate-manager: the cluster's settings have no declared owner, and a
  restore from their guide would lose these two. Corrected its time in
  `109f5867-b10e-4ba3-a6d4-c493c9828577`.
- **Logged** alfred-glance's `db66a2c0-1e58-42fc-ac40-ceddd7b9298d` and
  its correction `47410a04-c6e4-44b3-9b8d-f7bae8568ed2` as one task
  under Session 465 (mark the criticals that are phone items 1 and 2),
  and closed both. Item 1 is the Next action. Item 2 waits on Session
  459's own-event task.

## Session 464: estate-manager's live-folder timer declared

Opened on Session 463's Next action. Code in `f4298f1`.

- **Declared `estate-manager-live-timer`**, `kind: timer`, user scope,
  `controllable: false`, the shape of Session 462's dotfiles timer. A
  `SIGHUP` at 08:27:48 UTC added it (53 services); its first check
  read `ok` at 08:30:06.
- **Forks taken.**
  - No `log:` block, unlike the other estate-manager timers. Their
    blocks read Python JSON records; this unit is a shell script, and
    all 21 of its journal records are PRIORITY=6, so a `warning`
    filter would store none of its refusal reasons.
  - Watched the timer, not the service, as estate-manager's message
    asked and as for their scan timer.
- **Differs from dotfiles' timer**: a failed fetch exits 0 until the
  last good fetch is 24 hours old, so an offline afternoon reads `ok`.
  The comment says so.
- **Next action** is the owner's WAL lever from Session 463, because
  it is the one item in tasks.md waiting on the owner.

## Session 463: what fills `/`, named

Opened on Session 462's Next action. Docs only.

- **It is pgBackRest's WAL archive** in `/var/lib/pgbackrest`, inferred
  because that directory is unreadable here: `du` sees 76 GiB less
  than `df`. PostgreSQL wrote about 177 GB of WAL from 2026-11-22 to
  2026-11-26, nearly all of it full-page images. The archive is cut
  back each Sunday at about 02:03 (−37.7 GiB on 2026-11-22), so `/` is
  a sawtooth. The 2026-12-02 crossing was a trough-to-peak line, and it
  was wrong. Next peaks: about 88.4 % before 2026-11-29 and 89 to 90 %
  before 2026-12-06. The 25 GiB Stable Diffusion install of 2026-11-23
  is the one-off step.
- **The writer is attributed, not caught**: `venture` holds 422 M of the
  cluster's lifetime row updates, and only venture-assistant's backend
  connects to it. Filed to them as estate message
  `bdca0861-d677-43b2-ad05-9e5e504ff0dc` (which job makes the updates).
- **Forks taken.**
  - Did not read `pg_stat_user_tables` inside `venture`, which would
    have named the table. The estate's database rule bars it even
    read-only, so I filed the question to the owner of the database
    instead.
  - Did not change the cluster's WAL settings (`wal_compression` off,
    `max_wal_size` 1 GB). They are the owner's choice and
    estate-manager's config. `lz4` compression is recorded in tasks.md
    as a recommendation.
  - Did not bump STATUS.md's `Last Updated`, because only the disk
    paragraph was re-measured.
- **Logged** estate messages `ff20a6c0-cdf0-4976-b97a-ca438a645bde` and
  `ef523070-ffbd-46f3-b2c3-0863794a2b10` (estate-manager's live-folder
  timer, installed 06:58 on 2026-11-26) as one task under Session 463,
  and closed both. The task is the Next action.

## Session 462: dotfiles' live-folder timer declared; hook_wiring re-read

Opened on estate message `d6dab8bf-6734-42e9-8f2b-877709d3b6c6`
(dotfiles: their units exist, and `~/.claude/settings.json` is a regular
file, both 2026-11-26). Code in `279622d`.

- **Declared one entry, the timer.** The service is a oneshot, so
  `kind: timer` reads its `Result` and a failed fast-forward shows.
- **Forks taken.**
  - No `log:` block. The cert timer's block has a reason specific to
    renewal; `venture-manager-backup-timer`, the other 15-minute
    oneshot, has none.
  - Did not start `estate-manager-audit.service`. It is estate-manager's
    unit; the owner was asked to run it.
- **Restarted the daemon** at 06:25:06 to serve the docstring edit,
  under the owner's standing permission of 2026-10-21.
- **Stacked**: the cut-over opened `Estate wiring check and this
  monitor read different settings files` at 06:20, because the estate's
  05:04 audit still names the old symlink target. Recorded as
  `SNAG-CFG-009` and a task under Session 462. The owner re-ran the
  estate's audit at 06:28 and the warning closed at 07:26:06, in the
  same judge run that closed three idle nudges; STATUS.md's Alerts now
  names the 2 open rows.

## Session 461: STATUS.md's Deploy and Alerts, rewritten

Opened on Session 460's Next action. Docs only.

- **The 2026-11-19 08:19:18 start was a boot**, after a 325-package
  system upgrade and a clean `poweroff` at 22:12:05 on 2026-11-18. The
  journal names no person, only a `poweroff` client in the user
  session, so the paragraph names none.
- **Forks taken.**
  - Bumped `Last Updated` to 2026-11-25, which Session 460 declined.
    Every paragraph of the block was re-measured first, and the disk
    paragraph was false, so it was rewritten too.
  - Said the boot did not load `a68e608`. A reload at 16:53 UTC on
    2026-11-17 had already installed its `services.yaml` entries.
  - Left the pacman `python-*` upgrades out. The daemon runs from its
    own venv.
- **Stacked**: `/` is at 87.0 % and rising about 0.44 points a day. It
  is recorded in tasks.md under Session 461 and made the Next action.
- **Logged** estate message `0ff03232-df47-4577-9cd3-38d6f39477e6`
  (dotfiles' live folder) as two waiting tasks under Session 461 and
  closed it.

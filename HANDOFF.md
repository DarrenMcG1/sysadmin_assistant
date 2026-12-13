# Handoff — 2026-12-13 (Session 518)

## Next action

Pick with the owner the next post-freeze work from the open snags, tasks.md's rows and ideas.md's v2 list. *(For: owner, ~15 min)*

## Scheduled action

- 2027-01-04: ask the owner whether the sweep-witness pick held up
  (`docs/conventions/option-trial.md`, the first row).
- 2027-01-07: ask the owner whether the first pick after the freeze
  held up (`docs/conventions/option-trial.md`, the second row).
- 2027-01-12: ask the owner whether the Steam drop-in pick held up
  (`docs/conventions/option-trial.md`, the third row).
- 2027-01-13: ask the owner whether the journal flood detector pick
  held up (`docs/conventions/option-trial.md`, the fourth row).
- 2026-12-20: read the journal for Steam's lines since the corrected
  drop-in went in (`docs/roadmap/tasks.md`, the open row under
  Session 512).
- 2026-12-20 03:00 UTC: STATUS.md's timed prediction comes due; the
  preflight reports it, then a session re-measures it.
- 2027-02-01: the owner reads the v2 list in `ideas.md`; the
  manifest's `freeze.until` carries the same date. The same reading
  keeps or kills audit J's 18 old snags and 7 old tasks and ideas,
  listed under that row in `tasks.md`.

## Session 518: venture-chat-large's journal volume filed

The handoff's Next action. One branch, `session-518-venture-filing`,
cut from `main` at `a62e2c5`. Docs only.

- Filed at venture-assistant as message
  `33a638a3-efc1-4f76-bfd3-a7316418716c`, flagged `no_action`: the
  log level is theirs and nothing opens an alert here.
- Re-measured per unit before filing, so the figures differ from
  Session 517's identifier-wide count: `venture-chat-large` wrote
  1,189,334 lines since 2026-12-05, peak 110,928 in the hour from
  2026-12-09 00:00 UTC, 69,725 of them (63 %) the prompt-cache dump;
  `venture-chat` wrote 1,101,242, peak 37,176 an hour.
- Dropped from the draft: a claim about which llama-server flag
  quietens it, unverified on this build.
- The Next action goes to the owner, as after Session 515: every open
  row left waits on a date, an event or another repository.
- Estate messages: `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 517: the journal flood detector built

The handoff's Next action. One branch, `session-517-journal-flood`,
cut from `main` at `fbd04da`. Code in `4c74892` (module), `868a233`
(agent, config, tests), `bf528f0` (fixture) and the lenient decode `d225525` in
`_run` (`sysadmin/monitor/journal.py`), which the `-o cat` read needed:
a non-UTF-8 identifier raised out of the agent's whole run.

- `SNAG-LOG-023` closed: `Journal flood from <identifier>`, `warning`,
  at 250,000 lines an hour from one `SYSLOG_IDENTIFIER`.
- The measurement changed the premise. The busiest program that is not
  a fault is venture's `llama-server` at 112,538 in a trailing hour,
  not a quiet one near the box's 8,000, so the line sits between it
  and Steam's 682,662. Rejected: 200,000 (1.8 times above
  `llama-server`) and a per-identifier exemption list.
- One `-o cat` read, not JSON: 1.75 s on Steam's worst hour against
  7 s. Stated limit: a flood near ten million lines an hour times the
  read out and raises nothing; the window row still opens.
- Stacked and done: estate-manager's `/api/estate/sessions/runs` gained
  `final_message_chars` (message `8223d8b2`, for information), which
  redded `tests/test_session_runs_judge.py`'s live half on clean
  `main`; the recorded fixture gained the key as null (`bf528f0`).
- Stacked and recorded, not worked: `llama-server`'s nightly volume,
  the row under Session 517 in `tasks.md`.
- Estate messages: `8223d8b2` and `91fc535c` open, both for
  information, read and not logged.
- Session 479's emptied section and Session 501's handoff section
  removed (git keeps both).

## Session 516: the journal flood detector picked

The handoff's Next action. One branch, `session-516-next-pick`, cut
from `main` at `a91e4a2`. Docs only.

- Four options put to the owner unmarked: `SNAG-TEST-023` (database
  tests no push half runs), the v2 certificate-expiry alert,
  `SNAG-FILES-003` (duplicate figures counting hardlinks) and
  `SNAG-LOG-023` (a per-program journal flood row). Lean 4, drawn into
  slot 4; the owner picked 4, "It already bit". Record:
  `docs/conventions/leans/2026-12-13-second-work-after-the-freeze.md`.
- Not built here: the pick was this session's concern, and the build
  (module, agent wiring, config, tests, design notes) is its own
  sitting. The row under Session 516 in `tasks.md` holds its done test
  and the measurement owed first: the snag names no per-identifier
  line, only the box's total quiet rate and Steam's flood rate.
- Rejected from the list: the Session 470 row (three readers of
  estate-manager's work folder), the Alfred updater window and
  `SNAG-SVC-009`; none has bitten.
- Estate messages: `91fc535c` still open, for information, not logged.
- Session 500's section dropped to keep the handoff under 500 lines
  (git keeps it).

## Session 515: the box-half row ticked

The handoff's Next action, the open row under Session 479. One branch,
`session-515-box-half-ticked`, cut from `main` at `2d7b62a`. Docs only.

- Ticked on four readings, not one: message `669dab03` closed by
  estate-manager at 08:03 UTC on 2026-12-04, with no close note;
  alert `49e35714` resolved at 07:55 that morning;
  `estate-manager-scan-check.service`'s newest run (09:40 GMT today)
  ended `success`, status 0; and the box test `-k scan-check` passed.
- Removed Session 511's section, whose only row Session 514 ticked.
- Left open: `SNAG-TEST-024`, the witness's misleading wording when a
  run crashes before its logging starts. It is its own entry.
- The Next action goes to the owner: every open row left waits on a
  date, an event or another repository, and post-freeze work is picked
  with the owner (`CLAUDE.md`, the freeze section).
- Estate messages: `91fc535c` still open, for information, not logged.
- The handoff passed 500 lines; Session 499's section was dropped
  (git keeps it).

## Session 514: the freeze's lift written as `lifted`

The handoff's Next action, the open row under Session 511, from estate
message `88251b9e-c3fe-4d04-8f9a-16912d7f8c32` (project-manager). One
branch, `session-514-freeze-lifted`, cut from `main` at `cfc7df2`.

- `.project.yaml`'s `freeze:` reads `until: 2027-02-01` and
  `lifted: 2026-12-07` (`a2b940e`); the comment above it quotes the
  owner's lift and cites estate ADR-0270. 2027-02-01 is the date
  `d59ffe8` first declared, so the Scheduled action's line for it is
  true again.
- Checked before writing: estate-lib's `Freeze` forbids unknown keys,
  so a daemon on an older library would refuse the manifest and fail
  its next start. The key landed on 2026-12-11 (`fcc34a1`) and
  `sysadmin.service` last started 2026-12-12 19:59. The live folder's
  venv parses the edited file; the 502 tests that read the manifest
  pass. Not yet checked: the board's row, after the next scan.
- Rejected: a `decisions:` entry. The contract asks for one when the
  aim moves, not for a lift, and the comment carries the why.
- The Next action first named the Session 470 row (estate-manager's
  work folder read by path), then was changed: the owner's pick of
  2026-12-07 covered this repository's own live-folder move, not that
  row, and post-freeze work is picked with the owner. The box-half row
  under Session 479 is owed instead: its trigger fired, and
  `-m box tests/test_services_registry.py -k scan-check` passed here.
- Message `88251b9e` recorded done; the live folder moved to `20d8ad2`
  by starting `sysadmin-assistant-live.service`, and the daemon
  answered `/api/health` 200 after it, with no manifest refusal in its
  journal.
- Read and not logged: estate message `91fc535c`, flagged for
  information (transient scopes are not declared in `services.yaml`).

## Session 513: `aim: none` declared

The handoff's Next action, the first open row under Session 511, from
estate message `4f6bec9d-d3ce-423e-8fb9-8f9185dce5df`. One branch,
`session-513-aim-none`, cut from `main` at `bd15b80`.

- `.project.yaml` declares `aim: none` (`f45aacc`), with a comment
  naming the message and a `decisions:` entry dated 2026-12-13, the
  first entry this manifest carries. The estate's reading was checked
  rather than copied: `~/.claude/USER.md` lists this repository with
  the tooling that keeps the machine working, "not an aim in itself",
  and `CLAUDE.md` already said none of its work moves an aim.
  estate-manager and dotfiles declared the same word with a comment
  and no entry; the entry here is because the task asked for one.
- Checked: estate-lib's parse in this checkout reads `aim: none` and
  the new entry back; the 464 tests that read the manifest pass. Not
  yet checked: the board's row, which moves at the scan after the
  merge (`curl -s http://127.0.0.1:8400/api/projects/board`).
- Rejected: writing the freeze's `lifted` key in the same commit. It
  is the second open row under Session 511, from another message, and
  now the Next action.
- The handoff was 522 lines, over the estate's 500-line bound; the
  sections for Sessions 497 and 498 were dropped (git keeps them).

## Session 512: the Steam drop-in, corrected and checked

The handoff's Next action, Session 511's owner row. Two branches cut
from `main`: `session-512-steam-drop-in-check` at `532e776`, merged as
pull request 49, and `session-512-steam-drop-in-holds` at `3922627`.
Docs only.

- **Placed and checked**: the owner wrote `quiet.conf` at 05:52:30 UTC
  on 2026-12-13 and opened Steam at 05:52:59. The drop-in loaded and
  Steam's logger `srt-logger` was skipped, but the unit stored 112
  lines in its first 33 seconds and 146 in five minutes, 28 of them
  the web helper's, on a journal stream named `pressure-vessel-wrap`,
  Steam's container launcher.
- **Why**: with standard error on `/dev/null`, the launcher chain
  opens a journal stream in its place; the Steam client's and the web
  helper's standard error read `socket:`, the start script's
  `/dev/null`. Session 511's stand-in mimicked `steam.sh` line 199
  with a shell and never ran the launcher.
- **What was driven**, on throwaway transient units with the real
  launcher `srt-client-container` running a shell in place of the
  Steam client: the file as placed stored 200 of 200 lines of standard
  error; with the launcher's switch `SRT_LOG_TO_JOURNAL=0`, 200 of
  200; with `file:/dev/zero` for both outputs, 0 of 200 and then 0 of
  400 twice. That the launcher swaps only on `/dev/null` is a reading
  of those counts, not read in its code.
- **Handed over**: the corrected command, the same file with
  `file:/dev/zero` for both outputs
  (`docs/conventions/leans/2026-12-12-steam-journal-flood.md`, the
  2026-12-13 section).
- **Driven on real Steam**: the owner placed it at 06:47:45, after
  Dota 2 closed, and reopened Steam at 06:54:20. Standard output and
  standard error read `/dev/zero` on all 16 processes read down the
  chain, and the unit stored 0 lines in its first 64 seconds, against
  112 in 33 seconds on the first file. One line a start is left,
  `steam-runtime-steam-remote`'s "Steam is not running".
- **Not read**: a game scope, and a flood day. The flood came on four
  of the eight days Session 511 measured; the later reading is a row
  in `tasks.md`, on or after 2026-12-20.
- **Rejected**: writing the file from here, as in Session 511; ticking
  Session 511's check row, since the check ran and failed, so it moved
  to Session 512 rewritten; two lighter stand-ins,
  `steam-runtime-supervisor` and `pv-adverb`, which stored 0 of 200
  under the file as placed and so did not reproduce the fault.
- **Estate messages**: none open.

## Session 511: the owner ruled on Steam's journal flood

The handoff's Next action, Session 507's owner row. On branch
`session-511-steam-flood-ruling` cut from `main` at `ec95da0`. Docs only.

- **The ruling**: the drop-in for Steam, because he does not need
  Steam's logs. Lean was the Steam setting (GPU rendering in web views
  off), at 2 of 4; result disagree
  (`docs/conventions/leans/2026-12-12-steam-journal-flood.md`).
- **What decided the drop-in's shape**, driven on a stand-in transient
  unit `app-floodtest@…`, removed after: a template drop-in loads on a
  transient instance; `LogRateLimit*` and `LogLevelMax` load and are
  ignored for a user unit (2,000 of 2,000 and 500 of 500 stored); null
  output alone leaves Steam's logger `srt-logger` writing 200 of 200,
  since it opens a journal stream of its own, and no `SRT_*` variable
  stops it; `STEAM_RUNTIME_LOGGER=0`, which `steam.sh` line 199 reads
  to skip the logger, with null output stored 0 of 200.
- **Rejected**: writing the drop-in from here, since this repository
  does not write Steam's unit config; restarting Steam to test it, since
  a game scope was running.
- **Not yet driven on real Steam**; the check is a task row.
- **Estate messages**: `4f6bec9d` (declare `aim:`) and `88251b9e`
  (write the freeze's `lifted:`) logged as tasks; `d9d34301` read and
  closed with nothing to do, since `sysadmin.service` restarted at 19:59
  after the `aim` key went live.

## Session 510: Steam filled `/`, and four games can do it again

The handoff's Next action, estate message `9e11dc47` from alfred-glance.
On branch `session-510-disk-full` cut from `main` at `269daa8`. Docs only.

- **What filled it** (Steam's `logs/content_log.txt` against
  `resource_snapshots`): Baldur's Gate 3's scheduled update at 04:52 UTC
  found its files missing and re-downloaded the whole game, exactly
  144.9 GiB; Path of Exile 2's update from 10:35 staged a full 135 GB
  copy beside the install, and `/` read 100.0 % from 10:54 to 11:04.
- **What freed it**: the Baldur's Gate 3 folder was deleted by hand at
  about 11:07:57, while Filelight was open, with Steam's manifest left
  behind (155.2 GiB, about 10 GiB of it unaccounted for); Path of Exile
  2's commit at 11:26:50 deleted its old copy (84.4 GiB). The actor is
  inferred: the owner's shell history and every Claude transcript in
  that window show no delete.
- **Left armed**: four manifests claim games whose folders are gone or
  empty, 408.9 GiB in all; the owner's row in `tasks.md`. Rejected:
  editing or removing the manifests from here, which changes the
  owner's Steam library; and a new check, because `Critical disk usage
  on /` fired at 05:04 and again at 11:24 as built.
- STATUS.md's disk paragraph now dates the open row to 11:29:47 on
  2026-12-12, not 2026-11-09; the claims check reads `ok` throughout.
- **The owner uninstalled the four games** the same evening (pull
  request #46 then merged); a sweep of every manifest against its
  folder finds none missing or empty, and `/` has 231 GiB free.
- The daemon restarted at 19:59:00 from `sudo systemctl restart
  sysadmin.service` in a terminal in estate-manager's folder, not from a
  deploy; STATUS.md's Deploy paragraph now says so.

## Session 509: a scheduled clone can build this repository

The handoff's Next action. On branch `session-509-estate-lib-path` cut
from `main` at `a44bbc1`.

- **The fix** (`6732972`): `pyproject.toml` and `uv.lock` name
  estate-lib by the absolute path
  `/home/gaddi/.local/share/estate-manager-live/lib`, as Alfred does.
  Rejected: keeping it relative, since this tree is built at four
  depths under the home folder (work folder, live folder, scheduled
  clone, second-run clone) and one relative path reaches the library
  from one of them; an estate-side link or a changed setup step, which
  estate-manager declined in message `2b4bba67` and which would be a
  write into another repository's runtime config.
- **CI** now makes `/home/gaddi` on the runner with `sudo` and links
  the estate-manager checkout there. The old "without sudo" reason was
  a preference: the workflow already runs `sudo apt-get`.
- **Tested**: in a fresh clone seven levels under the scratchpad,
  `uv sync --all-extras --frozen` (the launcher's exact step) exits 0
  on the branch and `estate` imports from the live folder; `main` in the
  same clone exits 2 with the scheduled run's `Distribution not found`.
  The pull request's CI is the test of the runner link.
- **The critical row** `Scheduled session failed: sysadmin-assistant
  (b8446709)` is now named in STATUS.md's Alerts block, with a
  paragraph. It closes on its own about 09:30 UTC on 2026-12-13, 22
  hours after the run ended (`judge_session_runs`), and the block's
  count then reads one high until a session moves it. The claims check
  read `ok` on every line after the edit.
- `scripts/live-update` and `install-live.sh` still leave estate-lib
  out of the sync and install it with `uv pip`; that is still correct
  and is no longer needed. Only the comment changed (`84bcc16`).
- The first real test is the next housekeeping run here, no earlier
  than 11:30 on 2026-12-19.
- **Merged** as pull request #44 (`a935676`), CI green. The live
  folder's update, started by hand, synced its venv and restarted the
  daemon at 17:18:48; STATUS.md's Deploy paragraph says so (pull request
  #45), and estate message `2b4bba67` is marked done.

## Session 508: `llama-server degraded` follows Deadlock

The handoff's Next action. On branch `session-508-llama-evictions` cut
from `main` at `8b8f7d7`. Docs only.

- **The finding**: all 10 eviction rows since `game_spans` began on
  2026-11-12 opened while Deadlock was running, measured by joining
  each row's `created_at` to the spans covering it with no margin; the
  11th row since then (01:09 on 2026-11-23) was a GPU context older
  than a reset. The row closes on its own; STATUS.md's Alerts block
  now has a paragraph saying so, written as the boot rows' paragraph
  is. Rejected declaring the title flapping: that only sets an open row
  aside from the count, and the row is closed now.
- **Two concerns found and logged, not worked**, as Session 508's rows
  in `tasks.md`: a `critical` row for this repository's scheduled
  session, whose clone failed `uv sync` because `pyproject.toml` names
  estate-lib by a path relative to a folder two levels under the home
  folder; and estate message `9e11dc47` from alfred-glance, `/` full at
  11:05, with this repository's own readings of the morning added.
  The message is closed, its note naming the task.
- **The inbox emptied, at the owner's ask.** Estate-manager's
  `2b4bba67`, the same `uv sync` failure seen from the launcher, is
  cited in that task row with what it adds, and closed. The three
  for-information messages were read and closed rather than logged as
  tasks, since they ask nothing: `07b41c2f` (the scan runs on each
  commit; a `purge:` error is the 04:30 snapshot purge failing),
  `671e2471` (a `timed` run kind, which our judge prints as it prints
  any other) and `69d16d11` (`freeze.lifted`; its window closed when
  the daemon restarted at 19:54 on 2026-12-11, after the merge at 11:17).
- **The claims check still reads `no`** on alerts and open titles,
  for the critical row; it is the Next action.
- Ticked Session 507's second row; removed Session 504's, ticked by
  Session 507. Sessions 496 to 492 deleted from this file to keep it
  under 500 lines; they are in git at `8b8f7d7`.

## Session 507: the short journal window was Steam's

The handoff's Next action. On branch `session-507-journal-window` cut
from `main` at `32bb93d`. Docs only.

- **The cause**: Steam's web helper logs `eglGetMscRateANGLE:
  glXGetMscRateOML failed` about 600,000 times an hour on some nights,
  13.4 M lines from 2026-12-04 to 2026-12-11, and each such day took
  about a third of journald's 8G cap. Written up in STATUS.md's
  Session 507 entry.
- **The row closed by ageing**, at 17:47:39, the head still at
  2026-12-04 17:45:37; nothing was fixed, so it will reopen.
- **What starts the flood is not established**: powerdevil's display
  events do not line up with its start or end. Rejected claiming the
  screen sleeping as the trigger for that reason.
- **`LogFilterPatterns=` is ruled out** by `systemd.exec(5)`: system
  services only. The remedy is an owner's ruling, recorded as Session
  507's first row in `tasks.md` with the options still to check.
- **Two things found and left**: `SNAG-LOG-023`, no early row for a log
  flood, only for core-dump loops (a v2 detector); and a new open row,
  `llama-server degraded` at 21:44, that the Alerts paragraph does not
  name, Session 507's second row and the Next action.
- Ticked Session 504's row; removed its first row, ticked by Session 506.

## Session 506: the global friction rule quoted by its current name

The handoff's Next action. On branch `session-506-friction-quote` cut
from `main` at `5b6ee45`. Docs only.

- **The fix** (`0aa59b2`): CLAUDE.md's pointer section quoted the
  global as carrying "File cross-repo friction; do not absorb it"; the
  global's rule is now "Cross-repo friction is filed, not absorbed",
  a one-line rule under *During the session* that leaves the recipe,
  caps and receiver default to the brief's §1 (checked: the brief's
  section of that name sits inside its §1). The old quote is kept as
  history with its end date; the POST recipe and its `sender` are
  unchanged, as the message asked.
- Ticked Session 504's first row; removed Session 503's ticked row.

## Session 505: `dotfiles-memory-timer` declared

The handoff's Next action. On branch `session-505-dotfiles-memory-timer`
cut from `main` at `4431895`.

- **The entry** (`b22fe74`): `dotfiles-memory-timer` in `services.yaml`,
  in the shape dotfiles' message `336ba61c` suggested and beside
  `dotfiles-live-timer`: `kind: timer`, user scope, `controllable:
  false`. Before writing it: `list-unit-files` listed both units, the
  timer active since 08:27, and the 19:00 run ended `status=0/SUCCESS`.
- **No `log:` block**, the choice `planning-manager-pings-timer` made:
  the script's 13 journal lines that day were all PRIORITY=6, so a
  `warning` filter would store none. A failed run still shows, through
  the unit's Result.
- **Checked**: the 162 tests that read `services.yaml` pass, and
  `load_services` against the live registry reads 61 services with the
  new one resolved to project `dotfiles`.
- Ticked Session 503's row; removed Session 500's ticked row.
- **Merged as pull request #37** (`8b2867b`), then the live folder's
  update started by hand: it moved `4431895..8b2867b` at 19:54:34 and
  restarted the daemon for the changed `services.yaml`.
  The daemon's first reading of `dotfiles-memory-timer`, at 19:59:47,
  was `ok`, Result `success` from the 19:00 run.
- **STATUS.md's Deploy paragraph re-measured** on a second branch,
  `session-505-deploy-remeasure`: the postflight's one issue was its
  start time, stale since a restart at 13:02:33 that nothing recorded.
  The journal says it was a `sudo systemctl restart sysadmin.service`
  typed in a terminal in estate-manager's folder, a clean stop; the
  paragraph now names it and the 19:54:47 deploy.

## Session 504: the two boot rows dropped from STATUS.md

The handoff's Next action. On branch `session-504-boot-rows-dropped`
cut from `main` at `bf83b83`. Docs only.

- **Neither boot row opened at the 20:44 boot of 2026-12-10**, and both
  fixes were exercised, not just absent: `alfred-backend.service`
  logged `wait-for-deps: ready after 6s (pg)` before its migration, and
  `dotfiles-live.service` met `Could not resolve hostname github.com`,
  retried and finished. STATUS.md's boot paragraph keeps only
  `venture-pipeline degraded`, which opened at 20:59 and closed at
  21:55. Session 500's row ticked; Session 502's ticked row removed.
- **Second concern, recorded not worked**: `Short journal window`
  opened at 08:15 on 2026-12-11 (journal back 6.6 days), so the Alerts
  paragraph's count reads 4 against 3. Session 504's second row in
  `tasks.md`.
- **Estate messages**: estate-auditor's
  `ae4a6fdb-42c7-46fa-9765-07e75eeffb95` (fix CLAUDE.md's quote of the
  global friction heading) logged as Session 504's first row and
  closed; dotfiles' `e3cdedae-2ab8-490b-bca6-66fd0d9f3a9f` (the
  `dotfiles-memory` units exist) noted on Session 503's row as its
  trigger met, and closed. estate-manager's `69d16d11` is flagged for
  information: read, not logged.

## Session 503: STATUS.md's opening block re-measured

The handoff's Next action. On branch
`session-503-status-deploy-remeasure` cut from `main` at `e2ae46d`.
Docs only.

- **The restart was the deploy, not a fault.** The box booted at
  20:44:06; the daemon started at 20:44:24; at 21:45:35 the live
  folder's timer moved it `9f07fb7..e2ae46d` (pull request #34) and
  sent TERM, and the new process answered at 21:45:49. The Deploy
  paragraph says so; every claim reads `ok`.
- **The alerts needed nothing**: the two extra rows Session 502 saw
  were boot rows that closed on their own (`Estate scan stale` at
  21:45, `venture-pipeline degraded` at 21:55), and the count is 3,
  the three the block names.
- **Seen, not worked (the Next action)**: of the alerts opened since
  the 20:44 boot, neither `Log error: alfred-backend.service` nor
  `dotfiles-live-timer critical` is among them, which is what Session
  500's row waits on.
- **Estate message logged**: dotfiles' `336ba61c-4b98-4b8c-9709-6b0da91ce0ff`
  (a `dotfiles-memory` unit pair for `services.yaml`) is Session 503's
  row in `tasks.md`, triggered by the units existing; closed, naming
  the row.
- Removed Session 501's ticked row; ticked Session 502's.

## Session 502: the schema claim asks the live folder

The handoff's Next action. On branch `session-502-schema-claim-live`
cut from `main` at `9f07fb7`.

- **The fix** (`21462a6`): `check_schema` in `sysadmin/ops_claims.py`
  runs `<WorkingDirectory>/scripts/check-migrations.sh`, the unit's
  folder read by the `unit_folder` helper the deploy claim now shares,
  and maps exit 0/1/2 back through `EXIT_STATUS`. A unit naming no
  absolute folder, a script that cannot run, a 30 s timeout and any
  other exit are `unknown`. Driven live: `021, the head of
  ~/.local/share/sysadmin-assistant-live`, 0.27 s.
- **Fork**: the folder's own script, not `packaged_head` called here
  on the live `alembic/`, which would be this checkout's code and
  `config.yaml` answering for the daemon's. Checked first that the
  live venv's `sysadmin` resolves to the live folder, not the work one.
- **The window's detail**: when the work folder matches and the live
  folder does not, the claim names the merge and the live unit's start
  rather than the script's own `alembic upgrade` remedy, which is wrong
  there. The pre-commit hook and postflight still ask the work folder.
- **Tests**: 15 in `TestSchemaFromTheLiveFolder`, at real stand-in
  scripts under `tmp_path`. The wiring test went red when `check_all`
  was put back on the work folder's verdict, then green on restore.
- **Second concern, recorded not worked**: STATUS.md's opening block
  reads stale on the daemon start and the alerts (5 open against 3).
  Its row is under Session 502 in `tasks.md`, and it is the Next action.
  The test count, which this change moved, is re-measured at 4867.
- Removed Session 496's ticked migration row; ticked Session 501's.
- Estate messages `07b41c2f` (the estate's per-commit scan and 90-day
  purge) and `671e2471` (a `timed` kind on the sessions runs route,
  which the judge prints as any other) are flagged no-action: read, not
  logged; the estate's weekly sweep closes them.

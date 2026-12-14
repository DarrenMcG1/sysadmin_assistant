# Handoff — 2026-12-14 (Session 525)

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
- 2027-01-13: ask the owner whether the true duplicate figures pick
  held up (`docs/conventions/option-trial.md`, the fifth row).
- 2027-01-13: ask the owner whether the duplicate group count pick
  held up (`docs/conventions/option-trial.md`, the sixth row).
- 2027-01-14: ask the owner whether the Alfred update window pick
  held up (`docs/conventions/option-trial.md`, the seventh row).
- 2027-01-14: ask the owner whether the Alfred update window signal
  pick held up (`docs/conventions/option-trial.md`, the eighth row).
- 2026-12-20: read the journal for Steam's lines since the corrected
  drop-in went in (`docs/roadmap/tasks.md`, the open row under
  Session 512).
- 2026-12-20 03:00 UTC: STATUS.md's timed prediction comes due; the
  preflight reports it, then a session re-measures it.
- 2027-02-01: the owner reads the v2 list in `ideas.md`; the
  manifest's `freeze.until` carries the same date. The same reading
  keeps or kills audit J's 18 old snags and 7 old tasks and ideas,
  listed under that row in `tasks.md`.

## Session 525: the Alfred update window, built

The handoff's Next action, Session 524's row in `tasks.md`.

- Measured first: Alfred's `live-update` (live folder `85c17f7f`) still
  pauses the same three timers. Since 2026-12-05 03:34 (the journal's
  start) `alfred-evaluate.timer` stopped 27 times: 3 at shutdown, 24 by
  `live-update`, of which `alfred-live.service`'s journal shows 1. The
  other 23 were by-hand runs, which Alfred's `CLAUDE.md` asks for after
  a merge. The one incident since 2026-12-02, three criticals at
  2026-12-12 15:24:47, was by hand, so the row's signal would have
  caught none of it.
- Put to the owner unmarked, lean committed first (`abaf5a9`), place
  drawn with `shuf`: the script's lock file, re-read before critical,
  Alfred deploys through the unit, the unit only. Lean: the lock file,
  at 1. Pick: Alfred deploys through the unit, at 3, reason "One deploy
  path". Disagree; the eighth row of `docs/conventions/option-trial.md`.
- Filed at Alfred: `1900f73d-829e-43e5-bc88-bf541480e60b`, asking its
  sessions to deploy by `systemctl --user start alfred-live.service`.
  The hold was built now rather than after their answer, because the
  code does not depend on it.
- Built (`2492508`): `updated_by` on `ServiceEntry`, refused at load
  where nothing reads it; an inactive timer reads `degraded` while the
  updater is `activating`, with one re-read when it is idle; the
  restart held, not spent. Declared on `alfred`, `alfred-frontend` (its
  rebuild runs up to 600 s, a second entry the row did not name) and
  the three timers. 11 tests; 4 go red with the hold and the re-read
  mutated off.
- Rejected: keying on `active` (a `RemainAfterExit` oneshot would hold
  for ever) and `skipped` for the excuse (never escalates if a run
  hangs).
- Session 524's row ticked; remove it next closing commit. A follow-up
  row under Session 525 waits on Alfred's close note.

## Session 524: the Alfred update window, picked

The handoff's Next action. Put four options to the owner unmarked, the
lean written and committed first (`fc0870f`), its place drawn with
`shuf`: the Alfred update window (v2), estate-manager's work-folder
paths (Session 470's row), three more cut counts (`SNAG-FILES-005`),
and the deploy line after a branch hop (`SNAG-SYSD-013`).

- Left out by Session 522's rule, offered twice and not picked:
  `SNAG-TEST-023` (three times) and `SNAG-SVC-009` (twice, and in a
  bundle once); the question said so. Audit J's old items stayed off
  the slate for the 2027-02-01 reading.
- Lean: three more cut counts, at 3 of 4. Pick: the Alfred update
  window, at 1, reason "Alfred matters most". Disagree; the seventh row
  of `docs/conventions/option-trial.md`.
- The build is the row under Session 524 in `tasks.md`; it measures
  first which timers Alfred's live update stops, from the script in the
  live folder, because Session 476's three are twelve days old.
- Session 522's ticked row removed from `tasks.md` (git keeps it,
  `c509c45`).
- Estate message `1242c2d2-4f08-47e7-b402-4cadca65b037` (ours, to
  Alfred, the duplicate count's step): closed by Alfred 2026-12-14
  08:35 UTC, "Read; nothing owed": no Alfred code reads
  `duplicate_groups`, only recorded fixtures and a key list in their
  `docs/external/briefing_producers.md`. No task logged there; nothing
  to tick here.
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.
- Seen, not worked: `High disk usage on /` open since 2026-12-12 at
  84% (256 GB free).

## Session 523: the duplicate group count built, merged, SNAG-FILES-004 closed

The owner merged pull request #63 as `a049db0`. Live update by hand at
21:59:57, daemon up at 22:00:09; the first scan after it, at 22:03:33,
stored 24,269 against 200 before. `findings_count` 29,615 → 53,684.
Snag closed, Session 522's row ticked (remove it next closing commit).

The handoff's Next action. One branch,
`session-523-duplicate-group-count`, cut from `main` at `053a620`;
pull request #63, left open because `sysadmin/files/**` is on
estate-manager's enforced paths.

- Measured first, as the row asked: every reader of
  `duplicate_groups_count` wants the full figure (recommendations,
  disk review, five routes, the tray, the briefing). Outside, Alfred
  passes the briefing metric into the morning digest; filed for
  information before the merge, `1242c2d2-4f08-47e7-b402-4cadca65b037`.
  `896b20c`'s message says no outside reader exists: its sweep missed
  two repositories' paths, and the message stands as pushed.
- Code in `896b20c`: `_scan` returns `duplicate_groups_total`, taken
  before the cut to 200; `_execute` stores it. Four tests drive 201
  groups through `_execute`; two go red at 200 on the old line.
- Driven from the branch, not stored: 200 listed, 24,269 counted.
- Expected after the merge: the run's `findings_count` rises by about
  24,000, and the first disk review and `/report/delta` show a one-off
  step from 200. Not suppressed (`docs/design/files.md`, last section).
- Rejected: a column for the reclaim total over all groups, which needs
  a migration and was not in the row.
- Second concern, recorded not worked: `SNAG-FILES-005`, the same
  defect in `empty_dirs_count` (200), `similar_folders_count` (100) and
  `stale_files_count` (500); a row under Session 523 in `tasks.md`.
- Sessions 506 and 507's sections dropped to keep the handoff under 500
  lines (git keeps them).
- Postflight: suite green under the vacuous-guard gate; STATUS.md's
  test count moved to 4891. Left stale: its Alerts paragraph, which
  names 3 open rows while `llama-server degraded` opened at 20:24 UTC
  (Session 508's Deadlock pattern) and `Estate scan could not reach
  sources` at 22:01:09, a minute after this session's restart; not
  read, not this session's concern.
- Estate messages: `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 522: the duplicate group count, picked

The handoff's Next action. Put four options to the owner unmarked, the
lean written and committed first (`fb4e689`), its place drawn with
`shuf`: silent failed-timer advice (`SNAG-SVC-009`), the duplicate group
count (`SNAG-FILES-004`), Alfred's update window (v2), and unseen
database tests (`SNAG-TEST-023`). The certificate expiry alert was left
out, offered twice and not picked; the question said so.

- Lean: unseen database tests, at 4 of 4. Pick: the duplicate group
  count, at 2, reason "Finishes the last work". Disagree; the sixth row
  of `docs/conventions/option-trial.md`.
- The build is the row under Session 522 in `tasks.md`; it measures
  the readers of `duplicate_groups_count` first, because the run's
  `findings_count` sums it and would jump by about 24,000.
- Session 519's two ticked rows removed from `tasks.md` (git keeps
  them, `fd111ce`).
- Estate messages: `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 521: the true duplicate figure stored, SNAG-FILES-003 closed

Started from `main`'s handoff, whose Next action still named the build:
Session 520's closing records sit on its unmerged branch. Found the
branch and pull request #60 before writing code, so nothing was built
twice. Added the one figure Session 520 left unmeasured, on its branch:
the full read near cold takes 27.4 s, against 9.2 s warm by the same
script (`docs/design/files.md`, the last section). The scan's own runs
take 116 to 146 s.

- The owner merged pull request #60 as `01c9292`. Moved live by hand
  (`sysadmin-assistant-live.service`) at 19:09:48; the migration check
  matched at schema 021.
- The first scan after it, 19:13:22, 154 s: the top 50 groups sum to
  5,975 MB, the branch's figure exactly, against 7,011 MB from the
  14:53 scan and 7.9 GB on 2026-11-12; all 50 keyed by SHA-256.
  `/api/files/actions` reads "frees at least 5.8 GB". `SNAG-FILES-003`
  closed; both rows under Session 519 in `tasks.md` ticked.
- Session 505's section dropped to keep the handoff under 500 lines
  (git keeps it).
- Left: `SNAG-FILES-004`, the group count still reading 200. The Next
  action goes to the owner, as after Session 518.
- Estate messages: `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 520: true duplicate figures built, merge pending

The handoff's Next action. One branch, `session-520-true-duplicates`,
cut from `main` at `6d9708e`; pull request #60, left open because
`sysadmin/files/**` is on estate-manager's enforced paths.

- Priced before building, by driving the agent's own walk: 26,522
  fingerprint groups, 63,318 inodes, 19.8 GB of full reads, 18 s with a
  warm page cache; the cold cost is Session 521's. The row said the
  scan is weekly; it runs every 24 hours and after each daemon start.
- Code in `95f1d59`: the scan confirms each fingerprint group with the
  planner's helper, moved into `agent.py` to avoid an import cycle;
  `hash` is the full-content digest, `count` the distinct copies.
- Found while pricing: 253 candidate paths were symlinks, which the
  scan's `stat()` follows and the planner's walk skips. The scan now
  skips them too, so the fix covers symlinks as well as hardlinks.
- Rejected: skipping the full read for files of 1 MB or less, whose
  fingerprint already covers the whole file. It saved 1.7 of the 18 s
  and needs a second code path beside the one the planner trusts.
- Driven from the branch, not stored: top 50 sum to 5,975 MB against
  7,011 MB pre-fix today; all groups 9.06 GB against 12.39 GB. The
  stored reading after the merge is a task under Session 519.
- Second concern, recorded not worked: `SNAG-FILES-004`, the stored
  group count is always 200 because the scan truncates before counting.
- Estate: `33a638a3` (Session 518's filing to venture-assistant) was
  closed with a note: venture-assistant's `af54e2b` adds `--cache-ram 0`
  to both chat units, which removes the per-request prompt-cache
  listing; about 16 info lines per request remain. Nothing to tick:
  the filing was for information. `8223d8b2` and `91fc535c` still open,
  for information, not logged.
- Sessions 503 and 504's sections dropped to keep the handoff under 500 lines
  (git keeps it).

## Session 519: true duplicate figures picked

The handoff's Next action. One branch, `session-519-third-pick`, cut
from `main` at `e09dd2f`. Docs only.

- Four options put to the owner unmarked: `SNAG-FILES-003` (duplicate
  figures counting hardlinks), `SNAG-TEST-023` (database tests no push
  half runs), `SNAG-SVC-009` (no advice row for a failed run whose
  state was reset) and the v2 certificate-expiry alert. Lean 2,
  `SNAG-TEST-023`, drawn into slot 2; the owner picked 1, "It already
  bit". Record:
  `docs/conventions/leans/2026-12-13-third-work-after-the-freeze.md`.
- Not built here: the pick was this session's concern. The row under
  Session 519 in `tasks.md` holds the measurement owed first (the cost
  of a full read per weekly scan) and the done test.
- Left off the list: the Session 470 row (three readers of
  estate-manager's work folder), the Alfred updater window and the P4
  snags opened since November, none of which has bitten. Older open
  snags were not re-read this session; audit J's 18 wait on 2027-02-01.
- `tasks.md`: Session 517's row, ticked last session, removed.
- STATUS.md's deploy claim refreshed for the postflight: the daemon
  restarted at 14:49:38 on the timer's live update to `a62e2c5`.
- Estate messages: `8223d8b2` and `91fc535c` still open, for
  information, not logged.
- Session 502's section dropped to keep the handoff under 500 lines
  (git keeps it).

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

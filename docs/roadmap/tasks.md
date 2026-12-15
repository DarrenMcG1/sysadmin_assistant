# Tasks & Sessions

> **Quick Reference**: See [STATUS.md](STATUS.md) for overall project status
>
> **Related**: [snag_list.md](snag_list.md) | [ideas.md](ideas.md)
>
> **Last Updated**: 2026-12-15
>
> **Archive**: Sessions 344 and earlier are in [archive/completed_2026-10-19.md](archive/completed_2026-10-19.md).

---

## Session 534: the tenth pick after the freeze (2026-12-15)

The owner picked from three
(`docs/conventions/leans/2026-12-15-tenth-work-after-the-freeze.md`).

- [x] **Make the duplicate clean free what it promises
      (`SNAG-FILES-007` with `SNAG-FILES-009`).** On 2026-12-15
      `GET /api/files/actions` priced "Deduplicate 24347 groups of
      identical files" at 5,974.6 MB, while the plan Session 531 drove
      stopped at 201 operations under 0.1 GB, some inside Wine prefixes,
      and sends the copies to the Trash on `/`. The owner's reason:
      "Free more disk". Done when `plan_duplicate_cleanup` orders its
      operations by reclaimable size before the cap, skips Wine prefixes
      (`drive_c`) and game folders, and the action is priced as the
      Trash step (0 MB, the size in the detail, as `SNAG-FILES-008`
      did for downloads), each with a test red against the pre-fix
      code. Measure first which of the groups lie inside a Wine prefix
      or game folder. `sysadmin/files/**` is an enforced path, so the
      pull request waits on the owner's merge. Default meanwhile: the
      owner skips the duplicate clean, as Session 531's list says.
      - **Built by Session 535; the merge waits on the owner**: branch
        `session-535-duplicate-clean` (`eb83c5d` the plan, `9ee8a05` the
        price). All four new or changed tests failed against the pre-fix
        code. Dry run after: 200 operations, 154.1 MB, none under
        `drive_c` or `Games`. Tick this row after the merge, once the
        daemon runs it and `GET /api/files/actions` prices the
        duplicates item at 0 MB with the Trash step in its action. Found
        and left: `SNAG-FILES-010` (the Flutter toolchain is still
        planned) and `SNAG-FILES-011` (the scan counts groups the clean
        cannot reach).
      - **Done 2026-12-15 by Session 536**: the owner merged #82 as
        `ec36ac4` at 18:57:33 UTC; the timer's live update restarted the
        daemon onto it at 19:00:19, and the schema check read `match`.
        `GET /api/files/actions`, on the scan of 19:04:26, prices
        "Deduplicate 24354 groups" at 0 MB, its detail keeping the
        5.8 GB and the reach, and its action naming the Trash step;
        40,748.8 MB reclaimable in all.

---

## Session 525: the Alfred update window, built (2026-12-14)

The measurement Session 524's row asked for: the script still pauses
the same three timers; 23 of 24 pauses since 2026-12-05 were by-hand
`live-update` runs, among them the one incident (three criticals,
2026-12-12 15:24:47). The owner picked that Alfred deploy through the
unit (`docs/conventions/leans/2026-12-14-alfred-update-window-signal.md`);
asked as estate message `1900f73d-829e-43e5-bc88-bf541480e60b`.

- [ ] **When Alfred marks `1900f73d` done, read the first deploy
      through the unit.** Alfred closed it 2026-12-14 17:41 UTC only to
      log it (their `tasks.md` row 574, `3ff5185a`), not built. Trigger:
      the message's done note, or Alfred's `CLAUDE.md` naming
      `systemctl --user start alfred-live.service`.
      Then by-hand deploys are gone when the count of `Stopped` lines
      on `alfred-evaluate.timer` (`journalctl --user -u
      alfred-evaluate.timer`, less shutdowns) equals the count of
      `PAUSED   alfred-evaluate.timer` in the unit's journal, and a poll inside a pause reads
      `degraded` with reason "stopped while alfred-live.service runs"
      in `sysadmin.service_health` rather than a `critical` in
      `sysadmin.alerts`. Default meanwhile: a by-hand deploy behaves as
      before; the chance a poll lands in a pause is about 2 % a deploy
      (6 s of 300).

## Session 523: three more count columns cut before counting (2026-12-13)

- [ ] **`SNAG-FILES-005`**: `empty_dirs_count`, `similar_folders_count`
      and `stale_files_count` store the length of a cut list. A second
      concern found while building `SNAG-FILES-004`; not picked.

## Session 512: the Steam drop-in, corrected and checked (2026-12-13)

- [ ] **Read the journal on a later day, on or after 2026-12-20**:
      count lines since 2026-12-13 06:54:20 UTC with
      `SYSLOG_IDENTIFIER=pressure-vessel-wrap`, with
      `SYSLOG_IDENTIFIER=steam`, and with `-g glXGetMscRateOML`. 0 of
      each says the drop-in held across Steam's restarts, its updates
      and game sessions; the flood came on four of the eight days
      Session 511 measured, so one quiet morning does not show it. A
      count above 0 names the stream to read next. Two readings
      first, or a 0 means nothing: the journal's oldest entry, since
      the span counted starts there if it is later than 06:54:20, and
      systemd's `Started Steam` lines in that span, since Steam must
      have run. It feeds the 2027-01-12 question in the handoff's
      Scheduled action, which carries this row's date too.

## Session 496: the daemon moved to the live folder (2026-12-07)

Opened on estate message `40d9956f-73f3-49cf-a703-0fcd173f932f`; the
move itself is the question-23 row under Session 459.

- **A box test asking `:8500` about a branch's new behaviour fails
      at push until the merge**, because the daemon serves the live
      folder. Default: such a test lands with the merge that serves it,
      or is marked to skip until then. *Checkbox removed by Session 500
      (2026-12-08): the sweep is done and found none, so what is left is
      a standing rule. Population from `pytest -m box --collect-only`:
      123 tests in 14 files. Only two reach `:8500`, and only for
      `/health` and `/api/health`, which every commit serves:
      `check_all` in `sysadmin/ops_claims.py` (its test passes whether
      or not the daemon answers), and `snag_claims`' health probes. The
      rest go to `:8400` or call the handlers in-process. No branch is
      ahead: the live folder sits at `main`'s `d982968`, and every
      unmerged local and remote branch reads +0 under `git cherry`. Not
      swept: box tests that read rows the daemon wrote (stored unit
      sweeps, `agent_runs`, the journal), which fail the same way before
      a merge.*

## Session 468: self-restart-three merged and live (2026-11-26)

Opened on Session 467's Next action. The owner gave the merge in the
session ("merge"), because service control waits for his merge
(working-weeks rulings, question 2).

- [ ] **First live witness of a `restart-failed` critical.** None has
      been driven. A deliberate failure of an Alfred or estate unit
      would page the phone, so it waits for a real one.

## Session 465: the WAL lever re-measured; alfred-glance's mark logged (2026-11-26)

Opened on Session 464's Next action (the owner's WAL lever, under
Session 463).

- [ ] **Read the checkpoint lever's effect on the first day
      venture-assistant's suite runs at volume again** (their reflog
      shows the pushes). Compare `pg_stat_wal` full-page images per GB
      that day against the 2026-11-22 to 2026-11-23 rate, and count
      the `immediate force wait` checkpoints in those hours. Default
      meanwhile: the settings stay, and no session hunts for the day.


## Session 459: the owner's working-week rulings, logged and the self-restart built (2026-11-25)

Logged from estate message `de46c7a3-b008-4425-b3ef-4de64615945b`
(estate-manager, the owner's rulings of 2026-11-25 on his working-weeks
review). All of it falls under the freeze exception he named that day,
fitting the estate to the working week; work no ruling leads to is
still frozen.

- [ ] **Phone items 4, 5 and 6 wait on other work.** 4 (a scheduled
      session failed, hung or ran out of usage) and 6 (a pull request
      waits for his sign-off) wait for the estate's scheduled sessions and
      pull-request gate. 5 (the phone cannot reach home) cannot be sent
      over the link that failed, so it needs something outside the house.
      None is this repository's to start. Item 4 has its own task under
      Session 479, from the estate's routes for it, done by Session 484;
      5 and 6 still wait.
- [ ] **Scheduled sessions (question 5).** This repository is among the
      15. The design is estate-manager's open row.

## Session 438: STATUS.md's opening block re-measured (2026-11-04)

Opened on the handoff's Next action, Session 436's last open item.

- [ ] **A nudge row never rises to the estate's rung** (found, not
      worked; a known issue under the freeze). `Project kaggle next
      action idle` is `info` while `:8400/api/projects/attention` rates
      it `warning` at 16 days, because `refresh_alert` refuses a rise
      in place (`may_quieten_in_place`; `docs/design/alerts.md`). So
      the louder rung is never stored. Fix only if it bites.

---

## Session 430: the owner rules on 1.0 and the feature freeze (2026-10-30)

On estate message `256c64ad-041d-4a78-b136-b33e462bd62f` (estate-manager,
2026-10-30): put a 1.0 scope and a v2 date to the owner. Ruled the same
day; recorded in `CLAUDE.md`, "1.0, then a feature freeze until
2027-02-01". Docs only.

- [ ] **On 2027-02-01, the owner reads the v2 list** in `ideas.md` and
      opens v2 or extends the freeze.
      - **The same reading keeps or kills audit J's old items** (estate
        message `222889ad-8ade-4fb6-a697-0f16bbf35a31`, rulings J4 and
        J5, logged by Session 482). Not killed by age: the audit's
        readers found 17 of 18 sampled snags still live.
      - 18 snags open over 90 days: `SNAG-TEST-010`, `SNAG-LOG-016`,
        `SNAG-LOG-017`, `SNAG-LOG-018`, `SNAG-SYSD-008`,
        `SNAG-AGENT-012`, `SNAG-CFG-003`, `SNAG-LOG-012`,
        `SNAG-UNITS-006`, `SNAG-ESTATE-009`, `SNAG-SVC-002`,
        `SNAG-SYSD-007`, `SNAG-SVC-005`, `SNAG-TRAY-011`,
        `SNAG-UNITS-003`, `SNAG-ESTATE-006`, `SNAG-ESTATE-007`,
        `SNAG-ESTATE-012`.
      - 2 tasks open over 60 days, at the foot of this file: *When
        `UV_PYTHON` in `ci.yml` stops matching* and *Page-1 churn can
        re-notify a standing alert*.
      - 5 ideas, already in `ideas.md`'s inbox, which this reading
        takes: the `sysadmin*.service.d/` drop-in, the broker's
        persisted state, the absolute CPU backstop,
        `estate.provenance.checkout()`, and rebuilding the web UI inside
        Alfred's frontend.

---

## Session 376: no PostgreSQL service for CI, yet (2026-10-15)

Session 375's next action, from Session 368's open item. Roadmap and
handoff only; `ci.yml` unchanged.

- Chosen: no service. Rejected: service plus upgrade plus two `box`
  marks, because its only coverage the pre-push stage lacks is a
  fresh cluster, and the build test already starts from an empty
  database each push.
- **Reopen when** a push can come from anywhere other than this box
  (a second machine or committer), because then nothing guarantees
  the pre-push stage ran. The rehearsal found two tests that would
  then need the `box` mark: `test_logs_routes.py`
  `test_the_table_holds_rows_to_be_declared` and
  `test_arbitrated_stops_live.py`
  `test_the_deployed_path_has_annotated_at_least_one_row`.

---

## Session 286: the `box` marker, and three CI causes that were not the box (2026-09-28)

`SNAG-TEST-015`, second half. Tests, `pyproject.toml`,
`.github/workflows/ci.yml` and the roadmap files; no `sysadmin/` change,
no restart owed.

- [ ] **When `UV_PYTHON` in `ci.yml` stops matching the box's
      interpreter, move it.** The coverage-arc tests are sensitive to the
      CPython patch release; `uv run --no-sync python -V` on the box is the
      value.

## Backlog

**Carried-forward follow-ups** — small items noted by the sessions that
deferred them. Hoisted here 2026-08-05 when Sessions 10–23 were archived,
so nothing was buried with them.

Notifications (from SNAG-CFG-001, 2026-08-11):
- **The tray re-announces the open alert set on every start**, because
      `NotificationPolicy`'s fingerprint state is in-memory. Now that
      `sysadmin-tray.service` starts at login this happens every login.
      Measured 2026-08-11 against the live set — six distinct
      fingerprints fold into **one** coalesced summary and the next poll
      is silent, so it is currently a feature ("here is what is
      outstanding") rather than noise. It stops being one if the distinct
      count ever drops below `coalesce_threshold` while the volume stays
      high. No action while the numbers hold; recorded so the next
      "why did it just announce everything?" is a lookup, not an
      investigation
      *(Checkbox removed by Session 266, 2026-09-27; the bullet stays because it is a standing note, not work owed. The item says "no action while the numbers hold": expected behaviour, recorded. The tray's policy state is still in memory.)*
- [ ] **Page-1 churn can re-notify a standing alert.** The tray fetches
      the newest 50 unresolved alerts; with 547,814 of them, a burst of
      new rows pushes an older title off the page, `_close_inactive`
      closes its episode, and the title notifies again as a *new* episode
      when it reappears. Harmless at the current rate (one alert in 90
      minutes) and unbounded when the log aggregator is noisy — which
      makes it a second consequence of SNAG-AGENT-002 rather than a tray
      defect. A fix belongs on the volume, not on `limit=50`
      *(Read 2026-09-14 by Session 235 and **left open**, which is the reading this item most needed. Its own remedy — *"a fix belongs on the volume"* — landed as `SNAG-AGENT-005` on 2026-08-12 and did **not** remove the mechanism: replaying `created_at`/`resolved_at` as a running open-row count, the table held **95** unresolved rows at once on 2026-08-13, peaking the day **after** that fix and staying over the 50-row page for 2 h 41 m. It has been clear since — max **34** between 08-14 and 08-29, **19** in the last seven days — but clear is a property of today's fault load, not of the code: `GET /api/sysadmin/alerts` still defaults to `limit=50` newest-first (`sysadmin/monitor/routers/sysadmin.py:288`) and `_close_inactive` still resets a fingerprint absent from a poll (`sysadmin_tray/notifications.py:913`). Naming a closed entry was not proof this was done.)*
      *(Re-read by Session 266, 2026-09-27, and left open: re-read by Session 235 on 2026-09-14 and still unchanged: `limit=50` on the route and `_close_inactive` in the tray's notifications module.)*

Tray / UI:
- Wire Session 18's file-action endpoints (`/api/files/organise`,
  `clean/duplicates`, `clean/downloads`) into Session 19's Files tab — the
  tab is deliberately read-only because the endpoints landed in a parallel
  session. Each view already holds its parsed rows, so the work is
  per-row/selection buttons plus a confirmation dialog reusing
  `quick_wins.clean_confirmation_text`'s pattern. Remove the
  "display-only until the file-action endpoints land" note at the same time
- Tray consumes Session 17's SSE stream (`GET /api/sysadmin/events`)
  instead of polling `/health`. Note from the live run: the log aggregator
  currently raises one alert *per* error line (SNAG-AGENT-002, fixed by
  Session 27), so a poll can emit dozens of `alert.raised` events — the
  consumer must coalesce. Once this lands, a file-organiser `agent.run`
  event should refresh the Files tab instead of the user pressing Rescan
- Projects tab could show the branch-prune dry-run manifest behind a
  confirmation dialog (name the branches, state the count, say what is
  recoverable via `git branch <name> <sha>`). Contract is already shared,
  so this is presentation only
- Visual sanity-check of the Files tab and trend charts on a real Plasma
  session — built and screenshotted headless only

Backend:
- `response_model=` on the `/api/files/*` GET routes (contracts exist and
  are parse-side enforced; the routes aren't annotated yet)
- `git remote prune origin` for gone-upstream remote-tracking refs — read
  but never deleted by Session 20; a separate, safer action
- A repo-wide "branch report" GET (no auth, no mutation) so the score can
  explain *which* branches cost it points, not just the count already in
  `findings.stale_branches`
- Config loader could warn when a managed project's `path` doesn't exist —
  would have caught SNAG-CONF-001 immediately (also in ideas.md and
  snag_list.md)

Config / ops:
- Set a real `api.auth_token` in the local config.yaml — auth ships
  disabled because config.yaml is committed. *Superseded by
  `SNAG-API-005` (2026-10-10): this repository is public now, so a token
  in that file is a published token. The entry describes two routes that
  do not need one.* *Done another way 2026-10-20 (Session 391): the token is the
  `api-token` systemd credential, never in config.yaml.*
- PA-auto's 224 branches will take 12 confirmed calls at the current
  `max_deletions: 20`; raising it for a one-off sweep is a config change,
  deliberately not a request parameter

---

## Maintenance

_Not numbered sessions — config/upkeep work that doesn't warrant one.
Completed maintenance is in the archive._


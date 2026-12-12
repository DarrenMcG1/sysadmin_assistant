# Tasks & Sessions

> **Quick Reference**: See [STATUS.md](STATUS.md) for overall project status
>
> **Related**: [snag_list.md](snag_list.md) | [ideas.md](ideas.md)
>
> **Last Updated**: 2026-12-12
>
> **Archive**: Sessions 344 and earlier are in [archive/completed_2026-10-19.md](archive/completed_2026-10-19.md).

---

## Session 508: two concerns found while accounting for `llama-server degraded` (2026-12-12)

- [ ] **Find why this repository's scheduled session cannot build its
      clone, and account for its `critical` row.** `Scheduled session
      failed: sysadmin-assistant (b8446709)` opened at 11:55 UTC on
      2026-12-12: the run ended at 11:30:21 when `uv sync --all-extras
      --frozen` exited 2, `Distribution not found at:
      file:///home/gaddi/.local/share/.local/share/estate-manager-live/lib`.
      `pyproject.toml` names estate-lib as
      `../../.local/share/estate-manager-live/lib`, which resolves only
      from a folder two levels under the home folder, and a scheduled run's
      clone sits elsewhere. The block names 3 rows and 4 are open, so
      the preflight's alerts and open-titles checks read `no`. Second
      concern, found by Session 508's ops-claims run; not worked.
      Default meanwhile: scheduled sessions here fail at the build.
      Estate message `2b4bba67-2410-4041-886a-005dbb93855d`, from
      estate-manager, reports the same failure: the clone sits at
      `~/.local/share/estate-sessions/sysadmin_assistant` (a second run
      one level deeper), `uv.lock` records the same relative path, and
      this is 1 of 14 scheduled repositories with it; Alfred names the
      library by its absolute path and sets up in a clone. The estate
      will not mend it from its side, and the fix has to keep CI working:
      `ci.yml` links the same relative layout without `sudo`. The next
      housekeeping run here starts no earlier than 2026-12-19 11:30.
- [ ] **Estate message `9e11dc47-4bcd-44f0-ad6d-de086b96d84a`, from
      alfred-glance: `/` was full at 11:05 UTC on 2026-12-12.** Its
      scheduled run's Gradle tests failed on `No space left on device`,
      with 1 MB available; it removed its own 622 MB of build output and
      looked no further. This repository saw it: `/` went from 86.4 % at
      04:34 to 95.8 % by 05:24, held there, reached 99.7 % (4.9 GB free)
      by 10:49, then fell to 85.6 % (222 GB free) by 11:39, far more than
      622 MB. `Critical disk usage on /` was open from 05:04:48 to
      11:09:51. What filled `/` and what freed it are not measured. The
      2026-11-09 warning row closed when the critical opened, and the
      warning now open dates from 11:29:47, so the Alerts paragraph's
      "opened at 12:34 UTC on 2026-11-09" is no longer true. Logged by
      Session 508; not worked. Default meanwhile: clearing the disk
      stays the owner's choice.

## Session 507: two concerns found while finding the short journal (2026-12-11)

- [ ] **Owner: rule on stopping Steam's overnight journal flood.**
      Steam's web helper logs `eglGetMscRateANGLE: glXGetMscRateOML
      failed` about 600,000 times an hour on some nights (13.4 M lines,
      2026-12-04 to 2026-12-11; STATUS.md, Session 507), and each such
      day takes about a third of journald's 8G cap, so `Short journal
      window` reopens. `LogFilterPatterns=` cannot help: `systemd.exec(5)`
      says it works only in system services. Options to check before
      choosing: leave it and accept the shorter window; a user drop-in
      for `app-steam@.service` that quietens its standard error, if
      systemd applies a template drop-in to KDE's transient
      `app-steam@<id>.service`; or a Steam launch option that stops the
      web helper logging. This repository does not write Steam's or the
      session's unit config. Default meanwhile: the flood continues and
      the window row opens and closes on its own.
- [x] **Account for `llama-server degraded` in STATUS.md's Alerts
      paragraph.** Opened at `warning` at 21:44 UTC on 2026-12-11: 1.8 GiB
      of `alfred-inference.service`'s VRAM evicted to GTT, the third such
      row since 2026-11-28. The block names 3 rows and 4 are open, so the
      preflight's alerts and open-titles checks read `no`. Second
      concern, found by Session 507's ops-claims run; not worked.
      Default meanwhile: the preflight names it each sitting.
      *Done by Session 508 (2026-12-12): all 10 eviction rows since
      `game_spans` began on 2026-11-12 opened while Deadlock was
      running, and the row closes on its own; a paragraph in the Alerts
      block says so.*

## Session 483: a second concern, found by the postflight (2026-12-06)

- [ ] **The day the owner enables `estate-manager-sessions.timer`,
      watch it.** *Enabled 2026-12-06, active from 16:33:08 GMT; Session
      484 deleted the pair and took the name out of the test (`28bc674`),
      and the entry read `ok` at 17:07:41. What is left is the last limb:
      a failed instance's reading. One more case for it: a run whose
      unit systemd will not start ends its row `failed` and exits the
      launcher 1 (ADR-0264 §9), so the timer's critical and item 4's
      row can page twice for one fault; quieten one of them then.*
      *Session 497 answered the sweep and checks limb on run `077085a1`.
      No sweep ran while its failed instance was loaded: 17:31 UTC on
      2026-12-06, the box down at 22:20, the next at 07:55 after the
      reboot. But `discover_units` in `sysadmin/units/scan.py` reads unit
      files and excludes templates, so an instance can never be listed,
      and every stored sweep names only `estate-manager-session@.service`.
      No check raised on the instance either: `a0a47ffa` was the fault's
      only row. Left: only the double-page case above. Trigger now: a
      run's launcher exits 1 and both the timer's critical and an item-4
      row open for it.* Trigger: `systemctl --user is-enabled
      estate-manager-sessions.timer` answers `enabled`, or the box test
      `test_no_silenced_timer_is_enabled_on_this_box` goes red at push
      (it speaks only at a non-Markdown push, so the launcher is
      unwatched from the enable until then). Delete the entry's
      `monitor:`/`reason:` pair in `services.yaml`; take its name out of
      `test_the_population_is_the_two_disabled_timers`, which goes red
      the same day; and once a first failed
      `estate-manager-session@<row id>.service` instance exists, read
      how the unit sweep and the checks see it, and quieten it rather
      than raise it (the run's outcome is its row, phone item 4's).

---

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

## Session 479: the estate's scheduled sessions, logged to declare and judge (2026-12-03)

Logged from estate message `80739669-ead5-4491-b765-18bfb3cf4704`
(estate-manager, 2026-12-03), their ADR-0264 §8.4 and §9: scheduled
sessions run as three user units from the live folder
(`~/.local/share/estate-manager-live/service`), no port. Built on their
branch `session-units`, which lands after six stacked branches; the
units reach `~/.config/systemd/user/` at the live folder's next update
after that push. At this session's start none was on the box and
`GET :8400/api/estate/sessions/runs` answered 404.

- [ ] **Second concern, found by the push checks: the box half is red
      on `estate-manager-scan-check-timer`'s JSON witness.** Every run
      of `estate-manager-scan-check.service` since 20:00:45 GMT fails in
      Alembic, `Can't locate revision identified by '0020'`: the live
      folder's code lacks a migration the database is at, which exists
      on estate-manager's session branches only. This repository's
      critical opened at 20:00:45 (alert `49e35714`). The fix is
      theirs, filed as estate message
      `669dab03-3d02-42b9-91b1-7b4b8eb8dda1`; the test's misleading
      wording is `SNAG-TEST-024`. Trigger: their close note, then
      `uv run pytest -m box tests/test_services_registry.py -k
      scan-check` should pass. Default meanwhile: the test is left red,
      because the run it witnesses really fails.

## Session 470: estate_service installed from the live folder (2026-11-27)

Opened on estate message `e2d363cf-7e9c-4b87-9ecd-dacd62847d95`
(estate-manager, 2026-11-26), which answered Session 469's open task:
the live folder's service tree is safe to install from. Code in `501d2d7`.

- [ ] **Three readers still name estate-manager's work folder by path**,
      so "one commit" holds for imports only: `ESTATE_SERVICE` and
      `ESTATE_PYTHON` in `sysadmin/snag_claims.py` (claims re-measured
      with their interpreter), `ESTATE_AUDIT_CONFIG` and
      `ESTATE_AUDIT_YAML` in `tests/test_unit_ports.py`, and
      `ESTATE_TREE` in `tests/test_estate_port_join_live.py`. The work
      folder was 2 commits ahead of origin/main on 2026-11-27. Default
      meanwhile: they stay, because repointing them is a second change
      the message did not ask for, and the freeze builds a known issue
      only when it bites. The live folder does hold a `service/.venv`,
      so `ESTATE_PYTHON` has a target there.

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


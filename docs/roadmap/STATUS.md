# Project Status Dashboard
**Last Updated**: 2026-12-27

> **The box as it stands.** This block holds only the claims
> `scripts/check-ops-claims.sh` re-measures at every preflight, one
> paragraph each. When a claim changes, rewrite its sentence here rather
> than adding a dated paragraph above it. The dated announcements that
> stood here until 2026-10-19 are in
> [archive/status_opening_block_2026-10-19.md](archive/status_opening_block_2026-10-19.md).
>
> **Deploy.** The daemon restarted at **2026-12-27 11:15:11**
> <!--check:deploy--> <!--check:daemon_start--> **from the live folder**,
> `~/.local/share/sysadmin-assistant-live`, detached at `origin/main`.
> That start was a deploy, the live update to `e4ca7c9` (pull request
> #130), which excuses a service its updater is restarting. The units have named the live folder since the owner
> installed them on 2026-12-07 (question 23's ruling,
> estate message `40d9956f-73f3-49cf-a703-0fcd173f932f`), and the timer
> moves it to `origin/main` every 15 minutes. A branch checked out in
> the work folder is not live at a restart: since Session 498 the
> deploy check sweeps the folder the unit names, and names a newer
> work-folder module whose bytes the live folder lacks as waiting on the
> merge. `/health` answers
> **200** <!--check:health-->, and the live schema is at the packaged
> head <!--check:schema-->.
>
> **Alerts.** `alerts` holds **7** unresolved rows <!--check:alerts-->,
> not counting the two flapping titles below:
> `estate-manager-audit-timer critical` at `critical`;
> `Estate audit checks errored`, `llama-server degraded`,
> `Project automation-side-income next action idle` and
> `Project terrible next action idle` at `warning`;
> `Project sierra-python next action idle` and
> `Project venture-assistant next action idle` at `info` <!--check:open_titles-->.
>
> The first two are one fault, estate-manager's to fix: its daily audit
> exited 1 at 05:04 UTC on 2026-12-25 because its `vram` check gave up
> on `venture-chat-large.service`'s journal after 20 s. The other 14
> checks completed.
>
> `Scheduled session failed: sysadmin-assistant (b8446709)`, at
> `critical`, closed on its own at 10:00 UTC on 2026-12-13. It opened at 11:55 UTC on 2026-12-12 for the estate's
> scheduled run of this repository, which failed at its first setup
> step, `uv sync --all-extras --frozen`, at 11:30 UTC. `pyproject.toml`
> named estate-lib by a path relative to the work folder, which does not
> resolve from the run's clone four levels under the home folder.
> Session 509 made the path absolute (`6732972`), and the same sync
> passed in a fresh clone. The row closed 22 hours after the run
> ended, as `judge_session_runs` keeps it. The
> next scheduled run here, no earlier than 11:30 on 2026-12-19, is the
> first real test of the fix.
>
> `Unusual disk / usage` opened at 14:17 UTC on 2026-12-24 because `/`
> had dropped: 75.9 % against a seven-day mean of 84.1 %. What freed the
> space was not measured. `High disk usage on /` had closed at 12:27 UTC
> that day; it opened at 11:29:47 UTC on 2026-12-12, with `/`
> at 85.6 %, after `/` filled that morning (below). The one before it
> opened at 12:34 UTC on 2026-11-09 with `/` at 80.1 %, against a
> warning line of 80 %. A World of Warcraft install under
> `~/Games/battlenet` wrote about 75 GB between 16:24 on 2026-11-04 and
> 02:54 the next morning, taking `/` from 76 % to 81 %. The row has
> opened three times from 2026-11-05 and closed twice, and it stayed
> open from 2026-11-09 to 05:04 UTC on 2026-12-12, when the critical
> row replaced it, because `/` kept climbing, from
> 79.9 % that day to 87.0 % on 2026-11-26. Session 463 measured what
> fills it: pgBackRest's WAL archive in `/var/lib/pgbackrest`. That
> directory is unreadable to this user, so the figure is inferred: `du`
> sees 76 GiB less than `df`. PostgreSQL wrote about 177 GB of WAL from
> 02:02 on 2026-11-22 to 07:50 on 2026-11-26, nearly all of it
> full-page images. The cluster's lifetime update counter puts 422 M
> row updates in the `venture` database, against under 5 M in any
> other. The archive is cut back each Sunday at about 02:03, when a new
> full backup expires the set from a fortnight before: −37.7 GiB on
> 2026-11-22. A Stable Diffusion install of 25 GiB on 2026-11-23 is the
> one-off step. So the line is a sawtooth, and the straight-line date
> of 2026-12-02 was wrong. `/` peaked at 87.7 % at 22:13 UTC on
> 2026-11-28 (88.4 % was predicted) and fell to 84.3 % when Sunday's
> full backup expired 2026-11-15's set at 02:05:45 UTC on 2026-11-29.
> Session 463 predicted a peak near 85 % before Sunday 2026-12-06, from
> about 1.9 GiB a day of growth. The measured peak was 87.0 %, at
> 16:45 UTC on 2026-12-05: `/` grew about 7 GB a day from 84.2 % on
> 2026-11-29, and what filled it was not measured. Sunday's full backup
> took it to 84.4 % between 02:00 and 02:10 UTC on 2026-12-06, and it
> read 84.9 % at 11:34 UTC on 2026-12-07.
>
> **`/` filled twice on 2026-12-12, both times by Steam** (Session 510,
> Steam's `logs/content_log.txt` read against `resource_snapshots`,
> whose `used_gb` is GiB). At 04:52:58 UTC Steam's scheduled update of
> Baldur's Gate 3, unplayed since May 2025, found the game's files
> missing and downloaded all of it again: 155,606,497,931 bytes staged,
> exactly the 144.9 GiB `/` gained by 05:14, from 86.4 % to 95.8 %. At
> 10:35:46 an update of Path of Exile 2 staged a whole 135 GB copy
> beside the 144 GiB install (Steam's *Single File Mode*). `/` read
> 100.0 %, 0.5 GiB free, from 10:54 to 11:04, Steam's writes failed with
> `errno 28` (no space left) from 10:50:41, and alfred-glance's Gradle
> run failed on the same full disk at 11:05. Between 11:04:47 and
> 11:09:47 `/` lost 155.2 GiB. The Baldur's Gate 3 folder is gone,
> `steamapps/common` last changed at 11:07:57, the game's Steam manifest
> was left as it was (so Steam did not uninstall it), and the Trash
> holds nothing of it. Filelight, KDE's disk-usage map, was open from
> 11:07:45 to 11:10:25. So the owner deleted the folder by hand, most
> likely from Filelight: inferred, not measured. About 10 GiB of that
> drop is not accounted for; Steam re-requested 11,789 MB of Path of
> Exile 2's partial download when it resumed at 11:08:56, which may be
> part of it. Path of Exile 2's commit at 11:26:50 deleted the old copy:
> −84.4 GiB by 11:29, to 85.6 %.
>
> **The morning's first fill was armed four times over, until the owner
> uninstalled them.** Four Steam
> manifests still read installed (`StateFlags 4`) for folders that are
> gone or empty: Baldur's Gate 3 (144.9 GiB), Oblivion Remastered
> (119.2), Total War: Warhammer III (84.3) and Armored Core VI (60.5),
> 408.9 GiB against about 220 GiB free. A patch to any of them made
> Steam download the whole game again, as at 04:52. The owner
> uninstalled all four in Steam the same evening, which removed the
> manifests; a sweep of every manifest against its folder then found
> none missing or empty, with 231 GiB free.
> Clearing the disk is the owner's choice, not this repository's.
>
> **The idle-nudge rows are counted, no longer set aside.** One row
> stood for all of them until 2026-12-24: `Estate project next actions idle`, opened at
> 17:47 UTC on 2026-12-16 by the judge run that closed the five
> per-project rows. The judge writes one row in place of the separate
> ones once more than five projects are idle, and on 2026-12-22 it named
> seven: terrible (25 days), ImbaBots (23), automation-side-income,
> gaming-rl and portfolio (15 each), go-to-market and venture-assistant
> (9 each). At five or fewer the per-project rows come back, as they did at
> 23:46 UTC on 2026-12-24, five of them.
> Until 2026-11-13 this block set the `Project … next action
> idle` family aside, but two of its members had reached `warning`,
> which asks for action, so Session 448
> withdrew the set-aside and named the rows. Moving each repository's
> next action is that repository's work, not this one's. These rows
> turn over most mornings, so the count and names above will drift, and
> the preflight reports each drift.
>
> **A boot opens a row that closes on its own.** `venture-pipeline
> degraded` followed 5 of 12 boots up to 2026-12-08, and the 20:44 boot
> on 2026-12-10, where it opened at 20:59 UTC and closed at 21:55:
> venture-assistant's dedupe heartbeat goes stale while the box is off.
> The two other boot rows stopped at that boot, their owners' fixes
> in place: `alfred-backend.service` waited 6 s for PostgreSQL before
> its migration, and dotfiles' live updater met the same DNS failure,
> retried and finished, so neither `Log error: alfred-backend.service`
> nor `dotfiles-live-timer critical` opened.
>
> **Deadlock opens a row that closes on its own.** `llama-server
> degraded` reads `warning` when part of `alfred-inference.service`'s
> VRAM has been evicted to GTT, system memory the card reaches over
> PCIe, so the server still answers. It has opened 25 times since
> 2026-09-30. The latest opened at 20:32 UTC on 2026-12-21 and was still
> open at 20:04 on 2026-12-22, with 1.0 GiB evicted. `game_spans` has
> recorded games since 2026-11-12, and 14 of the 16 rows opened since
> then opened while Deadlock was running, 0.3 to 2.4 GiB evicted each
> time. The latest opened two minutes after Deadlock closed, but its
> first evicted reading, at 20:22, came while the game ran. The other,
> at 01:09 on 2026-11-23, had another cause: a GPU context created before
> a reset.
> Whether inference should give way to a game is the owner's choice,
> not this repository's.
>
> **Two titles flap and are set aside from that count.** `High VRAM
> usage on AMD Radeon RX 7900 XTX` is declared flapping
> <!--check:flapping-->. `Unusual CPU usage` is declared flapping
> <!--check:flapping-->. The preflight prints each one's episode count
> and duty cycle, because a marker names a check and never a value. The
> `flapping` check withdraws the exemption if a declared title stays
> open for half its 7-day window.
>
> **One prediction is timed.** On 2026-12-21, 12 log instants across 3
> sources were each shared by two records with different raw lines,
> ingested on two days, 2026-12-03 and 2026-12-07; the 9 measured on
> 2026-11-25 had all cleared. The newest pair was ingested at 11:43 UTC
> on 2026-12-07. Retention removes it at 03:00 on 2027-01-07, after
> which
> `test_a_shared_instant_is_two_records_and_not_one_stored_twice` skips
> only if no new shared instant has arrived.
> <!--check:expires 2027-01-07T03:00+00:00 the 12 shared instants measured on 2026-12-21 clear at retention-->
>
> The Alembic head, the route, table and test counts are claimed in the
> Quick Status table below, each beside its own marker.

## Quick Status

| Area | Status | Notes |
|------|--------|-------|
| Backend | 🟢 Complete | FastAPI + 5 agents + scheduler + DB |
| API | 🟢 Complete | <!--check:routes-->**52 routes** *(re-counted 2026-11-11 after Session 444 removed `POST /api/files/clean/stale-caches`: 53 → 52. Re-counted 2026-10-15 after Session 371 served `GET /api/games/spans`: 52 → 53. Re-counted 2026-09-27 after Session 268 served `GET /api/health` beside `/health`: 51 → 52. Re-counted live 2026-08-25 after Session 79 added `GET /api/sysadmin/review` and `POST /api/sysadmin/review/generate`: 49 → 51. Session 78 took 48 → 49 with `GET /api/services/actions`. Previously 46 → 48 on 2026-08-24 after Session 75, the two `410 Gone` tombstones for `/api/logs/summary` and `/summary/history`. They are `include_in_schema=False`, so `/docs` lists 46 — `measure_routes()` counts `APIRoute` objects rather than schema entries, which is the honest figure and the one that moves when a route is declared)* across 8 routers plus 2 defined in `create_app` (`scan-all` and `reload`, which need `app.state`); bearer-token auth on mutating endpoints (GETs open). *Counted live 2026-08-17 off `create_app()`; 44 before Session 27 added `GET /api/logs/trends` and `GET /api/logs/actions`* |
| Database | 🟢 Complete | <!--check:tables-->**15 tables** in sysadmin schema (16 counting `alembic_version`; re-counted live 2026-10-15), Alembic migrations (head **021**<!--check:migration_head-->, applied 2026-10-15 — drops `idx_alerts_open_by_agent`, which 019's unique index made redundant. *020 the same day* — `game_spans` and `game_focus` for ADR-0016, with `game_spans`' `retention_config` row. *019 on 2026-10-13* — the partial unique index on open `(agent, title)` and the two flag/timestamp CHECKs on `alerts`; see `SNAG-DB-007`. *018 on 2026-08-28* — `desktop_notifications`, the understudy's spoken set made durable so a 24-hour reminder is reachable by a daemon whose median life is 1.77 h, with its `retention_config` row in the same migration; see `SNAG-TRAY-008`. *017 on 2026-08-27*, applied 2026-08-27 and dropped by 021 — `idx_alerts_open_by_agent`, the partial index that bounds an agent's open-alert read by its *own* rows rather than by the whole open set; measured worthless on its own and decisive beside `unresolved()`, see `SNAG-AGENT-007`. *016 on 2026-08-25*, applied 2026-08-25 — `health_reviews`, the weekly system health review's own table, with its `retention_config` row in the same migration because the two halves fail in opposite directions. *015 the same day added `reliability_scores.skipped_checks`.*) *014 on 2026-08-24 dropped the three frozen tables.* *Was 14. `project_snapshots`, `project_reviews` and `log_summaries` had no writer since ADR-0005 or Session 69 and are gone with their retention rows, their `TABLE_TIMESTAMP_MAP` entries and the `LogSummary` model. `FROZEN_TABLES` is now empty and deliberately kept — an entry there is a blindfold over the drift guard, so emptying it is what proves the drop rather than a new test* |
| Agents | 🟢 Complete | SysAdmin, File Organiser, Log Aggregator, Service Discovery, **Estate Judge** (2026-08-13). Project Organiser left for the estate's 8400 service on 2026-08-13 and stays in `AGENT_NAMES` only because the constraint is add-only |
| GPU Monitoring | 🟢 Complete | AMD via rocm-smi + sysfs fallback, temp/VRAM alerts |
| Observability | 🟢 Complete | Structured JSON logging + request access logs. *`SNAG-LOG-004` found and fixed 2026-08-17: `read_journal` passed no `-a`, so every record over ~4096 bytes returned `MESSAGE: null` and the aggregator crashed on it — armed by the priority fix below, 0 errors and 146 clean runs away from a permanent blackout. `SNAG-LOG-003` closed the same sitting: `services.yaml` now carries a per-source `format: json` declaration and titles read `Log error: sysadmin-service — scheduler_job_error` rather than 252 characters of JSON.* *`SNAG-AGENT-008` closed 2026-08-17: uvicorn's duplicate access logger silenced (volume half), and every JSON line now carries a `<N>` syslog level prefix with `uvicorn.error` rerouted through the same formatter (priority half). **Live since the 14:10:58 restart** — verified, `log_entries` holds 10 `warning` rows for `sysadmin.service` where it held 0 across nine nights* *`SNAG-LOG-005` fixed 2026-08-17: making the daemon visible to itself gave one fault two speakers, so `COVERED_SIGNATURES` quietens `(sysadmin.service, agent_run_failed)` to `info` with `details['covered_by']` naming `failures.py`, which owns agent-run health and waits for two consecutive failures. Keyed on the producers' own constants; measured at 249 error incidents, of which 34 have no owning family and stay loud.* |
| KDE Tray App | 🟢 Phase 3 Complete | Tray icon + service grid + D-Bus notifications + native dashboard + DND mode + service actions (popup retired 2026-07-24) |
| PA Integration | ⚪ Dormant | Code + tests intact, `personal_assistant.enabled: false` — PA retired 2026-07-24, Alfred has no inbox to POST to |
| Testing | 🟢 **5015 collected** | <!--check:tests-->**5015 backend + tray** *(5004 until 2026-12-27, when Session 565 added 11 in `tests/test_blinded_half_live.py` for the push's parallel parts; 5003 until 2026-12-27, when Session 564 added 1 in `tests/test_snag_claims.py` for `SNAG-TEST-028`'s split file; 4985 until 2026-12-27, when Session 563 added 18 in `tests/test_sysadmin_agent.py` for `SNAG-SVC-011`'s rebuild window; 4980 until 2026-12-26, when Session 561 added 5 in `tests/test_sysadmin_agent.py` for `SNAG-SVC-010`'s launcher exit; 4977 until 2026-12-25, when Session 559 added 3 in `tests/test_ops_claims.py` for `SNAG-SYSD-013`'s merged module; 4971 until 2026-12-25, when Session 558 added 4 in `tests/test_settings_path_agreement.py` and 2 in `tests/test_estate_judge_agent.py` for `SNAG-CFG-009`'s re-link; 4962 until 2026-12-25, when Session 557 added 9 in `tests/test_services_registry.py` for `SNAG-TEST-024`'s failed run; 4952 until 2026-12-25, when Session 556 added 10 in `tests/test_unread_jobs.py` for the monitor's warning about itself; 4947 until 2026-12-25, when Session 555 added 5 in `tests/test_file_organiser.py` for `SNAG-FILES-005`'s three uncut counts; 4943 until 2026-12-25, when Session 554 added 3 in `tests/test_config_defaults.py` and 1 in `tests/test_blinded_half_live.py` for PostgreSQL by its socket; 4939 until 2026-12-25, when Session 553 added 2 in `tests/test_services_wiring.py` and 2 in `tests/test_service_recommendations.py` for `SNAG-SVC-009`'s reset run; 4932 until 2026-12-25, when Session 552 added 7 in `tests/test_blinded_half_live.py` for `SNAG-TEST-023`'s refusal of a skip the hidden box caused; 4928 until 2026-12-24, when Session 546 added 4 in `tests/test_gpu_lease.py` for `SNAG-TEST-027`'s guard on the real arbiter; 4926 until 2026-12-16, when Session 540 added 1 case in `tests/test_file_actions.py` for `SNAG-FILES-010`'s Flutter toolchain and 1 in `tests/test_file_recommendations.py` for `SNAG-FILES-012`'s item at zero; 4920 until 2026-12-15, when Session 538 added 4 in `tests/test_file_organiser.py` and 2 in `tests/test_file_recommendations.py` for `SNAG-FILES-011`'s reachable duplicate count; 4914 until earlier that day, when Session 535 added 6 for the duplicate clean, `SNAG-FILES-007` and `-009`, unrecorded until Session 538; 4912 until 2026-12-15, when Session 531 added 1 in `tests/test_file_recommendations.py` and 1 in `tests/test_disk_review.py` for the disk risk title and digest sentence; 4903 until 2026-12-14, when Session 530 added 9 in `tests/test_sysadmin_agent.py` for the session launcher's double page; 4902 until 2026-12-14, when Session 528 added 1 in `tests/test_snag_claims.py` for the audit probe against the live folder; 4891 until 2026-12-14, when Session 525 added 11 in `tests/test_sysadmin_agent.py` for the Alfred update window; 4887 until 2026-12-13, when Session 523 added 4 in `tests/test_file_organiser.py` for `SNAG-FILES-004`'s untruncated group count; 4882 until 2026-12-13, when Session 520 added 5 in `tests/test_file_organiser.py` for `SNAG-FILES-003`'s true copies; 4867 until 2026-12-13, when Session 517 added 15 in `tests/test_journal_horizon.py` for `SNAG-LOG-023`'s flood family and the lenient decode it needed; 4852 until 2026-12-10, when Session 502 added 15 in `tests/test_ops_claims.py` for the schema claim's live folder; 4843 until 2026-12-08, when Session 498 added 9 in `tests/test_ops_claims.py` for the deploy check's live folder; 4838 until 2026-12-07, when Session 497 added 5 in `tests/test_live_update.py` for the tray's move to the live folder; 4837 until earlier that day, when it added 1 for `SNAG-SYSD-012`; 4828 until earlier that day, when Session 496 added 9 in `tests/test_live_update.py` for the daemon's live folder; 4822 until earlier that day, when Session 491 added 6 in `tests/test_services_wiring.py` for `SNAG-SYSD-011`; 4763 until 2026-12-06, when Session 484 added 59 for phone item 4: 53 in `tests/test_session_runs_judge.py`, 18 of them for the 22-hour window, 4 in `tests/test_estate_judge_agent.py` and 2 in `tests/test_mqtt_alerts.py`; 4758 until 2026-12-06, when Session 483 added four in `tests/test_services_registry.py` for a silenced timer once enabled, and found the cell one behind already: 4759 collected before them; 4772 until 2026-11-26, when Session 468 merged `self-restart-three` (`eb1dec5`), which retired the `SNAG-AGENT-013` check's tests and added its own; 4763 until earlier the same day, when Session 466 added nine in `tests/test_mqtt_alerts.py` for the bus payload's `kind`; 4765 until 2026-11-13, when Session 448 retired the two live tests that pinned the idle-nudge family's set-aside with the set-aside; 4764 until 2026-11-13, when Session 447 added one for finding H4; 4763 until 2026-11-12, when Session 446 added one for finding H3; 4758 until 2026-11-12, when Session 445 added five for finding H2; 4779 until 2026-11-11, when Session 444 retired the stale-cache clean's tests with the route and added three; collected, not passed, and the word is chosen: `pytest --collect-only` counts a skip and a green run does not, so the two figures are free to part — equal at 3892 today with nothing skipped, and recorded at 3318 passed against 3319 collected on an earlier sitting. **Green has an owner and it is not this cell**: `check-vacuous-guards.sh` runs the whole suite at the close and `claude-postflight.sh` raises an issue when it comes back red (`SNAG-TEST-012`), so a second assertion of it here would be the second-owner defect — and it would cost 81.6 s at preflight, which runs no suite at all, against 1.9 s for the count. 4774 + 5 on 2026-10-26, Session 424: **3** in `tests/test_critical_signatures.py` and **2** in `tests/test_log_incident_fold.py`, a failed GPU recovery opening `critical` beside the reset. 4744 + 30 on 2026-10-23, Session 415: **30** in `tests/test_journal_horizon.py`, the journal's window and core-dump loops. 4730 + 14 on 2026-10-23, Session 412: **14** in `tests/test_ops_claims.py`, a rotating title family set aside from both alert claims and judged by severity. 4729 + 1 on 2026-10-22, Session 407: **1** in `tests/test_snag_claims.py`, a hyphenated alert title in both drives is not a quotation. 4727 + 2 on 2026-10-22, Session 406: **2** in `tests/test_handoff_shape.py`, the preflight's scheduled-section awk run on forged handoffs. 4722 + 5 on 2026-10-21, Session 403: **5** in `tests/test_llm_client.py` and `tests/test_word_limit.py`, the condense call's wait for its own tail. 4719 + 3 on 2026-10-21, Session 400: **3** in `tests/test_off_loop.py`, both advice reads streamed in partitions. 4711 + 8 on 2026-10-21, Session 398: **8** in `tests/test_agent_run_overlap.py`, a run of an agent already running declined. 4683 + 27 on 2026-10-20, Session 391: **21** in `tests/test_auth.py`, the `api-token` credential refused and accepted per route and its readers; **5** net in `tests/test_tray/test_client.py`, three header tests replaced by eight on `DaemonBearerAuth`; **1** in `tests/test_systemd_units.py`, the credential id pinned to the code's. 4670 + 13 on 2026-10-18, Session 384: **13** in `tests/test_gpu_residency.py`, the GTT eviction term. 4604 + 10 on 2026-10-13, Session 359: **10** in `tests/test_open_alert_constraints_live.py`, migration 019's index and CHECKs driven at the live table; six red against the pre-019 schema. 4601 + 3 on 2026-10-11, Session 358: **3** in `tests/test_alfred_telegram_wiring.py`, one gated on Alfred's Telegram token file and skipped until it exists, and two driving that gate. 4542 + 34 on 2026-10-10, Session 356: **34** in `tests/test_auth.py`, the origin check's 13 per-route refusals, 10 more token refusals because the two token tests now run against all 13 routes rather than 8, three census tests, six behaviour cases and two on `origin_allowed`. 16 go red with the check disabled. 4531 + 11 on 2026-10-04, Session 344: **11** in `tests/test_ops_claims.py`'s `TestTheClockStandsAlone`, an `expires` pin that must stand alone; six red with the helper reverted to a substring test. Sessions 341 to 343 added 6 and left the cell at 4525. 4521 + 4 on 2026-10-04, Session 340: **3** in `tests/test_forecast.py`, a fitted line already past a threshold read as due now, and **1** in `tests/test_file_recommendations.py`, the risk item saying "today"; the three forecast cases red at the pre-fix branch. 4504 + 17 on 2026-10-04, counted by Session 337: **13** in `tests/test_desktop_notifier.py`'s `TestRecovery` (Session 336, which left the cell at 4504), and **4** from Session 337, two route cases in `TestPresenceIsMarkedByTheRoute` beside the one it renamed and two in `TestApiWorkerNamesItself`. 4473 + 31 on 2026-10-02, counted by Session 333: **18** in the new `tests/test_sd_notify.py` (Session 331, the `Type=notify` sender), **5** in `tests/test_systemd_units.py` (Session 332, `Type=notify`, `WatchdogSec=` and the burst arithmetic), and **8** in the new `tests/test_off_loop.py` (Session 333, the advice routes off the event loop); Sessions 331 and 332 left the cell at 4473. 4472 + 1 on 2026-10-02, Session 330: **1** in `tests/test_systemd_units.py`, `test_onfailure_fires_only_at_the_start_limit`, which pins `RestartMode=direct` beside `OnFailure=`; red with the directive deleted. 4469 + 2 on 2026-10-01, Session 320: **2** in `tests/test_event_bus.py`, a failed run and a failed commit each publishing `agent.run` alone; both red at the pre-fix `run()`. 4446 + 23 on 2026-10-01, Session 318: **23** in the new `tests/test_mqtt_alerts.py`, pinning what reaches `estate.bus.publish` (topic, identity, never retained, the real `mosquitto_pub` argv) and the four gates before it (disabled, below the severity floor, a row the run's rollback removed, no credential). 4445 + 1 on 2026-10-01, Session 316: **1** in `tests/test_config_defaults.py`, `test_discovery_depth_defaults_to_the_estates`, which finds a declared repository at level 3 and not a bare clone beside it; red at the old literal 2 (counted here by Session 317, Session 316 having left the cell at 4445). 4443 + 2 on 2026-10-01, Session 312: **2** in `tests/test_llm_client.py` pin that `llm_error` logs llama-server's own `error_message` and `error_type`, and `None` for a body of another shape; both red at the pre-fix handler. 4441 + 2 on 2026-10-01, Session 311: **2** in `tests/test_services_registry.py` — the live JSON witness's `searxng` case, which reads the opening of the shim's current run, and `test_the_startup_read_is_bounded_by_its_window`, which shows that read's `--until` cuts. 4432 + 9 on 2026-10-01, Session 310: **9** in `tests/test_gpu.py` (`TestASuspendedCard`) pin that a runtime-suspended card reads 0 labelled `runtime-pm` on both collector paths, three of them red at the pre-fix `gpu.py`. 4431 + 1 on 2026-10-01, Session 309: **1** in `tests/test_services_registry.py` (`test_every_call_passes_the_configured_depth`) requires every `load_registry` call to pass `config.discovery_depth`, red at the pre-fix `units/router.py`. 4424 + 7 on 2026-10-01, Session 307: **5** in `tests/test_forecast.py` (`TestSecondaryWindow`) pin the disk fit's 7-day secondary window, among them a month whose whole-series slope is negative after a cleanup while the last week climbs, and **1** each in `tests/test_file_recommendations.py` and `tests/test_tray/test_files_widgets.py` pin that a date from the short fit names its window. 4422 + 2 on 2026-10-01, Session 306: **2** in `tests/test_tray_launcher.py` extend its drift check to the installed system units in `/etc/systemd/system`, red at the pre-`3f5af0d` unit that still ordered after `ollama.service`, and give it a negative control that runs in CI. 4416 + 6 on 2026-10-01, Session 304: **6** in the new `tests/test_tray_launcher.py` pin the tray to one launcher, the user unit in git — four went red on the pre-fix tree, among them estate message `633d1a86`'s own finding that the installed unit matched no tracked file. 4426 − 10 on 2026-10-01, Session 303: `SNAG-ESTATE-002` closed, and its check's **10** tests in `tests/test_snag_claims.py` (`TestTheNudgeWordingCheck`, `TestTheNudgeCheckAgainstTheRealProducer`) retired with it. 4424 + 2 on 2026-09-30, Session 301: **2** in `tests/test_config_defaults.py` (`TestTheTrendCapIsOneNumber`) pin the trend cap at the priced 5,000 in the model and the shipped file alike, and setting the file back to 2,000 turns one red. 4416 + 4 + 4 on 2026-09-30, Sessions 296 and 298: **4** in `tests/test_log_trend_windows_live.py` pin which trend counts are windowed (Session 296 left this cell at 4416), and **4** in the new `tests/test_log_trend_cap_live.py` drive the trend cap's stated order, which five mutations turn red. 4406 − 7 + 17 on 2026-09-30, Session 294: the log review keeps to its word limit — the **7** mechanism tests left `tests/test_disk_review.py` with the code and are among the **11** in the new `tests/test_word_limit.py`; **5** in `tests/test_log_review.py` (`TestTheWordLimitIsHeld`) and **1** in `tests/test_disk_review.py` pin the wiring, and bypassing the hold in the log review turns three red. 4390 + 16 on 2026-09-29, Session 293: the disk review keeps to its word limit — **7** in `tests/test_text.py` (`TestTrimToWords`) and **9** in `tests/test_disk_review.py` (`TestHoldToWordLimit`), none retired; restoring the line-break sentence end turns two red, and unwiring the hold from `generate_review` turns one. 4387 + 3 on 2026-09-29, Session 292: an `expires` marker cannot be pinned by a clock its block states in another sentence — all **3** in `tests/test_ops_claims.py` (`TestTheBlockIsItsOwnRegressionTest`), none retired, and all four driven widenings of the pin turn one red. 4388 − 2 + 1 on 2026-09-29, Session 291: `SNAG-ESTATE-005` closed, so its check's **2** tests in `tests/test_snag_claims.py` retired with it, and **1** was added there driving `dropin_blind_spot` to `unknown`, which the coverage sweep had counted only through the retired test's class. 4383 + 5 on 2026-09-28, Session 278: a long traceback keeps its cause in `raw_line` (`SNAG-LOG-019`) — all **5** in `tests/test_raw_line_cap.py`, none retired, and three of the five fail with the cap set back to 2000. 4374 + 9 on 2026-09-28, Session 276: the live notification probe waits for Plasma's `NotificationClosed` (`SNAG-TEST-014`) — all **9** in `tests/test_notify_guard_live.py` (`TestTheCloseIsReadFromPlasmasAnswer`, six functions, one parametrised four ways), none retired, and the two driven mutations each turn one red. 4369 + 5 on 2026-09-27, Session 270: a finished agent run keeps its instance stamp — all **5** in `tests/test_agent_run_recording.py` (`TestAFinishedRowNamesItsProcess`), none retired, and each fails against the mutation it names, including a working SQL `||`. 4364 + 5 on 2026-09-27, Session 268: `GET /api/health` served beside `/health` — **4** in `tests/test_health.py` (both paths parametrised through the two existing request tests, one asserting the two paths answer identically, one asserting this service's own `services.yaml` row polls the contract path) and **1** in `tests/test_logging.py` (the access-log exclusion reaches the new path), so the arithmetic reconciles with nothing to apportion and none was retired. 4329 + 31 on 2026-09-26, Session 262: the estate judge reads `vram_floor` under `nothing_granted` (`SNAG-GPU-006`, estate message `4ef705e8`) — **30** in `tests/test_estate_judgements.py` (`TestTheVramFloorNamesItsOwnLimb`) and **1** live in `tests/test_estate_surface_payloads.py`, so the arithmetic reconciles with nothing to apportion and none was retired. **Ten mutations driven and each lands**, the ones that matter being `<=` for the producer's strict `<`, a transcribed headroom for the published one, and the VRAM limb asked before the busy one, which inverts `Arbiter.tick`'s order. 4323 + 6 on 2026-09-26, Session 261: `estate-manager-scan-check-timer` declared (estate message `6d3dbf47`). All 6 are existing parametrised tests in `tests/test_services_registry.py` reaching the new member of `DECLARED_JSON_SOURCES` and `TIMER_SOURCES`, one of them the live check that its journal really is JSON. Nothing to apportion and none retired. 4272 + 21 on 2026-09-25, Session 259: a partial registry load at every call site, and the estate judge speaking for a refused manifest (`SNAG-SVC-007`) — **10** in `tests/test_estate_judgements.py` (`TestRefusedManifests`), **3** in `tests/test_estate_project_contracts.py` (`TestRecordedRefusedManifests`), **5** in `tests/test_services_registry.py` and **3** in `tests/test_units_api.py`, so the arithmetic reconciles with nothing to apportion and none was retired; `tests/test_routers.py`'s stub gained a required `partial` keyword rather than a sibling. **The refusals are the producer's own**: a new fixture recorded by calling estate-manager's `oversight.attention` at a scratch tree, one tree per cause the library names, and a test pins that the recording covers every cause `estate.registry` defines. **Ten mutations driven and each lands on the test written for it**, including a stripped refused-tree projection in the unit sweep, which reddens the classifier drive where an armed orphan would otherwise have been reported. 4269 + 3 on 2026-09-25, Session 257: `alfred-bus` declared, the one of three health-route sub-statuses the owner took — all 3 in `tests/test_http_expectation.py` (`TestTheBusDeclaration`), so the arithmetic reconciles with nothing to apportion and none was retired; the third pins that the `alfred` entry carries **no** condition, which is the owner's reason for a separate entry and the half a later edit would most easily undo. 4260 + 9 on 2026-09-24, Session 253: a `degraded` alert's message says why (`SNAG-SVC-006`) — **5** in `tests/test_sysadmin_agent.py`, **2** in `tests/test_http_expectation.py` (one test, two parametrised causes: the producer saying stalled and the field the check reads having gone, the two remedies the entry named as opposite), **1** in `tests/test_alert_dedup.py` and **1** in `tests/test_gpu_context.py`, so the arithmetic reconciles with nothing to apportion and none was retired; two existing tests gained an assertion rather than a sibling. **Six mutations driven and each lands**, and the one worth carrying is `REASON_CHARS = 160` — `failures.ERROR_CHARS`, the tray-message ceiling one module over and the obvious reuse — which only the GPU-context drive at the longest unit `services.yaml` declares can see. **The suite is not green and that is not this change**: 11 failures and 5 errors, every one a live test and identical on a clean tree, all tracing to another repository's malformed manifest (`SNAG-SVC-007`). 4238 + 22 on 2026-09-23, Session 252: `expect:` on `kind: http` (estate message `ed301e95`) — all 22 in the new `tests/test_http_expectation.py`, and `tests/test_config_keys.py`'s services-model assertion rewritten in place rather than added to, so the arithmetic reconciles with nothing to apportion and none was retired. 4221 + 17 on 2026-09-22, Session 249: `judge_queue_invariants` reads the estate's `gpu_floor` (estate message `a3923a29`, their ADR-0189) — **16** in `tests/test_estate_judgements.py` (`TestTheFloorNamesTheLimb`, ten tests and one six-way parametrisation) and **1** live in `tests/test_estate_surface_payloads.py`, so the arithmetic reconciles with nothing to apportion and none was retired. **Six mutations driven and each lands on exactly one test**, the two that matter being `>=` for the arbiter's strict `>` and this repository's own constant for the published `threshold_percent` — each names the wrong limb only at a boundary, which is why the boundary is a test. 4205 + 16 on 2026-09-22, Session 248: the GPU collector's utilisation figure moves to the counter the LLM gate reads (`SNAG-GPU-004`) and both paths start naming the PCI device a row describes (`SNAG-GPU-005`) — **10** in `tests/test_gpu.py` (16 → 26), **5** in the new `tests/test_gpu_live.py` and **1** in `tests/test_sysadmin_agent.py` (33 → 34), so the arithmetic reconciles with nothing to apportion and none was retired. **The stub had to be pinned by identity rather than by value**: the fixture carries `GPU use (%)` of 18, so a counter stub returning 18 passes against the unfixed collector, and the number was chosen unequal to either card's. **1 of the 16 can be seen by no assertion about a returned value** — the counter must be sampled *before* the subprocesses are spawned, the entry's own bracketing measurement (sd 0.2 before, 3.1 after, one file) making a post-spawn read a fix that ships green and merely measures less badly, so that test records a call *order*. **5 of the 16 are live and one of those is the only guard against the fix going silently inert**: the slot match is made on `rocm-smi`'s `PCI Bus`, and a tool that dropped `--showbus` would leave every row reverting to the perturbed figure with nothing red — a fixture asserting that key asserts a string somebody typed. **That premise test was itself a second statement of the invocation** and restated the flag list beside the module's until `METRICS_ARGS` was given one home. **Eight mutations driven and each lands on the guard written for it**, including the agent dropping `config.llm.gpu_pci_slot`, which is the wiring that makes the collector and the gate one instrument and which no test of the module could reach. 4199 + 6 on 2026-09-22, Session 246: the field-name ledger gains the **floor** the section ledger got the day before — all 6 in `tests/test_briefing_fields_are_additive.py`, so the arithmetic reconciles with nothing to apportion (`SNAG-BRIEF-007`). **The composition they replace is green under the mutation that breaks it**: this file reads its ledgered keys back off a *render*, honest only while the producer spells them as literals, so turning `Overnight Logs`' `data` into a comprehension leaves the section ledger **entirely green at 21 passed** while reddening three tests here — and that is the shape `Filesystem` has had since 2026-08-11, a *ledgered* section that stopped being one. **1 of the 6 exists because the sibling's floor test is self-asserting and this one is not**: that one renders a single section where its ceiling renders six, while the floored section here serves the same three names under **both** fixtures, so swapping the floor fixture for the ceiling fixture leaves every floor assertion green — a guard's fixture choice is part of its claim, and this one pins that the floor payload is a *strict* subset of the ceiling's. **3 of the 6 measure the two ledgers against each other rather than the producer**, which the empty-population problem forces: a parametrised guard over an empty mapping is green without running, `RETIRED_FIELDS` answers that with a forged retirement and a floor has no forgery, so totality answers it instead — a floored title that cannot be excused must be ledgered. **Six mutations driven, all six land on the intended tests and five are caught nowhere else in the suite.** 4192 + 7 on 2026-09-21, Session 245: the briefing producer's section list gains a **floor** beside its ledger — all 7 in `tests/test_briefing_sections_are_additive.py`, so the arithmetic reconciles with nothing to apportion. **The guard it joins could not have seen this**: both additive-only ledgers drive `_every_branch_taken()`, a payload built to make every conditional true, and a floor is a property of the **empty** case — so what a consumer always receives went unasserted, and in `tests/test_health_review.py` it was rendered and looked straight past, a test that builds exactly this payload and asks only whether one title is absent. **The premise was stated in three places here and the consequence in none**, which is why estate-manager's item was not redundant: `_gather_logs` says it never returns `None`, the comment over the append says a count is always available, and ADR-0014 §2 re-measured the one-unconditional figure on 2026-09-14 — every one about the *producer*, where a floor of one and a guaranteed `type` are about the **payload**. **2 of the 7 measure the fixture rather than the producer**, which the subject forces: a floor fixture that drifts upward leaves a green suite claiming a guarantee the producer does not give. **One of those two was measured empty before it was believed** — it walked the `if` tests for `gathered[...]` subscripts and the producer binds each key to a local first, so it resolved **0** gated keys and passed over any fixture at all; it resolves the alias now and finds **5**, and carries its own anti-vacuity assert. **Eight mutations driven and all eight land, none green**, and the one that matters is `if True:` round the floor section: the drive stays green and only the source walk reddens, which is what separates a floor from a condition that happens to be true. `SNAG-BRIEF-007`. 4195 + 6 − 9 on 2026-09-21, Session 243: `SNAG-LOG-014` closes and its check retires — **the second sitting on this row whose arithmetic does not reconcile with nothing to apportion**, because tests were retired as well as added, and it reconciles anyway: `tests/test_snag_claims.py` loses `TestTheDuplicateIngestCheck`'s 9 and `tests/test_log_resume_boundary.py` gains 6 (8 → 14), net −3. **The detector is re-homed rather than deleted** (`FROZEN_TABLES`' rule) and lands in `SNAG-LOG-007`'s own file, because the residue it counted was that mechanism's. **It is keyed on neither key the entry argued between**: `raw_line` holds the journalctl record verbatim, so one raw line under two rows is one record stored twice and two are two records — which the narrow key cannot see (the recorded form carried different messages) and the wide key gets wrong (a live 0 µs coincidence from `sysadmin.service`). **4 of the 14 measure the instrument rather than the table**, which an empty finding population forces: the live-drive premise `SNAG-TEST-007` rule 2 now binds on this file, the empty-table witness no live run can reach, the statement pin on the key, and the discrimination driven at *both* answers. **Four mutations driven and all four land; one passed against deliberately broken code first** — inverting the discrimination left the file green, its population being the groups that agree about `raw_line` and that population being empty on a healthy box, `SNAG-TEST-010`'s shape, which is why the predicate is named and driven at a fabricated group. **And the restore failed silently before any of that**: the drive's `cp` targeted a scratchpad directory that did not exist, so three mutations stacked and every reading after the first measured the wrong tree — Session 242's own lesson by a second route, an untracked file there and a missing directory here. The restore carries a checksum witness now. 4170 + 25 on 2026-09-20, Session 242: the additive-only ledger goes one level down, from section **titles** to the `data` field names the producer writes as literals — all 25 in `tests/test_briefing_fields_are_additive.py`, a new file, so the arithmetic reconciles with nothing to apportion. **2 of the 25 are skipped and the skip is the finding**: they parametrise over `RETIRED_FIELDS`, which is empty *by measurement* — no field has ever left either ledgered section across the 15 commits that have touched the producer — so a third test drives the same rules at a **synthetic** retirement, an empty population being how a rule gets written wrong and stays green. **4 of the 25 measure the instrument rather than the producer**, which the subject forces: the walk's two premises, the fixture premise, and the one that matters — `render_sections` must still spell the ledgered keys as *literals*, because the guard reads **rendered** keys and the day either section becomes a comprehension those keys start arriving from the fixture and the ledger silently stops measuring anything. That is not hypothetical: `Filesystem` does exactly this today and renders `['total_mb']`, a key the producer never names. **Twelve mutations driven and all twelve land, ten of them on exactly one test**; the two landing on two are right to — forgetting a whole section empties a closed set as well as breaking totality, and dropping a field from the ledger alone is caught by both halves by design. **One mutation was measured wrong before it was measured right**, which is the part worth carrying: the new file is *untracked*, so `git diff` verified nothing between mutations and the restore went unwitnessed — the run reported three reds across two sections where a re-run with the diff printed gives one, the history half. A mutation drive whose restore is not observable measures the previous mutation as often as the current one. `SNAG-BRIEF-006`. 4156 + 14 on 2026-09-15, Session 240: the additive-only guard, `tests/test_briefing_sections_are_additive.py`, all 14 in one new file and none retired — the ledger it introduces is the first assertion here that a briefing **section title** may not simply leave, which the six scenario assertions in `tests/test_briefing.py` could not be, since a commit removing a section edits those alongside it. **Ten mutations driven and none passed green**; three light two tests each and each is right to — dropping a live title is caught by both halves of the ledger by design, a broken fixture breaks its own premise and the render assertion, and crippling the walk breaks both premises about the walk. **One premise had to be decoupled before it could be driven**: it asserted `len(rendered) == len(SERVED_TITLES)`, so it reddened whenever the producer dropped a section — a premise standing in front of its own subject — and it derives the fixture's keys from an `ast` walk of `render_sections` now. 4150 + 6 on 2026-09-14, Session 238: the same guard asked one seam over, at `TrayConfig` against `sysadmin_tray/` — **5** in `tests/test_config_defaults.py` beside its `AppConfig` sibling and **1** in `tests/test_tray/test_config.py`, which is the split rather than a stray: that one guards the *third* half of a tray setting, an allowlist entry with no field, and belongs beside the rule whose complement it is. Nothing to apportion and none retired. **The walker is parameterised rather than copied**: a second implementation of one derivation is `SNAG-DB-003`'s shape, so `_config_field_names` takes the root model and the two guards differ only in *what* they walk and *where* they look for readers. **3 of the 5 measure the instrument rather than the tree**, which the subject forces: the vacuity premise, the container half whose population is empty **twice over** (`TrayConfig` is flat, so there is no container to be unread, where the sibling has 31 and finds none), and a `tokenize` equality asserting that every occurrence of the removed name in the file is a comment. **That last one replaced a first draft that restated the reachability claim one test above** — one fact with two speakers, and unfalsifiable one-to-one, because the mutation that reddens it reddens its sibling. **Six mutations driven and four land on exactly one test**; the two landing on two are right to — the shared helper's premise gives one red per guard, and the original defect restored verbatim reddens the leaf guard beside the comment equality, which is a defect two independent guards catch. 4144 + 6 on 2026-09-14, Session 237: the sweep that trimmed one block becomes a guard over the whole `AppConfig` field tree — all 6 in `tests/test_config_defaults.py`, so the arithmetic reconciles with nothing to apportion, and none was retired. **2 of the 6 measure the instrument rather than the tree**, which the subject forces: a walker that stopped descending would report clean over an emptied population, and a docstring naming a deleted field is what a lexical guard would read as a live one. **Six mutations driven and all six land on exactly one test**, the sixth only after it was sharpened — a sub-config carrying an unread leaf reddens the leaf guard as well, so the control became one whose leaves all have readers and whose container name has none. 4140 + 5 − 1 on 2026-09-14, Session 236: the trimmed `agents.project_organiser` block gains the guard that keeps it trimmed — **the second sitting on this row whose arithmetic does not reconcile with nothing to apportion**, because a test was retired as well as added. `TestTheOrganiserBlockIsTrimmedToItsReaders` arrives with 5 in `tests/test_config_defaults.py` and `test_grade_bands_defaults` leaves it, net +4. **The retirement is the unusual half and it is not the usual rule.** Deleting a guard beside its last finding is what `FROZEN_TABLES` and `test_none_of_them_are_defined_in_contracts` exist to refuse; this one goes because what it guarded cannot come back *here* — `HealthGradeBands` scored repositories, and that scorer left with the projects domain on 2026-08-13 (ADR-0005). **Six mutations driven and one passed against deliberately broken code**: deleting `discovery_depth` from the model is a no-op for a reader that measures `units/agent.py`, so the test asserts the declaration now. A seventh is green **by design** and is `SNAG-CFG-008` — restoring a name-colliding field escapes the model half, whose reach is pinned at **7 of 12** rather than claimed. 4136 + 4 on 2026-09-14, Session 232: the session's audit reader is decided against `ports` and the guard reads the producer's **vocabulary** rather than counting its filings ([ADR-0013](../adr/0013-a-published-key-is-necessary-and-was-never-sufficient.md)) — all 4 in `tests/test_estate_docs_notice.py`, 37 → 41, so the arithmetic reconciles with nothing to apportion. **The two codes the refusal rests on have filed nothing across estate-manager's 430 audit runs**, which is why neither their `GROUP BY` over `audit_findings` nor this repository's own census over `Finding(` could see them, and it is the whole reason the guard is a source walk: `claimed_by_an_unregistered_tree` is `breach` **and** carries `detail.project`, so a reader here would repeat what `JUDGED_AUDIT_CHECKS` already speaks, and `claimed_by_more_than_one_row` names its claimants in `detail.rows[].project` and would be read blind. **Six mutations driven and all six land, four of them on exactly one test**; renaming a `SEVERITY_*` constant reddens the premise beside the overlap test, which is what the premise is for, and adding `docs` to `JUDGED_AUDIT_CHECKS` reddens the control — the one mutation of *our* side rather than theirs. The rung is **composed** from `JUDGED_AUDIT_CHECKS` rather than asserted as `"breach"` on both sides, which would pin a coincidence instead of the conjunction. `ESTATE_TREE` gained an `ESTATE_TREE_OVERRIDE` for the falsification, the script's own `ESTATE_PROJECTS_ROOT` idiom one seam along: a guard about a tree this repository does not own cannot otherwise be driven at a producer that has changed, and a no-op mutation is not a control. 4130 + 6 on 2026-09-13, Session 228: `next_action_line` strips the marker the board reads separately (`SNAG-DOCS-028`) — all 6 in `tests/test_snag_claims.py`, 457 → 463, so the arithmetic reconciles with nothing to apportion. **Five of the six exist because the pin that was already the falsification can only see one of three mutations**: no strip is caught by a marked document, an unanchored strip by today's live line *by accident* (it quotes the marker mid-sentence inside backticks and tomorrow's will not), and a strict mirror of their reader by an unreadable marker **alone** — which no live document carries. **Four mutations driven and each lands on its intended test**, three of them on exactly one. **The sixth is reddened by none of them and says so**: an unmarked line returned byte-identical is the case every green run before today already covered, kept as the regression floor and stated as an empty population rather than dressed up as a control. 4125 − 1 + 6 on 2026-09-13, Session 227: `SNAG-PORT-006`'s pin is re-keyed from the `ss` invocation onto what the estate does with the pids — **the one sitting on this row whose arithmetic does not reconcile with nothing to apportion**, because a test was retired as well as added. `test_the_estate_still_runs_ss_without_p_which_is_why_this_module_exists` leaves `tests/test_unit_ports.py` (83 → 82) and `tests/test_estate_port_join_live.py` arrives with 6, net +5. **3 of the 6 are premises**, the third of them the one that matters: a green *"blinding their directory reader resolves nothing"* is evidence only where the two joins can disagree on this box, and they disagree on **21 of the 29** ports `ss` names a process for. **Four mutations driven and all four land on the right test**, the first modelling the landed fix — a producer with a cgroup fallback reddens both altitudes independently, `attribute` and `run_check`. 4119 + 6 on 2026-09-13, Session 226: `services.yaml`'s two computable comment claims gain the guard `SNAG-DOCS-027` specified — all 6 in `tests/test_services_yaml_live.py`, a new module, so the arithmetic reconciles with nothing to apportion. **3 of the 6 are premises**, which the subject forces rather than a preference: `systemctl show` answers `TriggeredBy=''` for a unit that does not exist, byte-identical to a real unit no timer triggers, so every negative this file believes rests on a reader shown to discriminate — and a reader answering `loaded` to everything leaves the installedness sweep **green**, which is the mutation that settled where the premises go. **Nine mutations driven and all nine land**, one of them the pre-2026-09-13 sentence restored verbatim; the limb with an empty population on this box — a triggered `oneshot` + `RemainAfterExit=yes` unit — was given a real specimen with `systemd-run --user --on-active` rather than left unexercised, because a no-op mutation is not a control. 4097 + 22 on 2026-09-13, Session 224: the estate's three timer journals are read (`ideas.md`'s top entry, promoted and built the same day) — all 22 in `tests/test_services_registry.py`, 56 → 78, so the arithmetic reconciles with nothing to apportion. **3 of the 22 are the pre-existing live witness reaching its new members**, its parametrisation having been pointed at `DECLARED_JSON_SOURCES` so it can never lag the set it witnesses. **Six mutations driven and six killed**, which took two repairs rather than one: the `--since` flag's first draft was inserted between `-u` and the unit, so journalctl took it as the unit name, exited non-zero and **every** live source skipped green — including the one that had passed for weeks — and the newest-record assertion was unfalsifiable until the detector was driven where it must say *no*, `estate-manager-api` being the live negative because the estate leaves `uvicorn.access` outside its formatter on purpose. A skip is not health, so the windowed read is now pinned at this daemon's own unit as a **refusal**. 4093 + 4 on 2026-09-13, Session 223: `tests/test_unit_ports.py` gains `TestATransientHolderIsNotAProject`, four tests pinning ADR-0012's refusal of the fix estate message `11cf5113` proposed — all 4 in the one module, so the arithmetic reconciles with nothing to apportion (`SNAG-PORT-005`). 4087 + 6 on 2026-09-13, Session 222: `README.md`'s moving figures gain the scope their guard never had (`SNAG-DOCS-012`) — all 6 in `tests/test_readme_claims.py`, 30 → 36, so the arithmetic reconciles with nothing to apportion, and the baseline was **collected** rather than read off this cell. **One of the six measures nothing about the document at all**, which is the split the drive forced: five read `README.md`, and `test_the_claim_it_supports_is_still_true_of_the_box` reads the **tree**, because the five figures may each drift inside the band while the comparison between them reverses. **Seven mutations driven and six killed; one passed against deliberately broken code** — restoring the pre-fix figure under today's hedge and date sits at 6.7 % against a 15 % band, filed as `SNAG-DOCS-026` rather than closed, because the band checks a value where the date asserts a provenance. **Two more were insufficient before they were sufficient**: removing one spelling of this row's own checked cell changed nothing, the cell stating the count twice on purpose and `CLAIM_PATTERNS` reading both; and the deferral's first draft asserted readability in a **fixture**, so a removed cell errored every test in the class including the premise written to name the cause. 4083 + 4 on 2026-09-12, Session 221: the two `<!--check:flapping-->` sentences give up the four figures their marker never read (`SNAG-DOCS-025`) and gain the guard that keeps a digit out of them — all 4 in `tests/test_ops_claims.py`, 198 → 202, so the arithmetic reconciles with nothing to apportion. **One of the four is a premise and one is the only one a silent gate reddens**, which is the split the mutations forced rather than a preference: driven four ways, restoring a figure to the document and widening the scope to the region each redden the property test, dropping the code-span exemption reddens it beside the detector drive, and a gate returning nothing at all is caught by that drive alone. 4042 + 8 on 2026-09-12, Session 218: `tests/test_handoff_shape.py` gains rule 3, the gate guard — a published next action may not name a date the document has itself declared under `## Scheduled action` (`SNAG-DOCS-022`/`SNAG-DOCS-023`). All 8 in the one module, so the arithmetic reconciles with nothing to apportion: 16 test functions → 24, 18 collected → 26, the gap being two pre-existing parametrised pairs. **6 of the 8 are synthetic and that is the design rather than a shortfall** — the live document is deliberately compliant, so it can witness neither the rule nor the two false positives the naive rule produces, and those two forgeries (`91fd90e7`'s deadline, `305152a4`'s subject date) are what stop the narrowing being quietly widened back. 4018 + 24 on 2026-09-11, Session 216: the ops-claims block gains rule 12, the flapping declaration (`SNAG-DOCS-015`) — all 24 in `tests/test_ops_claims.py`, so the arithmetic reconciles with nothing to apportion, and the baseline for that file was **174** rather than the 169 a `-k` filter suggested, which is why the total moved 24 and not the 29 a first count claimed: `TestProseWraps` matched the filter and was never new. 4013 + 5 on 2026-09-11, Session 215: `tests/test_doc_links.py` gains containment beside existence (`SNAG-DOCS-020`) — all 5 in the one module, so the arithmetic reconciles with nothing to apportion, and **4 of the 5 are synthetic**, which is the point rather than a shortfall: with every escaping link repaired the corpus assertion is vacuous, and a mutation that makes the detector report nothing reddens zero corpus tests. 4001 + 8 on 2026-09-10, Session 212: `tests/test_by_project_contract.py`, the first test of any kind for `GET /api/services/by-project` — all 8 in the one module, so the arithmetic reconciles with nothing to apportion (`SNAG-DOCS-018`). 3988 + 13 on 2026-09-10, Session 211: the same module gains the **consumer** half of the membership rule — an AST walk of `sysadmin_tray/` pairing each request with the model its reply is handed to — so again all in one module and the arithmetic reconciles with nothing to apportion (`SNAG-DOCS-017`). 3964 + 24 on 2026-09-10, Session 210: `tests/test_claude_md_registry.py` sweeps `CLAUDE.md`'s Contract Registry against `create_app()` both ways, all 24 in the one module, so the arithmetic reconciles with nothing to apportion (`SNAG-DOCS-014`). 3915 + 49 on 2026-09-10, Session 209: `tests/test_readme_claims.py` (24) and `tests/test_docs_index.py` (20) extend the membership sweep to the other two documents that make the claim, and `test_architecture_doc.py` gains 5 pinning its schedule to `plan_jobs` rather than to `README.md`; the arithmetic is stated because it reconciles — 5 + 24 + 20 is the 49, so no file was clobbered by a write (`SNAG-DOCS-013`). 3900 + 15 on 2026-09-10, Session 208: `tests/test_architecture_doc.py`, the
membership guard that outlives `SNAG-DOCS-011` — every package, agent and mapped
table swept **both ways** against `docs/ARCHITECTURE.md`, because the entry
counted lines naming a departed component and a line count cannot measure an
omission. Eight mutations driven and each red on the intended guard, four of them
modelling an omission rather than a phantom. None retired. Previously 3892 + 8 on 2026-09-09, Session 203: five in `tests/test_estate_judgements.py` and three in `tests/test_estate_surface_payloads.py` for the errored-check wording, none retired — ten mutations driven and each red on the intended test, but **three of the eight cannot be reached by a source mutation at all**, being driven at producer-captured fixtures, so they were falsified by mutating the fixture (a field that *would* discriminate the two arms, and the two arms captured at two paths) and by dropping the cap below the measured population. Previously 3888 + 4 on 2026-09-08, Session 202: the symlink-loop guard in `tests/test_hook_wiring.py`, none retired — estate message `f5e450cb` reported that `_where`'s `except OSError` cannot catch the one input that reaches it, since `pathlib.check_eloop` re-raises a loop's errno-40 error as a `RuntimeError`, and three of the four new tests die under both mutants while the fourth pins the four inputs `strict=False` swallows and is meant to die under neither. Previously 3780 + 27 on 2026-09-06, Session 191: **26 written and 1 generated by the registry itself** — `test_each_pattern_requires_the_emphasis` is parametrised over `CLAIM_PATTERNS`, so the commit adding the `tests` key took the suite 3780 → 3781 before this file gained a line, and the check therefore sits **inside its own population**; measured by collecting at HEAD and against the tree and diffing the node ids, which named the one new id exactly. **none retired** — no check retires, because the cell had never carried one. **Eighteen mutations driven and eighteen killed, three of them only after the test that should have caught them was repaired.** Two survived the first drive: loosening `COLLECTED_RE` reddened nothing, because the shape it admits is already refused by the status gate one line up — multiplicative rather than independent, `SNAG-AGENT-008`'s shape, and the road where only the regex can speak is a partial collection exiting **0**, which `--continue-on-collection-errors` in `addopts` would produce; and `"check-vacuous-guards.sh" in region` survived the phrase being taken out of the cell, because the block already mentions that script **7** times, a substring test over an append-only document only ever getting truer. The third was blunt rather than absent: removing the cache errored all 158 tests in the file through the fixture's `cache_clear`, so the statement test written to speak for it never ran — the fixture reaches for the method now and the same mutation reddens exactly the two tests about the cache. **The cache is the sitting's one real cost and it was measured either side**: `snag_claims.ops_report` drives the whole of `ops_claims.check_all` over a synthetic document twice per probe, so an uncached collection ran ~40 times a run and took the suite **75.4 s → 151 s**; cached it is 79.0 s, a net **+3.6 s**. Previously 3780 backend + tray (3752 + 28 on 2026-09-06, Session 190: 21 in `tests/test_ops_claims.py` and 7 in `tests/test_snag_claims.py::TestTheUnheldModuleCheck`, **none retired** — the deploy claim's population narrowed to the daemon's import graph, and the residue filed as `SNAG-SYSD-009` with the twenty-fifth check. **Twenty-one mutations driven and twenty-one killed — but three of them only after the test that should have caught them was repaired, and all three are the same class**: a clause whose removal changes no output. The `__pycache__` filter in `daemon_modules` is excluded by reachability anyway, so a stray file there was never a witness — the observable copy is in `sweep_sources`, and the unobservable one is pinned by a **statement** test, `abandoned_runs`' rule. The `create_app()` call in the new check adds **0** modules because `import sysadmin.main` already holds 95, so deleting it passed every behavioural drive including the subprocess one. And the ancestry clause was expected to be redundant and is not: dropping it loses **six** `__init__.py` files that no statement in this package names, which is package initialisation rather than the attribute-versus-module reading the first docstring claimed — reading the code gave the wrong answer where driving the mutation gave the right one. **The baseline was measured in a detached worktree rather than by stashing**: 110 in `test_ops_claims.py` against this cell's arithmetic, and 3752 + 28 = 3780 is arithmetic rather than a total read off a green run. **Four tests failed only under the whole suite** — other files import the review modules, which import the lazy module, so the new check's premise correctly refused to measure in a contaminated process; running the file alone never showed it, and the fixture that removes it now models the console-script process the check actually runs in. Previously 3752 backend + tray (3733 + 19 on 2026-09-06, Session 189: all 19 in the new `tests/test_close_reads_the_guard_gate.py`, the detector that outlives `SNAG-TEST-012`; **none retired** — no check was ever written for that entry, so closing it takes `convention:unchecked` 1 → 0 without a check retiring. Both shipped blocks are extracted between their own markers and driven **together**, because step 6 reads two variables step 3.8 sets and the defect lived in the join — 3.8 knowing something it did not pass on, and step 6 asserting health it had not seen. Seven readings of the gate crossed with the code-change count, at a stub gate in a throwaway repo. **Twelve mutations driven and eleven killed on the first attempt; one passed against deliberately broken code** — removing the status gate around the discriminator changed no output at all, because the finding branch is tested first at 3.8 and the green branch wins at step 6, so a red-suite reading at exit 1 is unobservable through both blocks. The clause is kept for `abandoned_runs`' reason and pinned by a **statement** test, the only kind that can reach a clause whose removal is invisible in behaviour. Three of the file's own first-draft tests were wrong and the drive said so: the stub premise looked for the marker prefix the block strips before printing; the structural pin found the gate's *prose* naming `coverage json` rather than its invocation; and the status gate's specimen was claimed to be this file, which carries the accessor and not the literal, so the premise moved to the producer. Baseline measured by collecting with the new file ignored — 3733 — so 3733 + 19 = 3752 is arithmetic rather than a total read off a green run. Previously 3733 backend + tray (3722 + 17 − 6 on 2026-09-06, Session 188: all 17 in the new `tests/test_close_runs_the_handoff_guard.py`, the detector that outlives `SNAG-TEST-005`; **6 retired** — `TestHandoffShapeUnguarded`, whose check retired with the entry. The guard is stronger than the check in an axis the sitting **got wrong in prose first**: it requires *both* `pytest` and `test_handoff_shape` on lines that run something, and the 2×2 was driven rather than reasoned — with the call deleted and the two advice echoes left, the retired either-name rule reads `mismatch`, **the mention rule alone still reads `mismatch`** (`if [ -x ".venv/bin/pytest" ]` is a real non-echo line), **requiring both names alone goes green** (the advice echo carries the second), and only the pair sees it — multiplicative rather than independent, `SNAG-AGENT-008`'s shape. Separable only at a stand-in, so `TestNeitherRuleCatchesTheRegressionAlone` is a recorded counterfactual and says so. **Nine mutations driven and nine killed**, each on its intended tests; the gate's three readings are driven at the **shipped block**, extracted between its own markers rather than retyped, against a stub `pytest` — because a test in `test_handoff_shape.py` that ran the close would recurse into itself, and the red reading is otherwise only reachable by mutating the live `HANDOFF.md`, which a concurrent session in this tree would see. **The baseline was measured by stashing to HEAD and re-collecting**: 3722, against **3651 in this cell** — 71 tests of Sessions 180–187 that never reached it, `SNAG-ESTATE-008`'s shape in this table's own cell again, which is why the arithmetic is carried rather than the total alone. Previously 3651 backend + tray (3590 + 61 on 2026-09-05, Session 179: 40 in `tests/test_vacuous_guards.py` and 21 in the new `tests/test_vacuous_guards_live.py`, **none retired** — `SNAG-TEST-009`'s runtime half. **Fourteen mutations driven and fourteen killed**, each on its intended tests, and two of them are the part worth carrying: the entry's own rule 1 reddens four, one of them the *live* drive, which is how a rule three sittings had written down was refuted; and the declaration anchor reddens four more, a defect that **shipped exit 0** because a stale declaration moves no verdict. The unit half pins the arc rules at hand-written arc sets and the live half runs the real `coverage run --branch` at 0, 1 and 2 iterations, `any`, `next` and both undecidable shapes — because the entry's own history (**110 → 43 → 26 → 23** findings) is a detector that returned a plausible number every time it was wrong, so a count cannot falsify one and a fixture with a known iteration count can. One live test asserts an **equality of arc sets** rather than a classification, with a decidable pair beside it as the control, because asserting the refusal would pass against a detector that refuses that shape for no reason. **The baseline was measured by stashing to HEAD and re-collecting**: 3590, against **3318 in this cell** — 272 tests of Sessions 154–178 that never reached it, `SNAG-ESTATE-008`'s shape in this table's own cell again and the widest gap it has shown, which is why the arithmetic is carried rather than the total alone. **Three reds were self-inflicted and only the arithmetic explained them**: the baseline stash ran *while the gate was collecting*, so the gate ran the pre-edit file, and 3611 + 36 = 3647 reconciled it exactly — the `stash-pop-reports-a-restart-owed` memory's hazard arriving at collection rather than at mtime. Previously 3318 backend + tray (3297 + 21 on 2026-09-02, Session 153: all 21 in `tests/test_snag_claims.py::TestTheStaleRungCheck`, **none retired** — the nineteenth check, for `SNAG-AGENT-012`. **Fourteen mutations driven and fourteen killed, each on its intended test — but one passed against every test in the class before the premise was repaired**: a drive aimed at `_refresh_open`, one level below the fork where the fix may land, which supplies its own `raised = 0` because the author put the standing row there. `_suppressed` is the witness that separates the two entry points, and `_refreshed` had to come **out** of that premise — it lives inside `_refresh_open`, so `step_for`'s shape leaves it at zero with the hold plainly fired and the check reported `unknown` over a landed fix, which only the fix-modelling stand-in could have said. Two further weak tests were repaired before mutation: an assertion that existed only to name the check key, and a before/after count of trigger rows that is **constant here whatever the drive does**, since a test process cannot reach `log_entries` under `sysadmin.service` at all — replaced by the observable mechanism, whether the record reaches a root handler. **One pre-existing red was repaired and it is not counted as an addition**: `tests/test_quietened_judgement_live.py` asserted the run's **box-wide** resolve count where it meant its own two titles, so it was red exactly while an editor held 3110/8110 — verified pre-existing by stashing to HEAD before blaming this sitting, and the scoped form still turns red under a modelled resolve-and-re-raise. **The baseline was measured by stashing to HEAD and re-collecting**: 3298 collected, which reconciles with this cell's 3297 passed + 1 skipped, so the row was right for the second sitting running. 3318 passed + 1 skipped = 3319 collected. Previously 3297 backend + tray (3285 + 12 on 2026-09-02, Session 152: all 12 in the new `tests/test_live_drive_scoping.py`, **none retired** — the guard that outlives `SNAG-TEST-004`, refusing a box-wide process selector in any `tests/test_*_live.py` drive. **Seven mutations driven and seven killed**, each on its intended test, the first two being the two real pre-fix calls put back into `test_notify_guard_live.py`. Two things only running it could have said: the detector **reports its own file**, not from its stand-in sources — those are strings, and a string is prose — but from its *expected values*, since `== ["pkill"]` and an argv list are spelled identically, which is the mirror of the prose problem arriving inside the fix for it; and the pre-fix specimen's assertion was written in the wrong order, because the walk sorts by line and the `pkill` is at 138 while both `pgrep`s are at 372 and 383. **The baseline was measured by stashing to HEAD and re-collecting**: 3286 collected against this cell's 3285, which reconciles — 3285 passed + 1 skipped — so for once the row was right and the arithmetic says so rather than being trusted. 3297 passed + 1 skipped = 3298 collected. Previously 3285 backend + tray (3276 + 9 on 2026-09-02, Session 151: 8 in `tests/test_service_recommendations.py::TestTheStepCanBeSuperseded` and 1 in `tests/test_health_review.py`, none retired — one of the nine **written twice**, because the first version drove a lone `timer_failed` row and asserted it kept its own step, which no implementation can get wrong: `recommend` never calls `_folded_row` on a group of one. The discriminating form declares `outage` superseding and reads the **detail**, since `action` comes out identical either way. **Nine mutations driven and nine killed**, each on the intended test — and two of them exist only because a first pass left two tests unreached: the subject-keyed implementation the entry's own wording points at, killed solely by `pgbackrest-backup-timer`, and a `RATE_ARGUED` kind declared superseding, which is a rule with no path to it. **The baseline was measured by stashing to HEAD and re-collecting**: 3276 + 1 skipped, against **3249 in this cell** — 27 tests of Sessions 147–149 that never reached it, `SNAG-ESTATE-008`'s shape in this table's own cell again, and the reason the arithmetic is carried rather than the total alone. Previously 3249 backend + tray (3264 − 19 + 4 on 2026-09-01, Session 146: 4 added in `tests/test_arbitrated_stops_live.py::TestTheDeployedQuieteningLive`, **19 retired** — `TestTheNightlyHoldCheck`, whose check retired with `SNAG-AGENT-011`. The guard did not retire with them and is **stronger than what it replaces in a named axis**: limb 1 rebuilt its window from `venture-enrich-nightly.timer`, keying this repository's guard on another project's schedule — which moved 02:00 → 00:00 on 2026-08-25 — while the re-homed tests read `details['arbitration']`, the blob the fix writes, and hold at any hour. **Five stand-ins driven and each reddens exactly its own test**: an arbitrated stop left `critical`, an `unread` row quietened, an unclassifiable reading, the fix as deployed (reddening none) — and the pre-fix world, which reddens **only the anti-vacuity pin** while the two behavioural tests *skip*, so without that pin a box that never deployed the fix reads green. One test is skipped by design and says so: the over-quietening direction has an empty population on a healthy box, and asserting the *absence* of a quietening is the direction a fix of this shape fails in. Arithmetic checked against the measured baseline rather than the cell: 3264 − 19 + 4 = 3249 = 3248 passed + 1 skipped. Previously 3230 + 34 on 2026-08-31, Session 145: 25 in the new `tests/test_arbitrated_stops.py`, 7 in the new `tests/test_arbitrated_stops_live.py` and 2 in `tests/test_import_boundary.py`; **none retired**, and one existing test **inverted rather than deleted** — `TestTheNightlyHoldCheck`'s live drive, which asserted `match` and now asserts `mismatch` **plus the reason**, because `SNAG-AGENT-011`'s check refutes on the commit by its own design and a test still demanding `match` pins the defect as the contract. **Fourteen mutations driven and fourteen killed**, each on the intended tests, plus two against the live half — and the pair that matters is `ARBITRATED_STOP_SEVERITY`: swapping it for the judge's constant (right value, wrong provenance) reddens only the import guard, and setting it to `warning` (wrong value) reddens only the pin, which is the value-versus-provenance split this file has recorded three sittings failing to make. **One restore was masked by the bytecode cache** — `stopped_units` → `units_stopped` is a *same-length* rename, so a repaired tree went on failing until `__pycache__` was cleared; the kills are unaffected, since a stale cache can hide a restore and never manufacture a red. The baseline was **3230 and this row was right**, the second time in six sittings. Previously 3230 backend + tray (3228 + 2 on 2026-08-31, Session 144: both in `tests/test_services_registry.py` — the widened declaration set and the live witness that a declared source really writes JSON — plus one existing premise in `tests/test_message_backfill_live.py` **relaxed rather than deleted**, because it stated the anti-vacuity premise and the dying only-one-source fact in one assertion. Three falsifications driven, each red on its own test: removing the new name, declaring `format: json` on the `print()`-based `estate-broker-provision` (red at 13 records read, 0 JSON-shaped), and undeclaring the probe unit. **The row this replaces read 3209 and the tree collected 3228 at `263c160`** — measured by running before a line was edited, so the 19-test gap is earlier sittings' additions that never reached this cell: `SNAG-ESTATE-008`'s shape in this table's own cell again, and the reason the arithmetic is carried rather than the total alone. Previously 3209 backend + tray (3196 + 13 on 2026-08-31, Session 142's follow-on: all 13 in the new `tests/test_handoff_shape.py`, none retired. Twelve guard `HANDOFF.md`'s two shape rules against estate-manager's `roadmap.py` — asserted as properties of **this document** rather than as a copy of their parser's logic — and the thirteenth sweeps `scripts/*.sh` for the execute bit, written after `30bfbea` shipped `claude-preflight.sh` at mode 0644 and a **mode is not content**, so the suite, ruff and the pre-commit hook were all green over the one script every sitting starts with. Four falsifications driven, each red on the intended test. Previously 3196 backend + tray (3180 + 48 − 32 on 2026-08-31, Session 142: 33 in the new `tests/test_gpu_lease.py`, 6 in the new `tests/test_gpu_lease_live.py` and 9 in `tests/test_gpu_gate_invocations.py`; **32 retired** — `TestTheReviewSlotCollisionCheck` and `TestTheReviewChainDrainCheck`, whose two checks retired with `SNAG-SCHED-001` and `SNAG-SCHED-003`. The guard did not retire with them and is **stronger than what it replaces**: those checks swept `sysadmin/` for any mention of an arbitrating name — weak enough that a docstring nearly satisfied one — while `TestTheWaiterlessInvocationTakesALease` asks, per review module, that the job acquires a lease, passes `gpu_lease_held`, and releases from a `finally`. The middle assertion is the load-bearing one: a job that took a lease and let the flag default to `False` would wait for the card and *then* give up on it, which is strictly worse than not waiting and green in every behavioural test, because both paths store a review. **Thirteen mutations driven and thirteen killed**, each on the intended tests and none passing against broken code — but one new test is a **recorded counterfactual rather than a guard and says so**, the copied-1800 arithmetic being over two constants that no code change can break. The baseline was measured by stashing to HEAD and re-collecting rather than read off this cell: 3180, which is what this row said, the first time in five sittings it has been right. Previously 3180 backend + tray (3160 + 20 on 2026-08-30, Session 140: six in `tests/test_snag_claims.py::TestTheReviewSlotCollisionCheck` for `SNAG-SCHED-002` and fourteen in the new `TestTheReviewChainDrainCheck` for `SNAG-SCHED-003`, none retired. Eleven mutations driven, each red on exactly the intended tests — and **one passed against deliberately broken code**: replacing the majority rule with unanimity survived, because the specimen for *"one slot inside is enough"* had that slot at **6 of 6**, a reading a majority rule and a unanimity rule agree about, so it witnessed neither; it is **4 of 6** now with a boundary test at exactly half. A second guard had to be strengthened before it was driven — the threshold pin compared the detail against `get_config()`, which passes just as well over a hard-coded `25` while the shipped threshold happens to be 25, so it **moves** the threshold and requires the reading to move with it: a value asserted where provenance was meant, for the third time in this file. **The row this replaces read 3107 and the tree collected 3160 at HEAD** — measured by stashing before a line was edited, so the 53-test gap is four sittings of additions that never reached this cell: `SNAG-ESTATE-008`'s shape in this table's own cell for the **third** time, and the reason the arithmetic is carried rather than the total alone. Previously 3107 backend + tray (3079 + 33 − 5 on 2026-08-30, Session 136: 26 in the new `tests/test_config_keys.py`, 4 in `tests/test_reload.py` and 5 in `tests/test_snag_claims.py::TestTheTraySectionCheck`; **five retired** — `TestTheConfigExtrasCheck`, whose check retired with `SNAG-CFG-004`. Twelve mutations driven, each red on the tests about its own rule, and **two passed against deliberately broken code first**: the subtree-exemption mutation changed nothing because `notifications.tray` is not itself in `FOREIGN_KEYS`, so the faithful version had to replace the constant *and* the matcher; and adding `ConfigDict(extra="forbid")` to a config model gave a **collection error** rather than a red test, because that name is not imported in that module — a stand-in that cannot compile is silence wearing a result. Baseline taken by running, not by reading. Previously 3079 backend + tray (3070 + 10 − 1 on 2026-08-30, Session 135: five in `tests/test_config_defaults.py::TestTheVacatedReviewLeavesStayGone` and five in `tests/test_snag_claims.py::TestTheConfigExtrasCheck`; **one retired** — `test_review_schedule_holds_and_is_refuted_by_a_reader`, which drove the check that retired with `SNAG-CFG-002`. Nine mutations driven, each red on exactly one intended test. **The row this replaces read 3018 and the tree collected 3070 at HEAD** — measured before a line was edited, so the 52-test gap is four sessions of additions that never reached this cell: `SNAG-ESTATE-008`'s shape in this table's own cell for the second time, which is why the arithmetic is carried and not the total alone. The gap is *why* the baseline is taken by running rather than by reading — had 3018 been trusted, `baseline + added == total` would have reported a clobber that did not happen. Previously 3018 backend + tray (3017 + 1 on 2026-08-30, Session 130: one leak guard in `tests/test_desktop_store_live.py`, none retired — counted by stashing to HEAD and re-collecting, 3017 → 3018. **The six reds are gone and no code changed to remove them**: `SNAG-TRAY-010` was the drive leaving `dnd_manager` reading the real wall clock, so the file was red inside the shipped `23:00 → 07:00` window and green outside it — Session 129 ran at 05:27. Three mutations driven, each red on exactly one intended guard, and the third found the drive **erroring** rather than failing at a different gate, which takes the premise test down before it can name the cause. Previously 3017 backend + tray (2984 + 33 on 2026-08-30, Session 129: all 33 in `tests/test_estate_judgements.py` for the `wiring` family, none retired. Counted by stashing to HEAD and re-collecting — 2984 → 3017 in the tree and 90 → 123 in the file, both deltas 33, which is the only arithmetic that can witness a clobber. **Twelve mutations driven and twelve killed, one of them only after the test was strengthened**: the `code`-is-never-read test asserted a true premise and a true consequence and could distinguish nothing, because the recorded findings carry no `code` at all, so a code-reading judge agrees with a detail-reading one by accident — a constant observation is not evidence unless something in the population would have forced a different one. **Six are red and none of them are this sitting's**: `tests/test_desktop_store_live.py`'s adoption drive fails at HEAD too, verified by stashing, with its own premise test passing and no leaked probe rows in `alerts` or `desktop_notifications` — filed as `SNAG-TRAY-010` rather than fixed here. Previously 2984 backend + tray (2971 + 13 on 2026-08-29, Session 128: 5 in `tests/test_unit_ports.py`, 5 in `tests/test_estate_judgements.py` and 3 in `tests/test_snag_claims.py`, none retired — one existing test **inverted** rather than deleted, because it pinned the check limb this sitting removed. Ten mutations driven, each red on exactly one intended test, and **one falsification passed against deliberately broken code**: the missing-key test drove a blob carrying no `ok` either, so the `ok` gate returned before the branch it names was reached and the mutation survived; it asserts the right value for the wrong reason until a successful-sweep-with-no-key specimen isolates it. **The row this replaces read 2937 and the tree collected 2971** — measured by stashing to HEAD and re-collecting rather than trusting the green, since `baseline + added == total` is the only arithmetic that can witness a clobber; the 34-row gap is `SNAG-ESTATE-008`'s shape in this table's own cell, so the figure here is now the measured one. Previously 2937 backend + tray (2899 + 38 on 2026-08-29, Session 126: 26 in `tests/test_failure_replay.py`, 5 in the new `tests/test_failure_replay_live.py` and 7 unit-file guards in `tests/test_systemd_units.py`, none retired. Eleven mutations driven, each red on exactly one intended test — and **one falsification passed against deliberately broken code, in the harness rather than the subject**: the stand-in notification server printed `claimed` and owned nothing a millisecond later, because a `dbus.service.BusName` held only in a local is garbage-collected on return, so the wait reported `False` after a full budget and that read as a verdict about the module. The first repair was insufficient the same way — it asserted the stand-in had *said* `claimed`, which the mutation satisfies. The premise asks the **bus** with `busctl` now, independent of both the subject and the harness, and the mutation fails naming the harness. Session 125's trap was avoided by construction: a guard mutated to refuse everything turns three live tests red and skips none. The count was verified by arithmetic against the baseline rather than by the suite being green. Previously 2886 + 13 on 2026-08-29, Session 125: six static guards in `tests/test_systemd_units.py` and seven live ones in the new `tests/test_notify_guard_live.py`, none retired. Eight mutations driven, each red on exactly one intended test — and **one passed against deliberately broken code**: a guard mutated to refuse everything left `test_it_admits_the_live_bus` *skipping* rather than failing, because its own skip predicate asked the guard under test whether a live notification server existed. A control a broken subject can switch off is not a control; it asks `busctl` directly now, and re-driven the mutation turns it red. The count was verified by arithmetic against a stashed HEAD rather than by the suite being green. Previously 2872 + 14 on 2026-08-29, Session 124: `TestTheReloadCoherenceCheck`'s thirteen members in `tests/test_snag_claims.py` and the specimen-does-not-install pin in `tests/test_config_defaults.py`, none retired. Nine mutations driven, each red on exactly one intended test — and **one passed against deliberately broken code**: reading the installed-witness back from the specimen instead of the singleton is the same number whenever the reload installs, and the surviving mutation named the missing case, a reload that reports success and installs nothing. Four of the stand-ins had to be rewritten to call through to the real drive first, because a stand-in that reports a verdict without installing the configuration models no fix at all. Previously 2869 + 3 on 2026-08-29, Session 123: `TestTheDuplicateIngestCheck`'s three new members in `tests/test_snag_claims.py` — the verdict keyed on the entry's narrow key, a divergently-parsed duplicate named rather than silent, and the record identity asserted at the statement because today both keys agree over 235,230 rows. None retired; the four existing members were re-driven at a fourth `query_one` call. Four mutations, each red on one intended test, and one of them passed against broken code first time — the equal-count case was uncovered. Previously 2863 + 6 on 2026-08-29, Session 122: `TestACutTitleStaysAnIdentity` in `tests/test_log_alert_dedup.py` and the estate parser's new raise shape in `tests/test_snag_claims.py`, none retired — one falsified against the pre-fix title and four against mutations of the fix, because a test that passes against the broken code is a control over the fix's failure modes rather than over the defect's. Previously 2844 + 19 on 2026-08-29, Session 120: the derived movement line and the closure-aware banner reader in `tests/test_snag_claims.py`, none retired — nine mutations driven, each red on the intended test. Previously 2838 + 6 on 2026-08-28, Session 119: the reminder-ceiling guard in `tests/test_config_defaults.py`, none retired. **This row was a session stale when that was written** — it read 2832 while Session 117's block read 2838, so the row and the block disagreed about the same figure in one file, which is `SNAG-ESTATE-008`'s shape and the reason the arithmetic is carried rather than the total alone. Previously: 2801 + 53 − 22 on 2026-08-28 for `SNAG-LOG-008`, then 2832 + 26 − 20 for Session 117's `SNAG-ESTATE-010`.))))))))))))))* 
| CI | 🟢 Complete | GitHub Actions: ruff + mypy-clean codebase + full pytest (headless Qt) |
| LLM | 🟢 Complete | llama.cpp (llama-server :8081, OpenAI-compatible API) — migrated from Ollama 2026-07-24 |
| Frontend | 🔴 Retired | Web UI died with PA (2026-07-24). The PyQt6 tray dashboard is now the only UI — see ideas.md for rebuilding it in Alfred's Nuxt frontend |

---

## Recently Completed

### Session 565 — the push gate runs in parallel (2026-12-27)

- The push's `not box` half runs in eight parts at once, 95 s where it
  took 451 s (`ed2a602`, `tests/blind_parts.py`). A part that dies, or a
  test that does not run exactly once, fails the push.

### Session 564 — the slowest test file can be split (2026-12-27)

- `tests/test_snag_claims.py` passes in parts and in any order
  (`80e782b`, `SNAG-TEST-028`). The push itself was split by
  Session 565.

### Session 563 — a rebuild in a deploy no longer pages the phone (2026-12-27)

- A service that stops answering while `alfred-live.service` deploys reads
  `degraded`, not `unreachable` (`334b536`, `SNAG-SVC-011`). A unit that
  has `failed`, or one down before the deploy, still pages at once.

### Session 561 — a crashed launcher is excused only by its own row (2026-12-26)

- A run row written after the session launcher exited no longer turns
  its critical down to `degraded` (`5d2a654`, `SNAG-SVC-010`).

### Session 559 — the deploy line names only what waits on a merge (2026-12-25)

- After a branch switch, the deploy check no longer names a work-folder
  file the live folder already holds (`e4e59fe`, `SNAG-SYSD-013`).

### Session 558 — a re-linked settings file is not a disagreement (2026-12-25)

- Re-linking `settings.json` between two estate audits no longer opens
  a warning; the comparison waits for the next audit (`c1b05aa`,
  `SNAG-CFG-009`).

### Session 556 — the monitor says when it cannot see (2026-12-25)

- One warning, "Monitor cannot read job state", when a job's state has
  gone unread three checks in a row (`ea55728`).

### Session 555 — three more file counts are the real totals (2026-12-25)

- Empty folders, similar folders and stale files read 3,539, 3,813 and
  187,975 where every scan had stored 200, 100 and 500 (`c65f64f`,
  `SNAG-FILES-005`).

### Session 554 — PostgreSQL by its local socket (2026-12-25)

- The daemon, the migrations and the suite connect at
  `/run/postgresql`, not over TCP on localhost, so the `trust` lines can
  leave `pg_hba.conf` (`cd0fcb5`). The push's blinded half hides the
  socket too.

### Session 553 — the advice names a failed run whose state was reset (2026-12-25)

- `GET /api/services/actions` lists a `timer_failed` row for a timer
  whose failed run systemd was told to forget, as the status already did
  (`fe7b2d4`, `1d741e0`, `SNAG-SVC-009`).

### Session 552 — no test sits out both push halves (2026-12-25)

- 113 tests that skip without the database, the estate or the installed
  units carry the `box` mark, so the push runs them: 240 where it ran
  124. The blinded half now refuses a new one (`e2f02c1`,
  `SNAG-TEST-023`).

### Session 531 — the disk at 84 %, read and listed; the risk title fixed (2026-12-15)

- What grew `/` from 68.4 % on 2026-08-06, by the weekly reviews' own
  readings, and a dry-run list of what to free, largest first:
  `docs/review/2026-12-15-disk-what-grew-and-what-to-free.md`. One
  step stays unattributed: about 138 GB in the week to 2026-08-17, of
  which 22 GB of files survive. Deleting stays the owner's.
- `GET /api/files/actions` titled its first action "Disk crosses 80%
  soon" on a disk past 80 %; the title and the weekly digest's sentence
  now follow the projection's state (`d71e888`). It touches
  `sysadmin/files/**`, an enforced path; the owner merged it as pull
  request #76 (`4e82bfb`), live and read back the same day.
- Found and left: `SNAG-FILES-006` (nested folders counted twice, 2.6
  GB), `-007` (the duplicate plan's cap picks near-empty operations)
  and `-008` (trash and archive free nothing until the Trash is
  emptied).

### Session 530 — the launcher's double page, quietened (2026-12-14)

- A set-time run that systemd would not start paged twice: its `failed`
  row through phone item 4 and the launcher's exit 1 through the timer
  check. The launcher's entry declares `failure_paged_by:
  session_runs`; its check reads `degraded` when the last firing ended
  a paging row without starting it, and stays `critical` otherwise.

### Session 527 — estate-manager's live folder, read (2026-12-14)

- `snag_claims` and four test files read estate-manager's code from
  `~/.local/share/estate-manager-live`, the tree its API runs from,
  rather than its work folder; estate-lib already came from there.
  Seven constants in all, two of them found by the sweep.

### Session 525 — the Alfred update window (2026-12-14)

- `updated_by: alfred-live.service` on Alfred's five entries: an
  inactive Alfred timer reads `degraded` while the unit runs, and the
  `auto_restart` on `alfred` and `alfred-frontend` is held. By-hand
  deploys (23 of 24 since 2026-12-05) are not seen until Alfred deploys
  through the unit, the owner's pick; asked as `1900f73d`. Alfred has
  since 2026-12-15, with none by hand by 2026-12-26 (Session 562).

### Session 521 — the true duplicate figure is stored (2026-12-13)

- Pull request #60 merged by the owner as `01c9292` and moved live at
  19:09:48. The first scan after it, at 19:13:22, stored a top-50 sum
  of 5,975 MB, matching the branch's drive, with all 50 groups keyed by
  full-content SHA-256; `/api/files/actions` reads "frees at least
  5.8 GB", against 7.9 GB on 2026-11-12. The run took 154 s, against
  116 to 146 s before. `SNAG-FILES-003` closed.
- The full read near cold: 27.4 s, against 9.2 s warm by one script.

### Session 520 — the scan's duplicates are true copies, merge pending (2026-12-13)

- `SNAG-FILES-003` built in `95f1d59`, pull request #60, which waits
  on the owner (`sysadmin/files/**` is an enforced path). The scan
  confirms each fingerprint group by full content and splits it by
  inode, and skips symlinks.
- Priced first: 19.8 GB of full reads, 18 s warm, at least daily.
  Driven from the branch, the stored top 50 sum to 5,975 MB against
  7,011 MB pre-fix. `SNAG-FILES-004` opened: the group count reads 200.

### Session 517 — a journal flood has a row of its own (2026-12-13)

- `SNAG-LOG-023` closed: the sysadmin agent now raises `Journal flood
  from <identifier>` at `warning` when one `SYSLOG_IDENTIFIER` writes
  250,000 lines or more in an hour, and resolves the row when it stops
  (`sysadmin/monitor/journal_horizon.py`, rules 5 and 6).
- Measured first, over the whole retained journal (2026-12-05 02:49 to
  2026-12-13 14:00, 16.2 M lines, 159 identifiers), as a trailing hour
  at every five-minute poll: Steam peaked at 682,662 and venture's
  `llama-server` (`venture-chat-large.service`) at 112,538. Every other
  identifier stayed under 3,400 in any clock hour. Steam crossed the
  line 25 to 110 minutes into each of its four floods.
- `llama-server` wrote 2.6 M lines in those eight days, about a sixth
  of the journal, a prompt-cache dump on every request of its nightly
  run. Under the line, so no row; a task in `tasks.md`, Session 517.

### Session 512 — the Steam drop-in, corrected and checked (2026-12-13)

- The owner placed the drop-in and reopened Steam at 05:52:59 UTC. It
  loaded and Steam's logger was skipped, but the unit stored 146 lines
  in five minutes on a journal stream that Steam's container launcher
  `pressure-vessel-wrap` opens when it finds standard error on
  `/dev/null`. 28 were the web helper's, the flood's source.
- On the real launcher, with a shell in place of the Steam client, the
  file as placed stored 200 of 400 lines, the launcher's own switch
  `SRT_LOG_TO_JOURNAL=0` changed nothing, and `file:/dev/zero` for
  both outputs stored 0 of 400, twice.
- The owner placed the corrected file and reopened Steam at 06:54:20
  UTC. Standard error of the Steam client and of every web helper
  reads `/dev/zero`, and the unit stored 0 lines in its first 64
  seconds, against 112 in 33 seconds on the first file.
- Not read on a flood day: the flood came on four of the eight days
  measured, so a later reading is a row in `tasks.md`, Session 512.

### Session 508 — `llama-server degraded` follows Deadlock (2026-12-12)

- The Alerts paragraph now accounts for `llama-server degraded`. By
  the time this sitting measured it, the row had closed on its own,
  opened again at 13:14 UTC and closed again at 14:24.
- Every eviction row since `game_spans` began on 2026-11-12, 10 of 10,
  opened while Deadlock was running, measured by joining each row's
  `created_at` to the game spans covering it with no margin.
- Found and left: a `critical` row for this repository's scheduled
  session, which failed at `uv sync` on a doubled path, and
  alfred-glance's report of `/` full at 11:05. Both are rows in
  `tasks.md`, Session 508.

### Session 511 — the owner ruled on the Steam flood (2026-12-12)

- The flood is not only overnight: 367,206 lines in the 17:00 hour on
  2026-12-12. Lines a day: 4.6 M on the 5th, 5.5 M on the 6th, near
  none the 7th to the 10th, 2.1 M on the 11th.
- On a stand-in transient unit, a template drop-in loads, but
  `LogRateLimit*` and `LogLevelMax` are ignored for a user unit, and
  null output alone does not stop Steam's logger, which opens a journal
  stream of its own. `STEAM_RUNTIME_LOGGER=0`, which `steam.sh` reads
  to skip the logger, with null output stored 0 of 200 lines.
- The owner picked that drop-in. It is his to place; until he does, the
  flood continues and `Short journal window` opens and closes on its
  own (`tasks.md`, Session 511).

### Session 507 — the short journal window was Steam's (2026-12-11)

- `Short journal window` opened at 08:15 UTC on 2026-12-11 (6.6 days
  against the 7-day floor) and **closed at 17:47:39 by ageing, not by a
  fix**: the journal's oldest record stayed at 2026-12-04 17:45:37, so
  the window passed 7.0 days on its own. It reopens when the next flood
  makes journald vacuum again.
- **The cause is Steam's web helper.** It logs one line,
  `eglGetMscRateANGLE: glXGetMscRateOML failed`, about 600,000 times an
  hour, under the `steam` identifier in its `app-steam@….service`
  user unit: 13,396,653 lines from 2026-12-04 to 2026-12-11. It ran
  overnight on three nights: 23:00 on the 4th to about 11:00 on the
  5th, 23:00 on the 5th to about 10:00 on the 6th, and 00:00 to about
  08:15 on the 11th. What starts it is not established; powerdevil's
  display events do not line up with its start or end.
- Measured from the journal files' own headers, deduplicated by path:
  the user files whose first record falls on the 5th and 6th hold
  5.59 M entries each, 64 of the 90 files. Steam wrote 5.45 M and
  5.53 M lines on those days. Each of those days took 32 files of about
  92 MB, roughly 2.9 GB or a third of journald's 8G cap (set by Session
  416 for a window near 30 days); the 9th, a quiet day, took 4.
- Stopping it is the owner's call (`tasks.md`, Session 507).
  `LogFilterPatterns=` cannot do it: `systemd.exec(5)` says it works
  only in system services, and Steam is a per-user one.

### Session 498 — the deploy check reads the live folder (2026-12-08)

- `sysadmin-check-claims`' deploy line sweeps the folder
  `sysadmin.service` names as its `WorkingDirectory`, not the work
  folder, so a branch edit no longer reads as a restart owed.

### Session 484 — phone item 4: a failed, hung or out-of-usage scheduled session pages (2026-12-06)

- The estate judge reads `GET :8400/api/estate/sessions/runs` and raises
  one `critical` per such run, `kind: "scheduled-session"` on the bus,
  held 22 hours. Built in the working-week freeze exception.

### Session 437 — the freeze is declared in the manifest (2026-11-04)

- `.project.yaml` carries `freeze:` (1.0, since 2026-10-30, until
  2027-02-01), which estate-manager's board publishes per project.

### Session 436 — the blinded push half hides the rest of the box (2026-11-03)

- The pre-push gate's non-box half now also hides the Claude settings,
  the unit files, `systemctl --user` and the journal, so a test reading
  them without the `box` mark fails at push (`SNAG-TEST-020`).

### Session 429 — the journal-head helper loses its unrun assert (2026-10-26)

- The registry tests read the journal's oldest record with
  `journalctl -n +1`, so the guard gate no longer reports a type-check
  assert that runs only after an empty journal read.

### Session 424 — a failed GPU recovery opens a critical row (2026-10-26)

- `GPU Recovery Failed` is a declared signature opening at `critical`,
  so it clears the MQTT gate and reaches the phone through
  alfred-glance. The reset's own row still takes the hang's fragments.

### Session 422 — the retention skip is declared to the guard gate (2026-10-24)

- The scan-timer test's sum and assert carry `may-not-turn` and
  `may-not-evaluate` declarations, so postflight's vacuous-guard gate
  passes while the journal has rotated the timer's lines out
  (`SNAG-TEST-021`).

### Session 419 — the push gate runs the non-box half blind (2026-10-24)

- The pre-push gate runs `-m "not box"` in a network namespace with no
  database, as GitHub does, so a missing `box` mark fails at push
  (`SNAG-TEST-019`'s cause). Residue: `SNAG-TEST-020`, fixed by
  Session 436.

### Session 417 — CI deselects the nudge family's live half (2026-10-24)

- `TestTheRealBlockDeclaresTheNudgeFamily` carries the `box` mark, so
  GitHub CI, which has no database, no longer runs it (`SNAG-TEST-019`).

### Session 416 — journald's cap is 8G (2026-10-24)

- On the owner's ruling, `/etc/systemd/journald.conf.d/size.conf` sets
  `SystemMaxUse=8G` in place of the 4G default; journald restarted at
  11:52:22. The window should settle near 30 days rather than 15.

### Session 415 — the journal's window is watched (2026-10-23)

- The sysadmin agent raises `Short journal window` when the journal's
  oldest record is under 7 days old, and `Core dump loop in <exe>` when
  one executable dumps core 10 times in an hour. Both are `warning` and
  resolve their own rows. Code in `07e0e7e`, tests in `3581299`; the
  first live run raised the window row at 3.41 days.

### Session 413 — a journal premise skips on retention (2026-10-23)

- `SNAG-LOG-022` closed. Three live tests in
  `tests/test_services_registry.py` failed the push because the user
  journal no longer held the records they read. They now skip when those
  records predate the journal's oldest retained record (`a3aeb4b`).

### Session 408 — the blip row reads the service's own log (2026-10-22)

- `SNAG-SVC-001` closed on the owner's ruling for evidence. The
  `check_interval` row no longer argues from the blip count alone: it
  reads the service's error lines within 60 s of each one-check blip and
  says either leave the check alone (a fault at a blip) or the check is
  the suspect (quiet at every blip). Its check retired (`d604dfd`). No
  service is blip-shaped today, so the live route is unchanged.

### Session 407 — the quotation instrument matches tokens (2026-10-22)

- `SNAG-ESTATE-012`'s check read `mismatch` because a live alert title,
  `estate-manager-audit-timer`, held the specimen's `estate-manager` as a
  substring. Both drives now compare token sets (`a68ab33`); its two red
  tests pass. Three journal-premise tests stay red: `SNAG-LOG-022`.

### Session 406 — the preflight reads only `## Scheduled action` (2026-10-22)

- The preflight's awk took the first `##` heading containing
  "scheduled", so with no scheduled section it printed Session 392's
  block as scheduled actions. It now matches the heading whole
  (`622cd92`), and two tests run the script's own awk on forged
  handoffs.

### Session 404 — venture-embed stops declaring holds_vram (2026-10-21)

- `SNAG-GPU-008` closed. venture-assistant made `venture-embed`
  CPU-only at every start with `-dev none` on 2026-10-17, so a card
  reset can no longer reach it, and its `holds_vram` declaration went.
  Kept, it would have read `degraded` after every reset. Live since the
  17:40 restart.

### Session 403 — the route's condense pass waits out its own first pass (2026-10-21)

- `SNAG-GPU-007` closed. On the three review routes the second,
  shorter pass was refused by the GPU gate, which read the first pass
  still on the card, so the prose was trimmed. The condense call now
  waits up to 1 s for that tail to drain. Live: 0 of 5 second calls
  answered before, 5 of 5 after. Live since the 16:53 restart.

### Session 400 — the advice reads stream in partitions (2026-10-21)

- `SNAG-SVC-008` closed. `/api/services/actions` and `/reliability`
  read their rows a batch at a time, so the worker thread gives the
  GIL back between batches. A concurrent request behind `/actions`
  waited up to 0.66 s and now waits up to 0.35 s. Live from the next
  daemon restart.

### Session 398 — a run of an agent already running is declined (2026-10-21)

- `SNAG-AGENT-014` closed. A manual scan could overlap the scheduled
  run of the same agent, and since migration 019 a fault both raised
  failed the second run. `BaseAgent.run` now declines a run while one of
  the same agent is in progress. Live from the next daemon restart.

### Session 396 — the roll-up sat unread five days, not eight (2026-10-21)

- `SNAG-DOCS-033` closed. Twelve docstrings and documents said the
  unmonitored-units alert sat unread eight days, which was the restart
  loop's age. The database holds the alert open five days, from the
  detector's first run, so they say five now.

### Session 395 — the idle-queue assert is declared (2026-10-21)

- `SNAG-TEST-017` closed. The live arbiter test's idle-only assert now
  declares why it skips while a GPU lease is held, and names the
  recorded test that checks the same predicate every run. It was the
  last open entry of the three the vacuous-guard gate had raised.

### Session 391 — the API token is a systemd credential (2026-10-20)

- `SNAG-API-005` closed. The bearer token arrives by `LoadCredential=`
  as the broker password does, since `config.yaml` is public, and the
  tray sends systemd's delivered copy to the daemon only. Probed live:
  401 without it, 200 with it. Its limit, that the owner's own processes
  can read it, is `SNAG-API-006`.

### Session 374 — on 7.2.9 the card sleeps, and the screens did not come back (2026-10-15)

- The unclean power-off at 2026-10-14 05:41 was not a hang. The card
  had slept all night with Steam quit; it woke at 05:19:10, no DP
  monitor reconnected, and the owner pressed and then held the power
  key. 7.2.7 never let the card sleep (0 resumes in a week); 7.2.9
  does (1,797 in one boot). Session 349's "where the card never
  sleeps" below held only until that upgrade. Pinning the card awake
  with a udev rule is the owner's step (tasks.md, Session 374).

### Session 368 — an empty database reaches head by the chain (2026-10-14)

- `tests/test_schema_build.py` is contract §2.7's test: a scratch
  database built from empty by `alembic upgrade head`, at the packaged
  head by `schema_status`, 0 drift against the models, then dropped.
  Skips without PostgreSQL, so CI does not run it yet.

### Session 356 — a web page can no longer fire the monitor's actions (2026-10-10)

- `require_auth` refuses with 403 a request whose `Origin` is set and
  not in `service.cors_origins`, on all 13 mutating routes, with or
  without a token. This closes the cross-site half of `SNAG-API-005`.
  The token half (`LoadCredential=`) is still open.
- Live since the owner's restart at 2026-10-10 16:52:34.

### Session 349 — the dGPU hunt is closed: 7.2 keeps the card awake (2026-10-08)

- One `linux-lts` night (6.18.55) with Steam quit: the card was
  suspended in 551 of 657 minutes, so the 7.2 kernel is what holds it
  awake. But at its two morning resumes no DP monitor reconnected (they
  woke to their logo, then black) and the owner hard-reset the box. The
  owner ruled on 2026-10-08 to close the hunt: the box stays on 7.2,
  where the card never sleeps and the screens always wake.

_Sessions 10–344 are in [archive/status_completed_2026-10-19.md](archive/status_completed_2026-10-19.md); Sessions 1–9 in [archive/completed_2026-03-23.md](archive/completed_2026-03-23.md)._

---

## Notes

- Port 8500 (overridden from spec's 8100)
- Schema isolation: sysadmin.alembic_version avoids collision with PA

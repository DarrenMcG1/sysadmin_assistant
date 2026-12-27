# STATUS.md Opening Block Archive — the rows closed by 2026-12-27

Paragraphs moved out of [STATUS.md](../STATUS.md)'s opening block by
Session 566, unedited, because every alert they explain has closed. A
figure below is what was true when its paragraph was written.

What came after them:

- The estate's next scheduled run here, at 18:00 UTC on 2026-12-19,
  passed its setup and merged pull request #92, so Session 509's path fix
  holds. The run of 2026-12-27 merged too (#129).
- `Unusual disk / usage` closed at 02:40 UTC on 2026-12-25. `/` read
  76.5 % at 20:10 UTC on 2026-12-27, under its 80 % warning line. Part of
  the drop was one step of 44 GiB between 12:27 and 12:32 UTC on
  2026-12-24; what freed it was still not measured.

---

`Scheduled session failed: sysadmin-assistant (b8446709)`, at
`critical`, closed on its own at 10:00 UTC on 2026-12-13. It opened at 11:55 UTC on 2026-12-12 for the estate's
scheduled run of this repository, which failed at its first setup
step, `uv sync --all-extras --frozen`, at 11:30 UTC. `pyproject.toml`
named estate-lib by a path relative to the work folder, which does not
resolve from the run's clone four levels under the home folder.
Session 509 made the path absolute (`6732972`), and the same sync
passed in a fresh clone. The row closed 22 hours after the run
ended, as `judge_session_runs` keeps it. The
next scheduled run here, no earlier than 11:30 on 2026-12-19, is the
first real test of the fix.

`Unusual disk / usage` opened at 14:17 UTC on 2026-12-24 because `/`
had dropped: 75.9 % against a seven-day mean of 84.1 %. What freed the
space was not measured. `High disk usage on /` had closed at 12:27 UTC
that day; it opened at 11:29:47 UTC on 2026-12-12, with `/`
at 85.6 %, after `/` filled that morning (below). The one before it
opened at 12:34 UTC on 2026-11-09 with `/` at 80.1 %, against a
warning line of 80 %. A World of Warcraft install under
`~/Games/battlenet` wrote about 75 GB between 16:24 on 2026-11-04 and
02:54 the next morning, taking `/` from 76 % to 81 %. The row has
opened three times from 2026-11-05 and closed twice, and it stayed
open from 2026-11-09 to 05:04 UTC on 2026-12-12, when the critical
row replaced it, because `/` kept climbing, from
79.9 % that day to 87.0 % on 2026-11-26. Session 463 measured what
fills it: pgBackRest's WAL archive in `/var/lib/pgbackrest`. That
directory is unreadable to this user, so the figure is inferred: `du`
sees 76 GiB less than `df`. PostgreSQL wrote about 177 GB of WAL from
02:02 on 2026-11-22 to 07:50 on 2026-11-26, nearly all of it
full-page images. The cluster's lifetime update counter puts 422 M
row updates in the `venture` database, against under 5 M in any
other. The archive is cut back each Sunday at about 02:03, when a new
full backup expires the set from a fortnight before: −37.7 GiB on
2026-11-22. A Stable Diffusion install of 25 GiB on 2026-11-23 is the
one-off step. So the line is a sawtooth, and the straight-line date
of 2026-12-02 was wrong. `/` peaked at 87.7 % at 22:13 UTC on
2026-11-28 (88.4 % was predicted) and fell to 84.3 % when Sunday's
full backup expired 2026-11-15's set at 02:05:45 UTC on 2026-11-29.
Session 463 predicted a peak near 85 % before Sunday 2026-12-06, from
about 1.9 GiB a day of growth. The measured peak was 87.0 %, at
16:45 UTC on 2026-12-05: `/` grew about 7 GB a day from 84.2 % on
2026-11-29, and what filled it was not measured. Sunday's full backup
took it to 84.4 % between 02:00 and 02:10 UTC on 2026-12-06, and it
read 84.9 % at 11:34 UTC on 2026-12-07.

**`/` filled twice on 2026-12-12, both times by Steam** (Session 510,
Steam's `logs/content_log.txt` read against `resource_snapshots`,
whose `used_gb` is GiB). At 04:52:58 UTC Steam's scheduled update of
Baldur's Gate 3, unplayed since May 2025, found the game's files
missing and downloaded all of it again: 155,606,497,931 bytes staged,
exactly the 144.9 GiB `/` gained by 05:14, from 86.4 % to 95.8 %. At
10:35:46 an update of Path of Exile 2 staged a whole 135 GB copy
beside the 144 GiB install (Steam's *Single File Mode*). `/` read
100.0 %, 0.5 GiB free, from 10:54 to 11:04, Steam's writes failed with
`errno 28` (no space left) from 10:50:41, and alfred-glance's Gradle
run failed on the same full disk at 11:05. Between 11:04:47 and
11:09:47 `/` lost 155.2 GiB. The Baldur's Gate 3 folder is gone,
`steamapps/common` last changed at 11:07:57, the game's Steam manifest
was left as it was (so Steam did not uninstall it), and the Trash
holds nothing of it. Filelight, KDE's disk-usage map, was open from
11:07:45 to 11:10:25. So the owner deleted the folder by hand, most
likely from Filelight: inferred, not measured. About 10 GiB of that
drop is not accounted for; Steam re-requested 11,789 MB of Path of
Exile 2's partial download when it resumed at 11:08:56, which may be
part of it. Path of Exile 2's commit at 11:26:50 deleted the old copy:
−84.4 GiB by 11:29, to 85.6 %.

**The morning's first fill was armed four times over, until the owner
uninstalled them.** Four Steam
manifests still read installed (`StateFlags 4`) for folders that are
gone or empty: Baldur's Gate 3 (144.9 GiB), Oblivion Remastered
(119.2), Total War: Warhammer III (84.3) and Armored Core VI (60.5),
408.9 GiB against about 220 GiB free. A patch to any of them made
Steam download the whole game again, as at 04:52. The owner
uninstalled all four in Steam the same evening, which removed the
manifests; a sweep of every manifest against its folder then found
none missing or empty, with 231 GiB free.
Clearing the disk is the owner's choice, not this repository's.

# The disk at 84 %: what grew, and what to free (2026-12-15)

Session 531, on the owner's pick of the disk
(`docs/conventions/leans/2026-12-15-eighth-work-after-the-freeze.md`).
Nothing was deleted. Every size below was read on 2026-12-15 between
08:00 and 08:45 UTC. Folder sizes are `du`'s, in decimal GB. Steam
sizes come from each game's `SizeOnDisk`. Per-file names from
`~/Downloads` are left out of this public tree on purpose.

## Where it stands

- `/` is 83.8 % full by `df`: 1,391 GB used, 269 GB free. The warning
  line is 80 % and the critical line 90 %.
- To get under 80 %, about 63 GB must go.
- **What bites is a Steam restage at the top of the week's
  sawtooth.** A big Path of Exile 2 patch stages a second copy of
  about 135 GB beside the install, as on 2026-12-12. Add to that the
  weekly pgBackRest sawtooth: the backup archive grows 40 to 50 GB
  through the week and falls back each Sunday at about 02:03 UTC.
  That is about 185 GB at once.
- **The target is about 82 GB freed, to just under 79 %.** Then one
  such restage at a sawtooth peak stays under the 90 % critical line.
  At today's 269 GB free, it would reach about 95 % without filling.
- The worse case of 2026-12-12 is not armed today. That day also had
  a 155 GB full reinstall, because a game's folder had been deleted
  while Steam's manifest still read installed. A sweep on 2026-12-15
  of every Steam manifest against its folder found none missing or
  empty.

## What grew since August

Read from the weekly disk reviews' `current_percent`
(`sysadmin.disk_reviews.stats`). Under each step is the session that
attributed it. `resource_snapshots` only goes back to 2026-09-16, so
the August step cannot be timed more closely than one week.

| Week to | `/` | What moved it |
|---|---|---|
| 2026-08-06 | 68.4 % | — |
| 2026-08-17 | 77.2 % | **Not attributed.** About 148 GB in the week (8.9 points of 1,660 GB). Only 22 GB of the files born 6–18 August still exist: a 14.3 GB model file born on 08-06 and 6.2 GB under Steam. The rest has since gone. It followed the late-July cleanup (94.8 % to 61.5 % on 2026-07-27, `docs/design/files.md`), so games reinstalled after it are the likely cause, but nothing on the box dates it. |
| 2026-08-31 | 80.7 % | Slow growth, past the warning line on 08-31. |
| 2026-09-28 | 92.6 % | Path of Exile 2 installed, +142 GB on 2026-09-22 (Session 364). |
| 2026-10-12 | 88.6 % | pgBackRest expired a backup set, −116 GB on 2026-10-11 (Session 364). |
| 2026-11-02 | 75.7 % | Steam churn, not attributed week by week. |
| 2026-11-09 | 80.1 % | A World of Warcraft install wrote about 75 GB on 4–5 November (`STATUS.md`). |
| 2026-11-30 | 84.6 % | The WAL archive sawtooth (Session 463). The `venture` database's row updates, nearly all of it full-page images. Plus a 25 GiB Stable Diffusion install on 11-23. |
| 2026-12-12 | 100 % twice | Steam re-downloaded Baldur's Gate 3 whole, then staged a second copy of Path of Exile 2. The Baldur's Gate 3 folder was deleted by hand at about 11:08, which is inferred, not measured (Session 510, `STATUS.md`). |
| 2026-12-14 | 83.5 % | — |

**The bite.** The stored record holds one fill day since November,
2026-12-12. `/` sat at 90 % or more from 05:04 to 11:24 UTC, and at
100 % from 10:54 to 11:04. The journal has 108 disk-full lines that
day and none on any other day since its oldest line, 03:49 UTC on
2026-12-05. That morning, Steam's
writes failed. Syncthing stopped its `notes` folder. An estate session
could not save its transcript. alfred-glance's Gradle build failed. If
the owner saw other bites, they were not `/` filling.

**What fills it now.** Steam's library is the part that jumps. The
backup archive is the part that climbs:

| Holder | Size | Note |
|---|---|---|
| Steam (`~/.local/share/Steam`) | 586 GB | Games 507 GB. Shader cache 39 GB, Deadlock's 22 of it. Proton prefixes 18 GB. |
| Projects (`~/projects`) | 122 GB | Includes the dependency folders below. |
| Battle.net prefix (`~/Games/battlenet`) | 104 GB | World of Warcraft 49, Diablo II Resurrected 28, StarCraft II 26. |
| `~/.cache` | 84 GB | Hugging Face 36, Spotify 23, pip 6.6, yay 4.0. |
| `~/models` | 51 GB | Five GGUF files. |
| Unreadable to this user | 49 GiB | `df` against allocated `du`. PostgreSQL's databases are 3.8 GiB, so pgBackRest's repository is at most 45 GiB, two days after Sunday's full backup. Other root-only files and filesystem overhead sit inside the 49. |

## What to free: a dry-run list, largest first

Deleting is the owner's choice, not this repository's.

**Uninstall games through their launcher, never by deleting the
folder.** A deleted folder leaves Steam's manifest reading "installed".
Steam's next patch then downloads the whole game again. That is how
2026-12-12's first fill was armed (Session 510).

1. **Games not played since the summer: about 194 GB.**
   - Clair Obscur: Expedition 33, 47.1 GB, last played 2026-06-09.
   - Titan Quest II, 31.7 GB, 2026-06-13.
   - Diablo II Resurrected, 28 GB in Battle.net; its newest file was
     written 2026-03-01.
   - StarCraft II, 26 GB; its newest file was written 2026-02-27.
   - Last Epoch, 24.2 GB, 2025-08-30.
   - Overcooked! 2, 8.7 GB, 2025-12-05.
   - DARK SOULS: REMASTERED, 7.4 GB, 2025-08-30.
   - Three never launched: Civilization V 8.1 GB, OCTOPATH TRAVELER II
     7.9 GB, Hollow Knight 5.2 GB.

   Uninstall through Steam or the Battle.net launcher. The 82 GB
   target needs only part of this item.
2. **Package-manager caches: about 18 GB, all rebuilt on demand.**
   - `pip cache purge`, 6.6 GB.
   - `npm cache clean --force`, 5.4 GB.
   - `yay -Sc`, 4.0 GB.
   - `uv cache prune`, 2.0 GB.
3. **Spotify's offline cache, 23 GB.** Clear it, or cap it in
   Spotify's storage setting.
4. **Rebuildable dependency folders: 40.7 GB, not the 43.3 the action
   list shows.** 24 of the 50 listed folders sit inside another listed
   folder, so 2.6 GB is counted twice (`SNAG-FILES-006`).
   - 18.6 GB is under `projects/archive`, which nothing builds.
   - 22.2 GB is in active repositories. 15 GB of that is Alfred's
     desktop `target`, which comes back at the next build.
5. **Stale downloads: 11.1 GB planned.** 8.2 GB of it is one Windows
   evaluation ISO. The endpoint's `trash` and `archive` modes both
   leave the bytes on `/`, so emptying the Trash is the step that frees
   them (`SNAG-FILES-008`).
6. **Hugging Face cache, 36 GB.** Check first which repository reads
   it: Whisper models, and the SDXL and PixArt weights of the 11-23
   install.
7. **Duplicates: skip, and do not confirm the plan as it stands.**
   - The planner stops at 200 operations, and the 200 it picks free
     almost nothing.
   - They include Wine-prefix DLLs and a game's `.mpq` (`SNAG-FILES-007`).
   - The 5.8 GB the action list shows is the scan's figure, not this
     plan's.

**One way to the 82 GB target** is 88 GB, which takes `/` to about
78 %: Clair Obscur (47.1 GB), the package caches (18 GB) and
Spotify's cache (23 GB).

**Kept off the list:** `~/models/Qwen3.8-27B-UD-Q4_K_M.gguf` (16.5 GB).
No unit names it, but `~/models/README.md` keeps it as the source of
the `-nonextn` copy that `venture-model-probe` serves. The README
says to delete the copy, not the original, once llama.cpp can skip
that layer.

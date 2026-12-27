# File organiser — design reasoning

*Moved verbatim from `CLAUDE.md` on 2026-09-27 (Session 272), where it
sat under the Contract Registry heading. Where the text says "this
document", it meant `CLAUDE.md`. Session numbers are the records in
[`../roadmap/tasks.md`](../roadmap/tasks.md), `SNAG-…` ids are entries in
[`../roadmap/snag_list.md`](../roadmap/snag_list.md), and `ADR-nnnn` is
a record in [`../adr/`](../adr/). The other design documents are listed in
[`../README.md`](../README.md).*

The weekly disk review is **figure-free by construction**, not by
instruction, and uses `strip_markdown` from `sysadmin/core/text.py` —
which now re-exports `estate.text`, the mechanism having gone to the
library when the project review that shared it left. It lived in `core`
because neither domain could import the other; it stays there because the
signature stayed and every importer here is unchanged.

`GET /api/files/actions` was built as the file-organiser mirror of
`/api/projects/actions` — estate-manager's route since 2026-08-13 — with
one deliberate difference: its currency is
**reclaimable megabytes**, not health-score points, so it uses its own
`FileRecommendationInfo` rather than reusing `RecommendationInfo` — one
`points` field meaning two units decided by the producer would be unreadable
at the call site. Only stale caches and rebuildable dependency directories
price above 0.0 MB (old downloads and duplicates since 2026-12-15, their cleans
trashing on the same disk); tidiness items (misplaced files,
empty dirs, similar folders) rank by `item_count` beneath them. It is the only
`/api/files/*` route that reads `resource_snapshots`: disk **occupancy** is
what answers "when does the disk fill up", and a projected 80 %/90 % crossing
inside 30 days outranks every byte total. Counts come from the audit row's
columns, never from `findings` — the findings lists are truncated to 50–100
entries before storage, so sizes summed from them are a lower bound and say so.

**The occupancy fit is two fits, and the short one may only add urgency**
(Session 307, 2026-10-01). One least-squares line over 30 days stays flat
for a month after a big cleanup: usage fell 94.8 % → 61.5 % on 2026-07-27,
the 30-day slope stayed negative until 08-23, and usage was back past 80 %
on 08-31. `project_disk_thresholds` therefore also fits the last
`SECONDARY_WINDOW_DAYS` (7) and, per threshold, keeps the sooner projected
crossing. The asymmetry is the design: a short fit is the noisier one, so it
may bring a date forward and never push one back or turn a crossing into
`not_growing` — a quiet week must not hide a month's growth. Its cost is
over-urgency after a step: replayed, it read "80 % in 1 day" on 18–22 August
while usage sat at 77.4 %, and raised one spurious risk on 08-03 from the
rebound after the cleanup. Three days was rejected because its slope swings
by several pp/day on one download. The short fit is skipped when the series
spans under twice the window, which is why the weekly review — fitted over
its own 7-day period — is unchanged. A date the short fit decided carries
`window_days`, and the tray and the risk item say "last 7 days" so they do not
contradict the whole-series Growth rate beside them; `DiskThresholdInfo` on
the route was deliberately not widened.

**A fitted line already past a threshold the latest reading has not reached
is a crossing due now** (Session 340, 2026-10-04, `SNAG-FILES-001`). It is
reported `projected` with `days_from_now=0.0` and the latest sample's date,
never `not_growing`, which every reader takes to mean no crossing at all.
There is no fourth state because every reader already handles `projected`,
and `most_urgent_projection` ranks day 0 first without being told to.
Replayed, the whole-series fit took this case on five consecutive days
before 80 % was crossed on 2026-08-31, and until the fix it reported
"90 % in 18 days" on each of them. The short fit makes the case commoner,
because a step up inside its week lifts its line above the latest reading.

**The reclaimable-milestone forecast on `/api/files/trends` follows the same
rule** (Session 341, 2026-10-04). `_compute_reclaimable_forecast` in
`router.py` used to drop a milestone its fitted line had already passed.
It now dates the milestone at the latest scan. The case was measured
before the fix and never happened here: replaying all 215 stored audits
found it on 0 of 214 windows, because reclaimable space has never been
below 34,844 MB and the configured milestones stop at 10 GB. Every
milestone is skipped as already reached, so the tray's "Reaches N GB"
rows have never been shown on this box.

**Milestones are absolute sizes, set as a ladder, and never counted from
today's total** (Session 342, 2026-10-04). The ladder is 1, 5, 10, 25, 50
and 100 GB. The route already skips every rung at or below the latest
total, so the rungs shown are the ones above it, and a cleanup brings the
low ones back without anyone editing `config.yaml`. The 1/5/10 GB rungs
date from 2026-03-23 and were never measured against this box, which has
held 34,844 to 40,764 MB of reclaimable files since 2026-08-06.

Counting from today ("+5 GB from now") was rejected for two reasons.
Its date is `5120 / slope` days from the latest scan, so it restates the
"Junk growth" row beside it and tells the reader nothing new. And it is
re-anchored at every scan, so it moves away as fast as time passes and is
never reached. An absolute rung has a fixed meaning, its date can arrive,
and a reader can watch it get closer.

The ladder's dates are only as good as the slope, and that slope is
poor here. Replayed over all 214 stored windows, it is zero or negative
on 121 and runs up to 5,075 MB/day on the others. The rungs now show
whenever the slope is positive (93 windows). But on 2026-10-04 they read
50 GB in 2029 and 100 GB in 2040, from a 12.7 MB/day fit, while the
whole series grows 125.7 MB/day and reaches 50 GB in about 83 days. The
cause is that the fit window is the 10 newest scans rather than a span
of days, and scans cluster. That is `SNAG-FILES-002`, left for its own
session. The tray now orders the rows by date and then size. Before
this it sorted the labels as text, which put "100GB" above "50GB". No
one had seen that, because no row had ever shown.

**The junk-growth fit spans 30 days of audits, never the newest N scans**
(Session 343, 2026-10-04, `SNAG-FILES-002` closed). `get_trends` now
makes two queries. `limit` picks the newest scans for the `scans` list
and nothing else. The forecast reads every audit's `scanned_at` and
`total_reclaimable_mb` from the last `history_days` (default 30, the
same as the disk fit on `/actions`). It selects the two columns and not
the row, because each row carries a `findings` blob and the 30 days held
4 MB of them.

The window was measured before it was chosen, by replaying every stored
audit as "now":

| window | windows | slope > 0 | sign flips | 50 GB date |
|---|---|---|---|---|
| 10 newest scans | 214 | 93 | 13 | 3 days to 386 years out |
| 14 days | 189 | 188 | 1 | 2026-09-27 to 2254 |
| 30 days | 80 | 80 | 0 | 2026-11-23 to 2027-01-16 |
| 45 days | 44 | 44 | 0 | 2026-12-07 to 2026-12-21 |

The series moves in steps with flat stretches between them. A count of
scans can land inside one flat stretch and read no growth, or across one
step inside a day and read gigabytes a day. A span of days holds whole
steps and the flats between them, so its slope is the step rate averaged
over time, which is what a "reaches 50 GB" date needs. 14 days is still
short enough to sit between two steps. 30 days is the shortest window
measured that never changed sign, and its 50 GB date moved a median of
1 day per day and at most 12. 45 days is steadier still, but it was
measurable on only 44 windows and would answer more slowly after a
cleanup. On the live audits the 30-day fit reads 117.8 MB/day over 83
scans, 50 GB on 2026-12-29 and 100 GB on 2028-03-08, where the 10-scan
fit read 2029 and 2040. If the organiser stops scanning for a month the
window empties and the route says `insufficient_data`. It does not fall
back to older scans.

`GET /api/files/review` is the weekly disk review, stored in its own
`disk_reviews` table. It was built as the mirror of the project review
that has since moved to 8400. It is one of three LLM-narrated reviews this
service produces, beside the log review (`monitor/log_review.py`) and the
health review (`monitor/health_review.py`); this said "the only" one
until 2026-09-30, and was false for as long as either of the other two
had existed. All three open with what needs the owner, and a quiet week is
one line ([health-review.md](health-review.md)). Two rules govern any LLM-narrated
review here, both learned from live runs:

1. **Commit the read transaction before calling the LLM.** This host sets
   `idle_in_transaction_session_timeout=1min` and inference takes longer.
2. **Give the model no numbers — do not merely instruct it not to use them.**
   Verified 2026-08-06: handed "25.0 GB across 50 directories" plus an
   explicit "do not restate figures", dria-agent-a-3b restated them *and*
   published the quotient as "each consuming 5GB". `build_review_prompt` is
   now figure-free by construction (sizes → bands, categories → phrases,
   occupancy → a direction), guarded by a test asserting no digit reaches
   the model **from the data** — the narrow form, because every
   `REVIEW_INSTRUCTIONS` block numbers its sections and caps the model at
   150 words, and those digits are instructions to the model rather than
   measurements about the box. Two of the three Tier 3 docstrings claimed
   the wider "contains no digit by construction" until 2026-08-25
   (`SNAG-DOCS-004`); the rule is stated once now, in
   `tests/review_prompts.py`, and each of the three modules drives its own
   prompt against it. Every real figure lives in `build_facts_section`,
   which is prepended to the narrative deterministically. `strip_markdown` removes
   the headings and lists the model emits despite being told not to.

**The 150-word limit is held by code, not by the instruction**
(Session 293, 2026-09-29). The limit counts the model's prose alone,
never the facts block in front of it, which is why a word count of the
stored `narrative` says nothing about it. dria-agent-a-3b keeps the
limit about half the time, and the overrun is bimodal (about 100 words
or about 280), so `hold_to_word_limit` takes three steps: keep prose
that fits, ask once more for 120 words, then cut with
`core.text.trim_to_words`. The cut lands after the last `.`, `!` or `?`
inside the limit and appends the truncation marker. A bare line break
is deliberately not a sentence end, because `strip_markdown` leaves the
model's headings on lines of their own and a cut there publishes a
heading with nothing under it. Neither `n_predict` nor the second pass
alone guarantees the limit: the first stops mid-section, and the second
missed once in six. Until 2026-10-21 the route's condense pass was
refused by the GPU gate reading the first pass still on the card, so a
route trimmed where the Monday job condensed (`SNAG-GPU-007`). The
condense call now waits for that tail to drain first. The mechanism moved to `sysadmin/core/word_limit.py`
on 2026-09-30, when the log review adopted it; each review passes its
own condense prompt and log-event prefix.

The three `/api/files/*` action endpoints share one manifest shape and are
**dry runs unless the request body sets `confirm: true`** — see
`sysadmin/files/actions.py` for the safety rules (root confinement,
no symlink following, no overwriting, trash instead of delete).

`POST /api/projects/{name}/branches/prune` applied the same contract to
git branches and **moved with the domain** (ADR-0005). Its safety rules —
merged-into-the-default-branch eligibility, `include_unmerged` gated on
both the request and config, and the default/protected/checked-out/worktree
branches that are never deleted whatever the flags say — are
estate-manager's now. The `agents.project_organiser.branch_actions` block
was left parsed here and read by nothing, recorded as knowingly untidy in
ADR-0005 rather than trimmed in the same sitting because config classes
fan out into defaults tests. **It is gone since 2026-09-14** (Session
236), with `BranchActionsConfig` and the four other nested models behind
the organiser's unread leaves — the key in `config.yaml` and the field in
`config.py` deleted together, since dropping only the key is silent (the
model default takes over) and dropping only the field is loud
(`config_keys` names the orphan). What survives the block is
`projects_root` and `discovery_depth`, both measured to have live
readers.

## The scan's duplicate groups are true copies (2026-12-13)

**The fingerprint is a pre-filter in the scan as well as in the cleanup
since 2026-12-13** (Session 520, `SNAG-FILES-003`). `file_hash` is the
size plus an MD5 of the first megabyte, so two files of one size that
share their first megabyte fingerprint alike, and a hardlink or a
symlink fingerprints as the file it reaches. `/clean/duplicates`
confirmed its groups by full content from `a31c077` on; the scan did
not, so `/api/files/duplicates` and the recommendation's "frees at
least" figure counted all three. Now each fingerprint group goes through
`confirmed_groups_by_digest` in `sysadmin/files/agent.py`, the same
helper the planner calls, which moved there from `actions.py` because
`actions.py` already imports `agent.py` and the reverse import would be
a cycle.

Four rules, each the opposite of what the old shape implied:

1. **A group's `hash` is the full-content SHA-256, not the fingerprint.**
   One fingerprint can split into several true groups, and the only
   reader of the field is the tray's twelve-character label.
2. **`count` is distinct copies (inodes), not `len(files)`.** A hardlink
   beside a copy is listed in `files` and never priced, and
   `recommendations.py` reads `count - 1` as the copies a clean removes.
3. **A symlink is skipped by the duplicate check**, as `walk_files`
   skips it for the cleanup. The scan's `stat()` follows links while
   `inode_of` does not, so without the skip a link and its target read
   as two inodes with identical content. 253 candidate paths were links
   on 2026-12-13.
4. **Reclaim is the size times (copies − 1)**, the rule the planner
   applies.

**Its price, measured before the build on 2026-12-13** by driving the
agent's own walk: 26,522 fingerprint groups, 63,318 distinct inodes,
19.8 GB of full reads (15.9 GB of it past the first megabyte), 18 s with
159 GB of page cache warm. The scan runs every 24 hours and after each
daemon start, so that read is at least daily, not weekly. **The cold
cost, measured the same evening by Session 521**: 65,509 candidate files
dropped from the page cache with `posix_fadvise(POSIX_FADV_DONTNEED)`,
then the confirmation over every candidate took 27.4 s at 36 % CPU,
against 9.2 s at 99 % CPU for the same script warm. `DONTNEED` leaves
pages another process has mapped, so this is near cold, not certainly
cold. The driven scan took 53 s before the change and 36 s
after it, both warm, against 116 to 146 s for the daemon's own runs.

**What it changed, driven from the branch** (not stored, the merge being
the owner's): over all groups, 24,378 true groups free 9.06 GB where the
fingerprint claimed 12.39 GB; 2,139 fingerprint groups were links to one
file alone. The stored top 50 sum to 5,975 MB, against 7,011 MB from
the same day's pre-fix scan and the 7.9 GB of 2026-11-12. The stored
`duplicate_groups_count` still reads 200, because the scan truncates
before counting (`SNAG-FILES-004`).

## The stored group count is taken before the cut (2026-12-13)

**`duplicate_groups_count` counts every true group since Session 523**
(`SNAG-FILES-004`). `_scan` sorts its duplicate groups by reclaim and
cuts the list to 200, and `_serialise_findings` cuts it again to 50
for the row's `findings` blob. `_execute` counted the 200-long list, so
the column read 200 on every row while the scan of 2026-12-13 found
24,378 groups. `_scan` now returns `duplicate_groups_total`, taken
before the cut, and `_execute` stores that. The list keeps its cuts:
the blob is for showing the largest groups, the column for counting.

**Every reader wants the full figure**, measured before the build:
`recommendations.py`'s title ("Deduplicate N groups", whose comment
already called the column untruncated), `review.py`'s trend and true
counts, the `/status`, `/report/delta`, `/trends`, `/duplicates` and
`/actions` routes, the tray's files summary, and the briefing's disk
section. **One reader is outside this repository**: Alfred passes the
briefing's metrics through unchanged into the owner's morning digest,
where alfred-glance shows the line, and planning-manager's fixtures
record the old 200. The shape is unchanged, so the filing at Alfred is
for information (`1242c2d2-4f08-47e7-b402-4cadca65b037`), made before
the merge. The code commit's message says no outside reader exists;
that sweep missed two repositories' paths and is corrected here.

**Two consequences, both one-off or expected**:

1. **The run's `findings_count` rises by about 24,000**, because
   `_execute` sums the column into it. Its readers are the stored
   `agent_runs` row and the `agent_run_completed` log line; nothing
   judges it.
2. **The first scans after the merge step from 200 to about 24,000.**
   The disk review compares the latest row against one up to a week
   old, and `/report/delta` against the one before, so both will show
   the step as growth until the baseline is a post-merge row. Not
   suppressed: it happens once and the review's own baseline clears it.

**Driven from the branch, not stored** (the merge waits on the owner):
200 listed, 24,269 counted.

**The other three cut lists followed on 2026-12-25** (Session 555,
`SNAG-FILES-005`): empty folders, similar folders and stale files were
cut to 200, 100 and 500 and then counted, so their columns read those
figures on every row. `_scan` now returns `<list>_total` beside each,
and `_total()` reads it, for the columns, for `stale_files_count` in
the findings blob and for the quick wins the tray shows. The first live
scan stored 3,539, 3,813 and 187,975. The same one-off step applies: the
disk review of 2026-12-28 reads it as growth in the first two (stale
files are not trended there). The similar-folder figure is every group
found, and its fuzzy half still compares only the first 500 folders.
With this, all seven counts in `router.py`'s `true_counts` are totals,
as its comment says.

## The risk item says which side of the line the disk is on (2026-12-15)

`_disk_risk` in `recommendations.py` raises one item for two states:
a crossing `projected` within `RISK_HORIZON_DAYS`, and a threshold
already `exceeded`. Until Session 531 both were titled "Disk crosses
N% soon", so on 2026-12-15 the action list's first line warned of a
crossing ahead on a disk at 84 %, past the 80 % it named, while its own
`disk_forecast.state` read `exceeded`. The title is now chosen with the
detail: "Disk already at or past N%" for `exceeded` ("at or past",
because the state includes the threshold itself), "Disk crosses N%
soon" for `projected`. The weekly review's fallback digest had the same
fault one level up, saying a crossing "is projected" whenever a risk
item existed, and now reads the projection's state the same way.

Readers of the title: the route itself, the weekly review's "Clear
first" lines and its stored `stats.actions.top`. The tray does not
request `/api/files/actions`. A sweep of
Alfred, alfred-glance, planning-manager and estate-manager on
2026-12-15 found none that matches on the title's text; the guide in
estate-manager lists the route and parses nothing.

## The reclaim figure counts only what acting on it frees (2026-12-15)

Session 531 found 14.5 GB of the 61,217 MB that `/api/files/actions`
called reclaimable could not be freed by acting on the list. Session
533 fixed two causes on branch `session-532-honest-reclaim` (pull
request #79):

- **A stale folder is listed only when no ancestor is listed**
  (`SNAG-FILES-006`, `_scan` in `agent.py`). A Rust `target` holds
  `debug/build`, and both names are stale, so the build was sized
  twice. The walk is top-down, so the check is a set lookup over
  `dirpath.parents` when the folder is met. That is a comparison of
  path components, not of strings: `p/build-x/dist` is still listed
  beside `p/build`. It runs before the sort and the cut to 50, so the
  freed slots go to other folders, and the stored total loses the
  same double count. Rejected: filtering when the stored list is
  read. The list is already cut and its count column counts nested
  folders, so the "largest N of M" note would be wrong, and the daily
  scan replaces the stored row within a day.
- **Stale downloads are priced at 0 MB** (`SNAG-FILES-008`,
  `recommendations.py`). `archive` moves them under the scan root.
  `trash` renames them into the freedesktop trash, which takes only
  files on its own filesystem. `force_delete` unlinks a file only when
  the trash cannot take it. So no mode of the clean frees a byte. The
  held size stays in the detail, beside the step that frees it
  (emptying the Trash), and the item ranks in the zero-MB tier by
  count. Rejected: pricing by mode, since the action list cannot know
  which mode will be used and none frees anything.

The duplicate clean has the same trash defect, corrected by Session
535 (below).

Readers of the figures that move: the route itself, the weekly review
(its per-kind diff recomputes the baseline with the same code, so it
shows no false drop per kind; but its stored-total line compares the
audit's `total_reclaimable_mb` week on week, so the first review after
the merge reports a fall that is the correction), and the briefing's
"N MB reclaimable", which Alfred renders as given. A sweep of Alfred,
alfred-glance, planning-manager and estate-manager on 2026-12-15 found
no reader that computes from these fields; Alfred's one hit is a test
fixture of the briefing value. So no filing.

## The duplicate clean plans its largest copies, outside installs (2026-12-15)

Session 531 drove `plan_duplicate_cleanup` and found 201 operations
under 0.1 GB against an action priced at 5,974.6 MB, some of them
Battle.net DLLs and a Diablo II `.mpq` (`SNAG-FILES-007`), and the
copies go to the Trash on `/` (`SNAG-FILES-009`). Session 535 fixed
both on branch `session-535-duplicate-clean`.

**Measured first, from the stored audit**: of its 50 groups,
37 lie wholly under `~/projects` (4,830.7 MB), 8 in Wine prefixes
(806.5 MB), 4 in game folders (295.6 MB) and 1 is mixed (41.8 MB).
None lies anywhere else. The clean never enters the projects root
(`_excluded_roots` in `router.py`), so most of the priced figure was
out of its reach before any of this.

Three rules:

1. **The cap cuts a ranked list, not a walk.** Every confirmed group is
   planned, the removals are sorted by size descending with the path
   as tie-break, and only then cut to `max_operations`. The old loop
   stopped at the cap in digest order, which is order by hash, so the
   201 operations were an arbitrary slice. Cutting a group short is
   safe because the keeper is never among its removals. Planning every
   group first cost nothing measurable: the whole dry run took 7 to 9 s.
2. **Wine prefixes and game folders are pruned at the walk**, by the
   names in `DUPLICATE_SKIP_DIR_NAMES` (`drive_c`, `Games`, `games`),
   added to the skip set of this clean alone; the organise and
   downloads cleans and the scan keep the config's list. Pruning means
   a copy outside such a folder is never planned against one inside,
   since the inside copy is never seen. Rejected: a config key. The
   names are a safety property, like `PROTECTED_DIR_NAMES`, and a new
   key fans out into `config_keys.py` and its tests.
3. **The item is priced at 0 MB**, the `SNAG-FILES-008` treatment: the
   held size stays in the detail, beside the two limits (what the
   clean never enters, and the Trash to empty).

**Driven after, as a dry run on the box**: 200 operations, 154.1 MB,
truncated, none with a source or keeper under `drive_c` or `Games`;
uncapped, 9,980 operations, 350.0 MB. So the clean frees about a third
of a gigabyte at most, after the Trash is emptied; the 5.8 GB was never
within its reach. The total reclaimable falls by the same 5,975 MB, to
40,748.8 MB rendered from the stored audit.

Left: the plan still holds 46.9 MB from the Flutter toolchain under
`~/fvm` (`SNAG-FILES-010`), and the item's count and held size are the
scan's, which walks folders the clean does not (`SNAG-FILES-011`).
Readers of the moved figure are those Session 533 swept; a fresh sweep
of Alfred, alfred-glance, planning-manager and estate-manager for the
duplicates item finds only Alfred's briefing test fixture.

## The duplicates item counts what the clean reaches (2026-12-15)

Session 538 built `SNAG-FILES-011`, on branch
`session-538-reachable-duplicates`. The item read "Deduplicate 24354
groups" while the clean, run uncapped as a dry run, reached 7,941
groups: 9,980 copies holding 350.0 MB.

**The scan counts the reachable part beside its own figures.** `_scan`
takes the trees the actions never enter (`clean_excluded_roots`) and
walks as before, marking each directory the clean would prune by the
clean's own rule, `clean_skips_directory` with
`DUPLICATE_SKIP_DIR_NAMES` added. Each confirmed group is then
restricted to the files the clean reaches, and counted if two or more
copies remain. That restriction partitions them as the clean's own
grouping would, because both group by whole content, so a pair split
across the projects root is no reachable group. The result is stored as
`duplicates_reachable` (`groups`, `copies`, `mb`), never truncated.

Three rules:

1. **Added, not replaced.** `duplicate_groups_count` and the stored
   list keep the scan's whole figures, because `/status`,
   `/report/delta`, `/trends`, `/duplicates`, the weekly review and the
   briefing read them. Only the action list's title and `item_count`
   move.
2. **One rule, in the scan module.** `PROTECTED_DIR_NAMES`,
   `DUPLICATE_SKIP_DIR_NAMES`, the prune predicate and the excluded
   roots moved from `actions.py` and `router.py` to `agent.py`, because
   `actions.py` already imports the scan; both bind them under their
   old names. A fix to the clean's exclusions (`SNAG-FILES-010`, the
   Flutter toolchain) moves the count with it.
3. **An older audit keeps the old wording.** `_reachable_duplicates`
   answers `None` for an audit with no well-formed key, and the item
   falls back to the scan's count, with the sentence saying the clean
   reaches only part. The scan runs every 24 hours.

Rejected: titling the item from a dry run of the clean at read time. It
walks and hashes the home folder on every read of the action list (4 s
with a warm cache), and would mix a live figure with a stored audit.

**Driven on the box**: the new `_scan` read 24,353 groups in all and
7,941 groups, 9,980 copies and 350.0 MB reachable, equal to the clean's
uncapped dry run in all three; the full scan took 63 s. A test pins the
same equality on a fixture tree. No reader outside this repository
computes from `/api/files/actions` (swept: Alfred, alfred-glance,
planning-manager, estate-manager, project-manager), so no filing.

**Rendered** from the stored audit with the live reachable figures, the
item moves from second to fourth in the list, below misplaced files
(18,877) and downloads (11,583): the 0 MB tier ranks by `item_count`,
which is now what the clean can act on. That is intended. Two things are left:

- When the clean reaches nothing, as after it has run, the item reads
  "Deduplicate 0 groups" and still names the clean as its action
  (`SNAG-FILES-012`).
- The weekly review prints the scan's count among its counts
  ("24354 groups of duplicate files") and the item's title among its
  top actions ("Deduplicate 7941 groups"), with no line saying why
  they differ; the detail that says so is not in the review.

## The Flutter toolchain is skipped, and no item at zero (2026-12-16)

Session 540 built `SNAG-FILES-010` and `SNAG-FILES-012` together, on
branch `session-540-fvm-and-zero`, at the owner's pick ("kill 2 birds
with 1 stone").

**Measured first**, an uncapped dry run of the clean: 9,980 copies
holding 350.0 MB, 7,825 of them (103.5 MB) under `~/fvm/versions` and
`~/fvm/cache.git`, each kept copy inside `~/fvm` too. `cache.git` is
the version manager's checkout of the Flutter SDK, working tree and
all; its name is not `.git`, so `PROTECTED_DIR_NAMES` misses it.

Two rules:

1. **`fvm` is a name in `DUPLICATE_SKIP_DIR_NAMES`**, beside `drive_c`
   and `Games`: an installed SDK is part of an install, like a Wine DLL.
   The scan's reachable count uses the same constant, so it moves with
   the clean. Rejected: also skipping every directory whose name ends
   in `.git`. The only one in the plan was `cache.git`, and the only
   other in the home folder, `~/.local/share/auto-memory.git`, is under
   a protected name, so the rule would have guarded nothing.
2. **No duplicates item when the clean reaches nothing.** A well-formed
   `duplicates_reachable` at zero groups, as after the clean has run,
   leaves the item out, rather than "Deduplicate 0 groups" naming a
   clean with nothing to do. `None` is not zero: an audit stored before
   the key still gets the scan's wording. The scan's figures stay in
   `/api/files/duplicates`, `/status` and the weekly review's counts,
   and the review's diff reads a missing kind as no baseline. Rejected:
   keeping the item with no clean in its action.

**Driven on the box**: the dry run after plans 2,155 copies holding
246.6 MB, none under `~/fvm`; the branch's `_scan` reads 1,595 groups,
2,155 copies and 246.6 MB reachable, of 24,353 groups in all, in 48 s.
The zero case is pinned by a test only; the box's clean still reaches
something.

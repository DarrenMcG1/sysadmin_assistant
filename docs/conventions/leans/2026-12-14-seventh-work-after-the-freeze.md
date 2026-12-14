# 2026-12-14: the seventh work after the freeze

Record: Session 529, on the handoff's Next action, "pick with the owner
the next post-freeze work". Written before asking.

## Q1: what goes next

Left out, by the rule Session 522 applied to the certificate alert
(offered twice and not picked): `SNAG-FILES-005` and `SNAG-SYSD-013`
(each twice, at Sessions 524 and 526), joining `SNAG-TEST-023`,
`SNAG-SVC-009` and the certificate expiry alert. Audit J's old items
are kept off the slate for the 2027-02-01 reading. The other open
entries are decided P4s or P3s whose status says no sitting is owed
(`SNAG-API-006`, `SNAG-BRIEF-005`, `SNAG-BRIEF-006`, `SNAG-CFG-008`,
`SNAG-GPU-002`, `SNAG-GPU-003`, `SNAG-PORT-005`). Carried over, offered
once: `SNAG-TEST-024`. New to a slate: `SNAG-CFG-009`, Session 438's
nudge rung row and Session 483's double page row, each from
`tasks.md` or the register and each a known issue "until it bites".

Question, as asked: "Post-freeze, what should sysadmin_assistant build
next? (None of these moves one of your aims; this is estate tooling
that keeps the machine working for the rest. Three more cut counts and
the deploy line after a branch hop, each offered twice and not picked,
join the left-out list; say so under Other to have one back.)"

Options, in the order shown, each with its description as shown:

1. **Double page on a failed session run**: "When a scheduled estate
   session's launcher exits 1, the timer's critical and the session's
   own failed row can both page your phone for one fault. Not seen yet;
   the fix quietens one of them. May touch sysadmin/units, an enforced
   path, so its merge may wait on you."
2. **JSON witness wording**: "SNAG-TEST-024: when a service's newest
   run crashed before it set up logging, the push check says its JSON
   declaration has gone stale, when the run simply failed. Misled three
   pushes (12-03, 12-07 twice); the red is right, the words are wrong.
   Merges without you."
3. **Settings-path warning after a re-link**: "SNAG-CFG-009: re-linking
   ~/.claude/settings.json between the estate's daily audits raises a
   warning that is true only of the stored audit, until the next one.
   Bit once. Merges without you."
4. **Nudge rung**: "An idle-project nudge row stays at info while the
   estate rates it warning (terrible at 17 days and ImbaBots at 15,
   today), because a stored alert is never raised in place. The stored
   rung is quieter than the estate's every day it is open. Merges
   without you."

Session's lean: 2, JSON witness wording. Why: it is the only one that
has misled someone more than once, three pushes, and its fix is one
read of the service's `Result` in a test helper. The nudge rung is
second: a quieter figure is stored today (measured 2026-12-14: two
rows at `info` where `:8400/api/projects/attention` says `warning`),
but nobody has acted on it.
Lean at: 2 of 4 (the order drawn with shuf).

His pick: 1, Double page on a failed session run.
His reason, asked before the lean was told: "Something different" (one
of three reasons offered in the dialog; the others were "Wrong figure
today" and "Least effort").
Result: disagree.

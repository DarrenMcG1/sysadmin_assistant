# 2026-12-07: the sweep's JSON witness

Record: Session 491's push of `SNAG-SYSD-011`'s fix, held by the box
half of the pre-push checks.
Written before asking, except where a section says otherwise.

## Q1: the sweep's witness, put in prose

Question, as asked: "estate-manager-sweep ends every run with a
plain-text `print` of its summary after its JSON log records, so the
JSON witness, which requires a scheduled source's newest record to be
JSON, will stay red after every run, and it holds this push. Which way?"

Options, in the order shown:

1. **Narrow the witness here**: for the sweep, ask whether the latest
   run wrote JSON records at all, rather than whether its newest record
   is JSON, as the test already does for the estate's API; tell
   estate-manager for information. The push goes today.
2. **File at estate-manager and wait**: ask them to send the summary
   through the logger or drop the `print`; the push waits until their
   change lands and the sweep runs again (by hand, or 2026-12-14 06:00).

Session's lean: 2, File at estate-manager and wait. Why: the guard is
doing its job on a statement about another repository, and the rule
says file friction rather than absorb it; the fix already runs live
from the branch, so waiting costs only the merge.
Lean at: 2 of 2 (drawn with shuf).

His pick: 1, Narrow the witness here. (Put to him a second time after
"push when done", which answered beside the question.)
His reason, asked before the lean was told: "gets it over the line".
Result: disagree.

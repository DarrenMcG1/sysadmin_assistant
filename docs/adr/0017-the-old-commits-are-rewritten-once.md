# ADR-0017: the old commits are rewritten, once

**Date:** 2026-12-24
**Status:** Accepted (the owner's pick of 2026-12-24, "Rewrite the
history"). Prepared by Session 549 and run by the owner the same day;
the outcome is in §5.
**Context:** estate message `a5f77584` (estate-auditor → sysadmin-assistant),
which carries the owner's pick to take personal details out of this
repository's old commits as well as its files. It supersedes ADR-0009 §4's
refusal of a rewrite, for this case alone.

## 1. Why ADR-0009's refusal does not hold here

[ADR-0009](0009-the-remote-is-two-questions.md) §4 refused a rewrite
because it would change every commit, over 116 cited hashes, to remove an
address that was public elsewhere anyway. Neither half is true now:

| | ADR-0009 | this |
|---|---|---|
| commits that change | all 347 | 83 of 1,108, from 2026-12-15 on |
| hashes cited in the tracked files that change | 116 | 27, cited 47 times |
| what it removes | an address public elsewhere | details published nowhere else |

Its reasoning stands for anything already public elsewhere, and this is not
a precedent for tidying history.

## 2. What is done

- **`main` is rewritten from the first affected commit on.** Earlier
  commits keep their hashes. The files at the tip are byte-identical, and
  no commit, author, date or subject is lost.
- **The affected branches on GitHub are deleted**, not rewritten: each is
  already merged, so `main` holds its work.
- **The forced push is the owner's hand** (dotfiles ADR-0013), as is the
  request to GitHub Support that follows it.
- **The three clones on this box are moved in the same run**: the work
  folder, the live folder and the scheduled sessions' clone. An old clone
  pushed back would undo the rewrite, and `live-update` refuses a `main`
  that does not descend from what it holds.
- **A session then replaces the cited hashes**, as an ordinary pull request.

## 3. Refused

- **Publishing the script, the plan or the old-to-new list of hashes here.**
  They say what was removed and where, so they stay in a private folder on
  this box. The cost is that an old hash quoted outside this repository
  resolves only through that list.
- **Rewriting every branch.** Twice the history to check, to keep pointers
  to work `main` already has.
- **Rewriting the author's address too.** ADR-0009 §4 still decides that.
- **`git filter-repo` over the whole repository.** It drops the signatures
  on GitHub's merge commits, so it would change commits that hold nothing.

## 4. How it was tested

The run was driven on 2026-12-24 against a scratch copy of GitHub's
repository and scratch copies of the three clones. It stopped before the
push, as it should, on an open pull request, uncommitted work, an unmerged
branch and an incomplete removal. With `main` moved during the run, the
push was refused whole and no branch changed. The steps after the push
were driven with the scratch copy taking the new `main` itself, among them
a stop between the push and the clones, then a resume.

**Not driven: a push that is accepted.** The owner's review gate refused
the scratch push, its address not being on the pull-request trial's list,
and the gate was not worked around. Asked about the real address, it
answers that the push may pass. A refused push changes nothing.

## 5. Outcome, 2026-12-24

The owner ran it at 20:48. 86 commits were rewritten, the three of this
record's own pull request among them, and 26 merged branches deleted. The
script then read GitHub's branches back and found no detail left. The
three clones hold the new `main` with nothing changed in their files. The
cited hashes were replaced the same evening.

**What a push cannot reach** is GitHub's to clear, on a request the owner
sent the same evening. It went through GitHub's privacy form, because a
free account cannot open a support ticket. It may be refused; the choice
then is the owner's.

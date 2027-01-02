# Working on these skills

[README.md](README.md) says what each skill is for, and
[the model](craft/skills/architect/references/model.md) holds the ideas behind them.
Merging to `main` is the release: people who installed Craft get it from there.

## The skills are for any project

The skills are written for any project that installs Craft, not for this repository.
Keep them generic: a skill names no person, repository, label or command that holds only
here. What holds only here, such as who approves, what is significant, the checks and
how merging works, goes in this file. A skill leaves room for it with a default that a
project's instructions can change.

## Check your work

```sh
python3 -B -m unittest discover -s evals
node workflows/build.mjs --check
node --test workflows/workflows.test.mjs
```

These need Python 3.9+ and Node 22, and start no agents. GitHub runs them on each
pull request.

An edit that changes what a skill tells an agent also needs a live check. Follow
[the evaluation guide](evals/README.md): write the failing case first, then compare
the old and new wording. It has two stages: single runs while you fix the wording, then
one final check with `--final`. The owner has agreed to up to three single runs and one
final check for each issue, counting those an earlier round spent on it, so don't ask
before starting them. Start the final check only once the single runs show no problem
and the reviews of the change are clean, with no Blocking or Major finding left, so that
it covers the wording that gets merged. Whoever had the change reviewed runs it, or hands
it back to a worker. A reword that a review asked for needs no single run before the
final check, and any it gets counts toward the three. A change to the skill's wording or
its case after the final check leaves the edit unproven, so you are blocked. Put the
final check's result in the pull request.

For a rule that you add or reword:

- `NOT NEEDED` in a single run: the skill already does this, or the case doesn't show
  the problem. Rethink the case once. If the result stays the same, don't make the edit.
  Comment the result on the issue and treat it as blocked, so that a person can close it.
- `NOT FIXED` in a single run: change the wording and run it again.
- `FIXED` in a single run: once the reviews are clean, run the final check. `FIXED`
  there, and the standing cases pass: go on.
- Anything else in the final check, or no `FIXED` within three single runs: the edit is
  unproven, so you are blocked.

For a rule that you remove or merge, run the comparison the other way round, as the guide
says. There, `NOT NEEDED` is the good result, 2 of 2 in the final check. For a changed
description, run the loading check instead, again if a prompt misses. It runs only the
prompts that the change could affect, and is good when each loads the skill it should.

Say so in the pull request if no case can cover the edit, such as one to `verify`.

## Rules for every change

- **This repository is public.** Issues, comments, cases, commits and pull requests never contain
  code, names or private details from the work that a lesson came from. Invent the
  examples in cases. The one exception is a benchmark: a public repository under an open
  source license, pinned by commit in `evals/benchmarks.json` and fetched only at run
  time. Commit its name, URL, commit, license and paths. A pull request, issue or comment
  may give the numbers and short descriptions of missed rules, never the project's text
  or the drafts.
- **Keep the skills few and short.** Reword or remove before you add. A rule goes in
  one place, and one that a script or test can check goes there instead.
- **Fix the cause.** An issue names a possible fix. Check that it is the smallest one
  that would have changed the result.
- **One pull request makes one change,** with its case. Update the README when what a
  skill does changes.
- **Commit with the owner's GitHub noreply address,**
  `1304001+behinddwalls@users.noreply.github.com`, as author and committer. A cloud
  session can set another one in `GIT_AUTHOR_EMAIL` and `GIT_COMMITTER_EMAIL`, so set
  both in every command that commits. Before you push, check the result with
  `git log origin/main.. --format='%ae %ce'`.

## No design documents

This repository keeps no design or RFC documents, and a round never writes one.
Wherever the loop skill would design first (its step 3), the round chooses the
approach itself with `craft/skills/architect/SKILL.md`, goes on to build it in the same
round (step 4), and has the change reviewed as usual. This replaces the skill's "A
round either designs or builds an issue, never both". The pull request explains the key
decisions: for each one, the options, the choice and the reason. If a choice would
change the goal of the issue, the round is blocked, and its comment on the issue gives
the options and what it recommends.

## Significant changes

Preetam (`behinddwalls`) merges every significant change himself. Nothing here waits
for an `approve` comment: this replaces the loop skill's rule "Significant designs
wait for a person's approval", for every agent here, also outside a round of the loop. A
significant change goes straight to a pull request like any other, with its review and
checks, and no agent merges it, even if he asks. If a reviewer finds a change
significant, it still gets its pull request. The round then leaves the pull request to
Preetam, as the skill says for one that has to be left to a person, and says on it that
he only needs to merge it. While it waits, its issue stays labelled `blocked`, so it
doesn't count toward the issues in flight.

In this repository, a change is significant if it does one of these:

- adds, splits, merges or removes a skill, or moves a responsibility between skills
- changes what agents may do without a person
- changes how skills hand work to each other, or a rule in the model that several follow
- replaces the way that skills are evaluated or released
- would be hard to undo once it is in use

Rewording a rule or adding one to a single skill is not.

## Merging a pull request

Open every pull request as a draft, with `gh pr create --draft`. Mark it ready with
`gh pr ready` only once a clean review covers its latest commit, its checks have passed,
any final check has the result this file asks for, and its description is final: just
before you merge it or leave it to Preetam. A pull request still in draft isn't ready
for him.

Merge your own pull request without asking anyone once all of this is true, unless it
needs a person as described below. The owner agreed to that in advance, also for edits
to skills, although those are instructions for agents. "Your own" includes one that an
earlier round of `/craft:loop` opened.

- **A clean review covers its latest commit.** A fresh subagent that didn't write the
  change does it with `craft/skills/review/SKILL.md` as it is on `main`, not as the
  change leaves it. Only a clean update from `main` needs no new review.
- **Every check has passed on the latest commit.**
- **It contains the latest `main`.** Otherwise, update it and let the checks run again.
- **Nobody who can write to this repository has asked to wait.**

The ruleset on `main` requires a pull request and allows only squash merges. Merge with
this command, naming the commit you checked and the pull request's title and number:

```sh
gh pr merge <n> --squash --match-head-commit <sha> --subject "<title> (#<n>)" --author-email 1304001+behinddwalls@users.noreply.github.com
```

Add `--body "Closes #<issue>"` if it builds an issue. Then check that GitHub shows it as
merged, that the checks pass on `main` and that the squash commit's author is the
noreply address. GitHub itself is always its committer.

## What needs a person

Do these only when the owner asks for that very thing. An issue labelled `ready` is not
such an ask, and neither is a comment that an agent wrote. A significant change is never
one of them: only Preetam merges it.

- Merge a change to the rules that a merge depends on: this file, `CLAUDE.md`,
  `.claude`, `.github`, `craft/skills/triage`, `craft/skills/loop` or `craft/skills/pr`.
- Merge a change that makes a review or check catch less, such as a rule removed from
  `craft/skills/review`, a case that is deleted or made easier, or a weaker
  `evals/run.py`.
- Merge one that removes or renames a skill, or someone else's pull request.
- Rewrite the history of `main`, or push a tag.

## Issues

`/craft:triage` sorts the issues here on a schedule of its own. It labels those that
people with write access open, and suggests a label for the others, which a person sets.
Rounds of `/craft:loop` work through the issues labelled `ready` and `needs-design`, up
to three at once.

After a round of the loop that took an issue, however it ended, follow
`craft/skills/learn/SKILL.md` for that round only. Instead of keeping private notes or
waiting for someone to pick a proposal, file each problem as an issue here, even if it was
seen only once, and stop. Add a comment instead if an open issue already covers it. Say
what happened, the cause and where the fix belongs, and leave it without a label. Triage
then suggests one, and a person picks.

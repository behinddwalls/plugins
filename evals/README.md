# Did the edit help?

Real use is the main evaluation: [learn](../craft/skills/learn/SKILL.md) notes
whether a problem comes back. These checks answer three smaller questions.

| When | Command | Subagents |
| --- | --- | ---: |
| You are fixing a skill. Does this wording help? | `python3 evals/run.py architect/museum-loans` | 3 |
| The single runs show no problem. Did it fix the problem without breaking anything? | `python3 evals/run.py architect/museum-loans --final` | 9 |
| You changed a skill's description or added a prompt. Would the right skill load? | `python3 evals/run.py loading` | one per affected prompt |
| How does the skill do on a real project, against no skill? | `python3 evals/run.py benchmark agents-md/submitqueue --final` | 5 to 7 |

All of them only preview. Running one uses the host's model quota.

## Run it

Open this repository in a coding agent that can start subagents, with Python 3.9+,
and ask: "Run the `architect/museum-loans` evaluation, following evals/README.md."
Nothing else needs a sign-in.

The script picks the tasks and works out the result. The agent runs them. If you are that agent:

1. Show the user the preview. Go on once they have asked for the run or agreed to it.
2. Run the same command with `--start`. It prints a list of tasks.
3. Start one fresh subagent per task, in parallel, with the model and message printed.
   Never fork this conversation, add a hint or write an answer yourself.
4. Once every subagent has finished, run the `--resume` command it printed. Repeat step 3 until it prints a result.
5. Report the result, which models answered and judged, and anything a subagent did
   outside its instructions. Attach the report, because a cloud session's files don't last.

Start each subagent with the model that matches the name in
`evals/models.json`. Every subagent must save its answer to the file its
prompt names, because a reply alone isn't counted and `--resume` then prints the task again.
`TMPDIR` sets where the run folder goes: set it to a folder you can write to if the system
temporary folder is closed to you, and for a `--final` check to a private folder of the
run's own, so that nothing else removes the folder midway.

## Check an edit

It has two stages, so that trying a wording costs little and only the result you keep
costs more.

1. **A single run while fixing.** The old and the new skill each answer the case once.
   A second model marks both answers in one call, pass or fail against the case's
   rules. If the old one passes, the result is `NOT NEEDED`: stop and rethink the
   case, because the edit isn't needed or the case doesn't show the problem. If the
   new one fails, change the wording and run it again.
2. **One final check** with `--final`, once single runs show no problem. The old and
   the new skill each answer the case twice, again marked in one call, and the new
   skill answers the skill's two standing cases once each, to catch breakage. `FIXED`
   needs both new answers to pass and at most one old one. Both old ones passing is
   `NOT NEEDED`. This is the result that goes in the pull request.

Each stage hands out all its answers at once, then all its marking, so it takes two
rounds of subagents.

"New" is your working tree. "Old" is `origin/main`, or the commit you name with
`--old`. To check an edit that is already merged, name the commit before it.
Name several cases of one skill to check their edits together. The standing cases
then run only once.

For a new skill there is no old wording to compare. Check discovery with
`loading` and keep the cases for future edits. A missing skill is not a failed
answer.

| Result | What to do |
| --- | --- |
| `FIXED` in a single run | Run the final check. |
| `FIXED` in the final check, and the standing cases still pass | Keep the edit. |
| `NOT NEEDED` | Drop the edit, or rethink the case. |
| `NOT FIXED` | Change the wording and run it again, or drop the edit. |
| A standing case `FAILS` | Run that case by name. `NOT NEEDED` means the old skill passed it, so suspect the edit. If it fails on both, see the next row. |
| A standing case fails on both the old and the new skill | That points to the case. Correct it in its own change, then rerun the original edit's final check. The edit stays unproven, and the issue stays blocked, until that passes. |
| `Stopped, no result` | It says nothing about the edit. Follow the message if it names an answer to delete. Otherwise fix the cause and start again. |

**If the edit only removes or merges rules**, there is no problem to fix, so compare
the other way round. Commit it on a branch, switch back to `main`, and name the
branch as the old version, with the cases that cover the rule and the skill's
standing cases:
`python3 evals/run.py learn/cluttered-notes learn/repeated-nudge learn/nothing-to-learn --old my-branch`,
then the same with `--final`. Naming the standing cases makes the shorter skill
answer them too, because otherwise only the new version, here `main`, does.
`NOT NEEDED` means the shorter skill still passes, 2 of 2 in the final check.
`FIXED` means the removal broke it.

**What it gives up for speed:** a single run shows only a clear difference, and one
pass or fail can be luck. That is why it only guides the fixing. The final check
can tell a skill that mostly fails from one that passes, not a small improvement:
an edit that helps only some of the time may pass 2 of 2 by luck, and old wording
that passes half the time still counts as failing. Three answers from each would
tell a little more, at half as much again. The marks are one model's opinion, so
read the answers before trusting a surprising result. The last line printed is the
path to a report with every answer and the reason for each fail.

**What keeps it fair:** each answer comes from a fresh subagent that is given one copy
of the skills and isn't told which version it is. The judge isn't told either, and gets
the case's known bad answer mixed in. If it passes that one, the run stops. The
prompt names the skill file, so this tests its wording and not whether it loads.

**What it can't promise:** subagents share the session's setup, such as its installed
skills and project instructions. They are told to use only their copy and to change
nothing, but nothing enforces it or shows that they opened the skill. If the answer model and the judge come from the same family, they may share blind spots.

With today's runner, no case whose files include the project's instructions has yet shown
that a rule to look for and open them matters: in the runs tried, subagents read them
anyway, even with a skill that never mentions them. An edit that only adds such a rule
stays unproven, and a person decides whether to take it. A rule about acting on what the
instructions say still needs a case.

## Check what loads

[loading.json](loading.json) pairs each prompt with the skill it should load, if
any, and lists in `competes` the skills most likely to load instead. The same seat
reservation notes test choosing a design, writing it up and
challenging it. When both design and writing are requested, `architect` should
load first. Writing code or a picnic invitation should not load `write`. Each
subagent sees every Craft skill's name and description and names the one it would
open first. That tests the descriptions, not a real session, where other skills
compete. If Craft is installed, the subagent sees those descriptions as well, so an
old one can influence it.

The check runs only the prompts that could load differently: those whose expected
skill, or a skill in `competes`, has a different description than at `origin/main`,
or the commit you name with `--old`, and those that `loading.json` has but that commit
lacks. A new prompt therefore runs on its own, with no description change. A description change that steals a prompt
from a skill not listed there goes unseen, so add the skill to `competes` when a
miss shows that. Each prompt runs once, so repeat the check before acting on a single miss.

## Benchmark on a real project

A case is invented, so it shows one problem. A benchmark shows how a skill does on a real
project, against what its own maintainers wrote. [benchmarks.json](benchmarks.json) pins each
public repository once, under `repos`: its URL, a commit, its license, the reference file
that the drafts are compared with, and what to `remove` from the copy: the reference and
every other instruction for agents. A name without a slash in `remove`, such as `AGENTS.md`
or `.agents`, goes at any depth, and one with a slash, such as `/.github/instructions`,
from the top. Unlike `.gitignore`, `*` also matches `/`, and there is no `!`. Each entry under `benchmarks` names a skill, a
pinned repository and the prompt, so any skill can use the same pin.

At `--start`, the script fetches only the pinned commit and streams its files into the
copy, without history and without the removed paths. It stops if a copy of the reference,
or a file with its name or another common name for agent instructions, such as
`CLAUDE.md`, `.cursor` or `*.instructions.md`, is left. The reference stays out of
the copy. The contestants draft the file from the copy in fresh subagents: no skill, the
old skill where `--old` has a different version of it, and the new skill. Each drafts once, or twice
with `--final`. One judge on the other model gets the reference and every draft, mixed in
with a generic control draft, and isn't told which is which. It lists the reference's
load-bearing rules, the ones an agent new to the project would get wrong, and says for
each whether the code shows it or only a person could state it, such as a review standard
or who may do what. It then marks for each draft the rules it recalls, its wrong or
unsupported claims and its filler. Recall is reported overall and for each kind, so a
low score on rules that only a person knows isn't misread. The
script counts each draft's lines. If the judge credits the control draft with the
reference's rules, or finds no filler in it, the run stops. The result is a table per
draft and the rules each contestant missed in every run. The new skill is `BETTER` than
another contestant when its mean recall is no lower and it makes no more wrong claims,
and one of the two is better. `WORSE` is the reverse, and anything else is `MIXED`.
Filler and length are reported but don't decide. The copy is deleted once there is a
result. To delete one left by an abandoned run, run `chmod -R u+w` on it first.

**How long it takes:** SubmitQueue (16 MB) fetches in seconds. OpenClaw (about 70,000
files, 900 MB) takes about a minute to fetch and the same again to delete. Each draft takes
a subagent a few minutes, and the judge about as long, so a `--final` run takes 10 to
20 minutes.

**What it can't promise:** the rules come from one judge's reading of one project's file,
the contestants can't see review history, and two drafts each show only a clear
difference. A host that loads skills by itself could give the baseline one, so report
anything a subagent did outside its instructions, as for any check. Read the drafts
before acting on a close result.

**Nothing from the project is committed.** The report and the drafts quote it, so keep
them in the session's files, and put only the numbers and short descriptions of the
missed rules in the pull request.

**Bump a pin** by changing its `commit` line, once the project's reference has changed in
a way that matters. Run the benchmarks that use it on the old and on the new pin, and
put both results in the pull request. The reference is read from the same commit, so
both stay fixed until then.

## Add a case

Add one when a real problem needs a fix, and invent the example: this repository is
public. Cases live in `cases/<skill>.json` and their input files in `fixtures/`.

```json
"museum-loans": {
  "prompt": "The task, as a user would ask it.",
  "files": ["optional-input.md"],
  "must": ["What a good answer does. One checkable thing per rule."],
  "must_not": ["A mistake that fails the answer outright."],
  "bad": "A short answer that breaks the rules. It tests the judge."
}
```

`"standing": true` marks a skill's two standing cases: one hard, one where doing
less is right. Delete a case once its problem is no longer worth guarding against.

These subagents are told not to change files, and to run commands only to read. The `implement` cases ask for the
patch as a reply, so they check what it would write, not that it works. The
[write cases](cases/write.json) check template choice, proposed destinations and
drafts, not saved documents or rendered diagrams. `verify` has no cases, so
changes to it stay unproven here. Extend the runner when `learn` first finds
a problem that needs it.

A new skill has no old version to compare with, so its cases can't run until its
first edit after it is merged.

## Change the model

Edit [models.json](models.json). `model` answers, and should be the one you use
every day. `judge` marks, and must be a different one. Use the names that the host
accepts for a subagent. The checked-in defaults are `opus` and `sonnet`.

## Test the checks themselves

```sh
python3 -B -m unittest discover -s evals
```

This starts no subagents. It also tests the script that `learn` reads past sessions with,
and that every link between the skills works. [GitHub runs it](../.github/workflows/checks.yml)
on each pull request, with the workflow tests.

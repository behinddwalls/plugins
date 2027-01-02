# plugins

Skills that teach AI coding assistants to work the way a principal engineer would: see the full picture first, draw clear boundaries, and keep things simple enough to understand, test, release, and maintain.

One rule sits behind all of it:

> A system that cannot be tested well is not designed or built right.

The skills are written for daily use. They are kept few and short on purpose.

## What is here

Everything ships as one plugin, called `craft`. [The model](craft/skills/architect/references/model.md) holds the ideas behind the skills. Architect reads all of it. The others carry the rules they need and open a section where they need more.

| Skill | What it does | Status |
| --- | --- | --- |
| [agents-md](craft/skills/agents-md/SKILL.md) | Writes or updates a project's `AGENTS.md` from its code, commands and reviews: what an agent would otherwise get wrong, with a short section of goals and decision rules. | Ready to try |
| [architect](craft/skills/architect/SKILL.md) | Takes a problem to a full picture, components, and decisions. Sends the design back if a part cannot be tested or released well. | Ready to try |
| [write](craft/skills/write/SKILL.md) | Drafts and revises work documents in Google Docs or Markdown, from design docs to analyses and release notes. | Ready to try |
| [implement](craft/skills/implement/SKILL.md) | Builds an agreed design or a small fix in checked steps, or adds tests to existing code, then runs verification. | Ready to try |
| [verify](craft/skills/verify/SKILL.md) | Tries an existing change as a user and reports the evidence without editing code or tests. | Ready to try |
| [review](craft/skills/review/SKILL.md) | Challenges your own or someone else's design, diff or code. Gives a verdict, grades each finding Blocking, Major, Minor or Nit, and separates proven problems from missing context and hygiene suggestions. For someone else's pull request, recommends Approve, Request changes or Comment, with comments to tick and post. | Ready to try |
| [pr](craft/skills/pr/SKILL.md) | Opens a pull request for a finished change, works through feedback and failed checks, and merges when you or the project's instructions say so. | Ready to try |
| [triage](craft/skills/triage/SKILL.md) | Sorts new issues: labels them, asks what is missing and links the ones that depend on another. | Ready to try |
| [loop](craft/skills/loop/SKILL.md) | Takes the next labelled issues, several at once, with an agent each. Designs each first if it needs that, builds it, has it reviewed and opens one pull request for it. Also sets this up on a schedule. | Ready to try |
| [learn](craft/skills/learn/SKILL.md) | Finds what you had to correct in real sessions and proposes small, tested fixes to these skills. | Ready to try |

For larger jobs, [optional workflows](craft/WORKFLOWS.md) add deep review, design challenge, parallel implementation and independent verification in Claude Code. They use multiple agents and can cost more. None of the daily skills starts one. Other hosts skip them.

## Install

In Claude Code:

```
claude plugin marketplace add behinddwalls/plugins
claude plugin install craft@behinddwalls-plugins
```

In GitHub Copilot:

```
copilot plugin marketplace add behinddwalls/plugins
copilot plugin install craft@behinddwalls-plugins
```

`copilot plugin update craft` brings in later changes.

In other tools, each folder under `craft/skills/` uses the open [Agent Skills format](https://agentskills.io). Copy the skills you want where your tool loads them. Write works on its own: copy the whole `write/` folder, including its references. Keep agents-md, architect, implement, verify, review, pr, triage and loop side by side for the full flow. Architect and implement include shorter checks if companion skills are unavailable.

## Use it

Start a new session and ask for a design in your own words, such as "design a rate limiter for our webhooks". The agent can pick the skill up by itself, or you can call it directly:

```
/craft:architect a rate limiter for our webhooks
```

It hands back a recommendation, the decisions that are yours to make, a diagram, the components, and the first steps. It does not write code until you agree to the design.

Use **write** to communicate an approach, **architect** to choose it and **review** to challenge it without edits. If you want both a design and a document, architect goes first. If the decisions are already made, start with write.

```
/craft:write Turn our agreed webhook limits into a design doc for review.
/craft:write In the existing Google Doc, revise only the rollout diagram and caption to match our notes.
/craft:write Draft a release note here explaining that the client now resumes interrupted downloads.
/craft:write an analysis for the platform team: did moving the nightly build to the new machines save time?
```

Write follows your directions and project requirements, then a team or repository template, then relevant examples. Its only built-in template is a [design doc](craft/skills/write/references/templates/design-doc.md). A small edit doesn't pull in the full outline.

For [block and architecture diagrams](craft/skills/write/references/diagrams.md), write defaults to editable, hand-drawn Excalidraw files. It embeds the exported image in Google Docs or references it from Markdown, and marks new and changed parts in color and in words.

Choose a destination or let the project's conventions determine where to put a [Google Doc](craft/skills/write/references/formats/google-docs.md) or [Markdown file](craft/skills/write/references/formats/markdown.md). Write asks if the choice is unclear. Editing a Google Doc requires a tool with access. Ask for a draft in the reply to avoid saving a file.

Once you agree, use **implement**. One coding agent builds and checks each change, then follows **verify** by default. A clear small fix needs no separate design step.

```
/craft:implement the webhook rate limiter we agreed on
```

Use **verify** on its own to check work that is already built. Give it the expected behavior and how to run the change, not the builder's verdict. It chooses its checks first and reports what passed, failed, or could not be checked.

```
/craft:verify the eleventh webhook in a minute returns 429 and queues no delivery
```

Use **review** to challenge an existing approach, including code outside a diff. It follows assumptions into unchanged callers and consumers. It reports without editing, and posts comments only when you ask, and only ones whose exact text you have read. For someone else's pull request whose review may be posted, it recommends Approve, Request changes or Comment, and lists each comment with its file, line and exact text, ticked when it recommends posting it, so you untick what you want to hold back. Use **architect** to choose or change the approach.

```
/craft:review the webhook retry change. What happens when the worker also retries?
/craft:review my colleague's pull request 214 and draft comments I can post
```

Review runs by default before presenting a substantial design and after a behavior change, even when verification is blocked. Small fixes get a short pass; trivial edits skip it. The author fixes proven issues in scope and rechecks once. Implementation shares that one repair pass across verification and review, then reports what remains.

Use **pr** once a change is built and checked. It opens the pull request, fixes what reviewers and checks find, and drafts replies for you to post. It merges only when you or the project's `AGENTS.md` say so, and only if the approvals and checks cover the latest commit.

```
/craft:pr open one for this change
/craft:pr go through the comments on 214
/craft:pr merge 214
```

Use **triage** to sort a repository's new issues. It labels each one `ready` when it is clear enough to build, `needs-design` when it needs a choice first, or `needs-input` with a question, and adds `bug` where something is broken. Where one issue needs another done first, it links them with GitHub's issue dependencies. It labels only the issues that people with write access open. For an issue from anyone else, or one that an agent wrote, it suggests a label and sets `needs-input`, and you confirm by swapping that for the label. For someone else's issue, you also say in a comment what to build. Triage never builds anything.

```
/craft:triage
/craft:triage on acme/web
```

Use **loop** to work through the labelled issues. Each run is one round: it takes the oldest issues labelled `ready`, bugs first, and hands each to a worker subagent of its own, which builds it with **implement**. The round then has two fresh reviews of each change, one that follows **review** and one plain review with no skill, combines their findings, and opens one pull request for each issue. Where no issue is ready, it takes the oldest ones labelled `needs-design`, and their workers write an RFC with **architect** and **write**: the problem, the design, and each decision with its reason. Once the RFC is merged, the issue becomes `ready` and a later round builds it. An issue that needs several pull requests in order gets one part at a time, and becomes `ready` again after each part but the last is merged.

Up to three issues are in flight at once, or as many as the repository's `AGENTS.md` says: `in-progress`, or with a pull request waiting for checks, reviews or a merge. A round takes as many as there are free places and works on them at the same time. It skips an issue that waits for an open one, or that would change the same files as one in flight, including those it has just taken. It merges its pull requests one at a time. A comment claims each issue, so two rounds that overlap never work on the same one. If a decision would change the goal, a round asks in a comment and labels the issue `blocked`.

A significant design, such as a new component or a changed stored format, first waits for your approval. You give it with a comment on the RFC's pull request, `approve` and the commit that the round names. It keeps counting while other designs change parts of the same RFC that it doesn't rely on, but not once what its pull request added or changed there is changed. Designs that wait don't count toward that limit. GitHub marks a comment that an agent posts through an app, so a round can tell it from yours. It can't tell if an agent uses your own sign-in, such as `gh` on your computer: there, only the rules stop it.

The repository needs the labels `needs-design`, `ready`, `in-progress`, `needs-review` and `blocked`. Triage never sets `blocked`: a round sets it when it stops. A round creates `needs-approval` itself, and triage creates `needs-input`. The repository's `AGENTS.md` can say:

- that triage sorts its issues, without which triage labels nothing
- which commands to run and which other reviews to do
- where RFCs go
- what only a person may do
- who approves significant designs, and what counts as one
- that agents may merge without asking, and on what conditions. Otherwise, merging is up to you.
- how many issues may be in flight, three if it doesn't say, or another prefix for the rounds' branches than `claude/`

Only people who can write to the repository can tell it what to build.

**Loop** also sets this up in any project. It looks at what the repository already has, asks what agents may merge and what always needs a person, and opens a pull request with those rules. Once they are merged, it runs triage once while you watch, and then schedules triage and the rounds. It can also change or pause a loop. A person merges every pull request unless you say otherwise.

```
/craft:loop
/craft:loop set one up for acme/web
/craft:loop pause the one on acme/web
```

Use **agents-md** when agents keep getting a project wrong, or keep asking you the same things about it. It reads the code, commands, CI, docs and past reviews, then drafts the project's `AGENTS.md`: key concepts, layout, each convention as a rule with its reason and the file that shows it, and the commands that check a change. Every line is something an agent would otherwise get wrong. A short Goals section holds what success means and the rules for the project's own choices, but only what you or the maintainers have decided, or goals you ask it to propose for you to confirm. Otherwise it leaves the section out and asks. It updates existing instructions in place, and you agree to the exact text before anything is saved. The other skills read the goals where they exist and work as before where they don't. An agent then decides alone only when a goal, or a lasting rule the user asked to keep, clearly settles a choice that can be undone.

```
/craft:agents-md for this project
```

Use **learn** at the end of a session, or on past ones, to improve the skills themselves. It keeps private notes on your computer and proposes a change once the same correction shows up in two sessions, or at once if it did serious harm. When the work was outside every skill, it names that work instead of a skill to change. It also suggests notes and rules to merge or remove. You pick what to change. It then writes an evaluation case, makes the smallest fix and opens a pull request only if the new version does better. It runs when you ask, not by itself.

For past sessions it uses [a small script](craft/skills/learn/scripts/sessions.py) that needs Python 3.9+. The script reads the session files your coding tools save on your computer and prints only what you typed, with the reply before it.

```
/craft:learn from this session
/craft:learn from my sessions in this project over the last month
```

## Choose a model

No setup is required. Use your current model for straightforward work. For higher-risk changes, prefer a fresh verifier from another model family. A self-check is useful but not independent.

To set personal preferences, copy the [optional role example](craft/skills/architect/references/model.md#optional-model-preferences) into your tool's user instructions. Craft does not route requests or override your settings. [evals/models.json](evals/models.json) selects the models for evaluations only.

## Check a skill edit

Real use is the main test: **learn** notes whether a problem comes back. When you edit a skill, one command runs the case for that problem once on the old and once on the new wording and says whether the edit helped:

```
python3 evals/run.py architect/museum-loans
```

Once these single runs show no problem, the same command with `--final` runs a final check with two answers from each wording and the skill's standing cases. Both only preview the run. The agent in the session does the rest: ask it to follow the [evaluation guide](evals/README.md), which also covers what each stage can't show, reading the result and adding a case.

## How this repository is maintained

Its issues are sorted by **triage** and worked through by rounds of **loop**, each on a schedule: each round builds one labelled issue, choosing its approach in the same round without a design document, has it reviewed, and merges it where [AGENTS.md](AGENTS.md) allows that. The owner merges significant changes himself. What **learn** finds along the way becomes a new issue. Triage only suggests a label for it, so a person still picks what changes.

## Credits

Some ideas are adapted from [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (MIT). The session script and the cleanup step in **learn** follow ideas from [brainmaxxing](https://github.com/poteto/brainmaxxing), also by Lauren Tan (MIT).

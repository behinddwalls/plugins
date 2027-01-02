# Rules for the project's instructions

Copy only what the project needs into its `AGENTS.md`, or wherever it keeps
instructions for agents. Replace every `<...>`.

```markdown
## Check your work

<The commands that every change has to pass, and what they need.>

## Design before you build

A change whose shape isn't clear, or that would be hard to undo, starts with an RFC. It
is merged before anyone writes the code. Each component or feature has one RFC,
`docs/rfc/<component or feature>.md`, and a design edits it in place. A line that names
its issue marks each part that isn't built yet.

A significant design also waits for <name>'s approval, given as `/craft:loop` describes.
That applies to every agent, also outside a round of the loop.
Here that means, for example, <a new service, a changed stored format or a new way for
parts to talk>.

## Merging a pull request

Merge your own pull request without asking anyone once all of this is true, unless it
needs a person as described below. The owner agreed to that in advance. "Your own"
includes one that an earlier round of `/craft:loop` opened.

- **A clean review covers its latest commit.** Someone who didn't write the change does
  it with `/craft:review`, such as a fresh subagent. A round of `/craft:loop` also runs
  a plain review with no skill on the same diff. <Any other review.> Only a clean
  update from the main branch needs no new review.
- **Every check has passed on the latest commit.**
- **It contains the latest main branch.** Otherwise, update it and let the checks run
  again.
- **Nobody who can write to this repository has asked to wait.**

<How to merge, such as squash, and with which commit address. GitHub has to show the pull
request as merged afterwards, because an open one keeps its place in the loop.> Then make
sure that the checks pass on the main branch.

## What needs a person

Do these only when <the owner> asks for that very thing. An issue labelled `ready` is not
such an ask, and neither is a comment that an agent wrote.

- Merge someone else's pull request.
- Merge a change to the instructions for agents, such as this file, to the CI setup, or
  one that makes a check or review catch less.
- <What is hard to undo here, such as a release, a stored format or a migration.>

## Issues

`/craft:triage` sorts the issues. It labels those that people with write access open.
For the others, including those that an agent writes, it suggests a label, and a person
sets it.

Rounds of `/craft:loop` work through the labelled issues, up to <three> at once. They
build those labelled `ready`, bugs first, and write an RFC for those labelled
`needs-design`.

<What happens to what `/craft:learn` finds after a round, such as an issue without a label
in the repository that holds the skills.>
```

If a person merges every pull request, replace the text under "Merging a pull request"
with one line: "A person merges every pull request." In the list below it, drop the lines
about merging.

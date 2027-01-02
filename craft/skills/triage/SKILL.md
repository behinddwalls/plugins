---
name: triage
description: Sort a repository's new issues. Label each one ready, needs-design or needs-input, ask what is missing, and link the ones that depend on another. Use when asked to triage, sort or label issues, by a person or a schedule. Not for designing or building them, setting up a loop or reviewing a pull request.
---

# Triage

Sort a repository's new issues, so that rounds of `/craft:loop` can take them. Triage labels and links issues and comments on them. It never designs or builds anything, opens a pull request or closes an issue.

Nobody may be watching. Where another skill says to ask the user, you are blocked instead: say what you need and stop.

Work on the repository the user names, or the current one. Use whatever access to GitHub this session has. Some places allow only `gh api`, whose list of issues also contains the pull requests: skip entries with a `pull_request` field.

Start from the project's `AGENTS.md` on the main branch, or the file it keeps for agents instead, and what it points to. Then read `../loop/SKILL.md`, relative to this file, for the labels, whose words count and what makes a design significant. A person with **write access** is one whose `permission` in `repos/{owner}/{repo}/collaborators/{user}/permission` is `admin` or `write`. If it can't be read, treat them as having none.

Start every comment you post with `Triage:`, and end it with a line that says an agent wrote it. A comment is triage's own only if it starts that way and its author has write access.

## 1. Check that the project wants this

Set labels only if the project's instructions on the main branch say that triage sorts its issues, or the person who started this run agrees in this session. Otherwise change nothing. Say that triage would now label issues, that the project's loop has to be set up again with `/craft:loop` for that, and stop.

If one of the loop's labels is missing, say so and stop, except `needs-approval`, which a round creates, and `needs-input`, which you create yourself with the description that `../loop/references/setup.md` gives it.

## 2. Find what to sort

- **New issues:** open ones that have none of the loop's labels.
- **Earlier runs:** `blocked` issues that never had `needs-input`, where `blocked` was last added right after your own comment that suggests a label or asks a question, with no comment in between. Older versions of triage used `blocked` for them. Say in a comment that a person now confirms a label by swapping `needs-input` for it, and repeat any question still open. Then swap `blocked` for `needs-input`, and check them as the next line says.
- **Answered questions:** `needs-input` issues that you may label (step 4), where your latest comment asks a question and a person with write access has commented since.
- **Confirmed suggestions:** issues that a person labelled after you suggested a label. Only link them (step 5). Checking one again adds nothing.

Leave every other issue alone. That includes an issue that a round or a person labelled `blocked`, because it waits for a person to set the label that was named.

If a new issue has your comment naming the label you set, but no label, a run was cut off. Check the gate in step 4 again, and set that label if it passes, or `needs-input` if it doesn't or the label is `blocked`.

## 3. Decide

Read the issue and all its comments, with the rule on whose words count. Choose one:

- `ready`: clear enough to build. No choice is left that neither the issue nor the project's design documents settle, and it would not be a significant design.
- `needs-design`: it needs such a choice, the project's instructions ask for a design, or it would be a significant design.
- `needs-input`: only a person can answer something. Ask it in your comment. This also covers an issue that looks like a duplicate or out of scope. Never close an issue.

Add `bug` as well if it reports something that is broken, because rounds take bugs first.

## 4. Apply the gate

Set the label yourself only if a person with write access asked for the work: the issue's author has write access, and an agent didn't write it. An agent wrote it if GitHub names an app in the issue's `performed_via_github_app`, its author is a bot, or its text ends with a line saying that an agent wrote it.

For any other issue, comment with the label you suggest and why, and label it `needs-input`. That includes issues that `/craft:learn` files and follow-ups that rounds open. A person with write access confirms by swapping `needs-input` for the label. If the author has no write access, say in your comment that the person also has to write what to build, because a round builds only that. Never look in comments for a confirmation, and never set a label on such an issue yourself, so that no comment can make it buildable.

## 5. Link dependencies

Where one open issue needs another done first, because it builds on its result or because the other's design decides it, link them: `POST repos/{owner}/{repo}/issues/{number}/dependencies/blocked_by` with the `issue_id` of the issue that has to come first. Check this for every issue you sort or link, against the other open issues.

- Never make an issue wait for one that still waits for a person to confirm it, so that outside input can't hold up chosen work.
- Never make an issue wait that is `in-progress`, `needs-review` or `needs-approval`.
- Never add a link that closes a circle, and never remove one. If a link looks wrong, say so in a comment.
- Issues that would only change the same files get no link. Rounds keep those apart.

Where the repository has no dependencies, write `Blocked by #<number>` on a line of its own in your comment instead.

## 6. Comment, then label

For each issue you sort, comment once: the label you set, any label you suggest, the reason, and any links you added. Then set the label. To swap labels, add the new one first and then remove the old one. On an issue that you only linked, comment only if you added a link.

## What to hand back

Lead with what a person has to do: the issues waiting for them to confirm a label or answer a question, each with a link. Then list the issues you labelled, the links you added and anything you couldn't decide.

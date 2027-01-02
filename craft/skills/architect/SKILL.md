---
name: architect
description: Architect or design a system, service or single feature before coding. Use when asked to choose or change an approach, plan the structure or decide where a responsibility belongs. For design and documentation, use architect first. Use write for settled decisions and review for critique without edits. Not for small fixes whose shape is already clear.
---

# Architect

Produce a design that is simple to understand, test, release, and maintain. Stop at the design: do not write production code until the user agrees to it.

Read [the model](references/model.md) first. It holds the component card, the gate, and the decision sizes used below.

## 1. Understand the problem

- If there is existing code or documentation, read what the change touches before proposing anything. Reuse what is there.
- If the user names a project to follow, read its rules and folders and follow them. Put each place you would differ under **Decisions for you**, with what following it would look like.
- Read the project's instructions, including any Goals section. Also read `GOALS.md` or `PRINCIPLES.md` if the project already keeps one. Take the success measures from the goals, and let a lasting rule settle what it covers, as the model describes.
- State the problem, who has it, what is out of scope, and how success will be measured.
- Ask the user only what you cannot find out and what would change the design, all in one message and at most three questions. For everything else, make an assumption and list it.
- For a small, reversible choice in one component, briefly check its nearest caller and likely failure. Correct any proven issue in scope and recheck once. Skip review for trivial edits. Answer in a few sentences and stop here, or go straight to "What to hand back" if a document was requested.

## 2. Draw the full picture

One diagram with the users, the parts, the outside systems, and how data flows. Say where each part runs, who runs it, and whether it is released by itself or is a module inside another part. Name the core data and the one owner of each piece of state.

Then follow one concrete request through the picture for each case that behaves differently, such as a person, a bot or an outside service. Use made-up names and values, never real customer data. If something must be registered, issued or set up before the first request, follow that separately, in order, and say who or what starts each step.

## 3. Compare two shapes

Sketch two designs that differ in where the boundaries or the data sit, not just in the tools they use. One of them must be the simplest thing that could work. Pick the one that is easier to test and explain, and say in a sentence or two why the other lost. If the problem is rare or cheap, consider leaving it. Say how often it happens, what it costs and how we would notice it getting worse.

## 4. Detail the components

Fill in a component card for each part you add or change. Then design the errors as the model describes: for each connection, say what happens when it is slow, down, or repeated, which kind of error that is, which component handles it, and what the user sees.

## 5. Settle the decisions

Size each decision as the model describes. For a big one, get a second opinion before recommending:

1. Give a different model, or a fresh session or subagent, the problem and constraints without your answer. If that would send the user's material to a service they have not already approved, ask first.
2. Compare its answer with yours, then ask it to find the weakest point in your design.
3. Tell the user where the two disagreed and what you changed. If no second opinion was possible, say so. Never present your own second pass as one.

Leave big decisions to the user, with your recommendation. Name the goal or lasting rule behind any decision that one settled.

## 6. Review the design at the gate

Before presenting a substantial design, read `../review/SKILL.md` relative to this file with the file reader. Follow it as part of this gate, not as a nested skill or a second round. Include any concerns from the second opinion. If the file is unavailable, use the checks below and trace assumptions through unchanged callers and consumers.

- Name one specific test for each component, its input, and the result you expect. Flag boundaries that require most of the system to run the test.
- Pick the most damaging failure and trace it from where it starts to what the user sees. Look for errors swallowed, retried in two places, or leaving state half-finished.
- Walk through releasing the change, then rolling it back after real data has been written.
- For each part, ask what breaks if it is removed. Flag parts that serve no need today. Before dropping an access check, keep three questions apart: who is calling, which team maintains it, and what it may do. If two callers from one team should get different answers, the team cannot stand in for the permission.

As the author, fix proven in-scope issues together and recheck the affected parts once. Do not restart design or review. Say what changed and what remains, separating open questions from findings. If the gate still fails, say the design is not ready.

## What to hand back

If a document is requested or the project keeps one, hand the design, evidence and open decisions to **write**. Read `../write/SKILL.md` relative to this file if available, otherwise follow the requested format and project conventions. Don't restart design or treat a recommendation as approval.

Write records only what you give it, so mark which decisions are settled. For each component, say where it runs, whether it exists today or has to be built, what it stores, what it looks up and from whom, who checks the caller's identity and who decides what the caller may do.

For a design answer in the conversation, lead with the recommendation, then keep to this order and leave out anything that does not apply:

1. **Recommendation**, in two or three sentences
2. **Decisions for you**, with options and your pick
3. **Problem** and success measures
4. **Full picture**, as a diagram, with the requests you followed through it
5. **Components**, as cards
6. **Errors**, as a table of what fails, its kind, who handles it, and what the user sees; and **release and rollback**
7. **What lost**, and why
8. **Assumptions**, and what was not checked
9. **First steps**: small changes in order, each with the check that proves it

Aim for something a new teammate can read in five minutes.

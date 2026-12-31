# Title: Name the outcome for the reader

For example, **Resume interrupted downloads without starting over**. Replace the title and prompts with the proposal. Adapt or omit sections that don't help the reader. Leave no instructions, placeholders or empty headings in the result.

Under the title, give the author and the created and updated dates when known.

## Background & Justification

Explain why the current system exists, what the problem is, who it affects and why change is needed now. Don't open with a rhetorical question. State what reviewers need to decide.

## Current State

Explain the existing architecture and show its figure before walking its numbered steps. Then follow one concrete request from the person who starts it to the result they see. Name the owners of the data and actions along the way.

## Pain Points

Point to the step that causes trouble. Describe its impact and link to the evidence where available.

## Requirements

List what the design must do (**functional**) apart from how well it must do it (**non-functional**), such as speed, availability, security or cost. Leave out a group that has nothing in it. Take each one from the source. Where a limit matters but nobody has set it, make it an open question instead of inventing a number.

## Proposal

State the change and its outcome in a sentence or two, without step numbers. Then show the proposed architecture and what each part is responsible for, and only after it walk the same request through from start to finish. Make clear what changes, what stays and what is out of scope. For a design in stages, give each stage its own subsection and figure, as [writing style](../writing-style.md) describes.

## Detailed Design

Explain the boundaries, interactions and decisions that make the new path work. For each component, keep these apart, and say so when the design doesn't answer one:

- where it runs, and whether it exists today or has to be built
- what it owns and stores, and what it looks up from another component
- who checks the caller's identity, and who decides what that caller may do

Include the essential contract or schema: key fields, their meaning and how callers use them. Explain how to check the result.

## Trade-offs

Include only for real alternatives. Compare each with today's approach: what improves and what costs more? Explain the choice or leave it open. For complementary stages, omit this section.

*Include each of the next three sections only when the source covers it or the reader needs it to decide or build.*

## Failure Handling & Recovery

Trace a likely failure. What does the user see, what state is left and who can safely resume or undo the work?

## Monitoring & Observability

Name the signal that reveals failure or improvement, who checks it and what action follows. Use agreed limits, not invented guarantees.

## Rollout & Migration

Keep transitions out of the end state. Explain the sequence, compatibility with existing users and data, when to pause or roll back, how to do it and what happens to completed work.

## Open Questions

List unresolved decisions and dependencies, why they matter and what would settle them. Name the responsible role if known.

## Appendix

Optional. Put full worked examples, full schemas, file trees and operating detail here, in order of first reference. Link each mention in the main text to the specific supporting item.

---
name: implement
description: Build and verify an agreed design or a clear small change. Use when asked to implement a plan, add a feature, fix a bug, or add tests to existing code. Not for choosing a design or checking an existing change without editing it.
---

# Implement

One coding agent owns the change and its integration. Respect user and host settings. For straightforward work, use the current model. Only split work that can proceed independently through agreed interfaces.

## 1. Decide what to build and how to check it

Read the request, project instructions, including any Goals section, `GOALS.md` and `PRINCIPLES.md` if the project already keeps one, nearby code and tests first. Follow the project's conventions and any lasting rule in those instructions. Ask before a choice that breaks a lasting rule in the instructions, or that is hard to undo and not agreed. Start from the agreed design's boundaries, errors and first steps. For a small fix, say what should change and what must stay the same. Settle significant design gaps with the user before coding.

Plan verification **before editing**. For each of the user's success measures, name the input, public interface and expected result. Keep the original limits. Find the project's commands and pick the smallest build covering affected callers. Choose checks that fit the change:

| Change | What to check |
| --- | --- |
| Bug | Reproduce it. See the regression test fail before the fix and pass after. |
| Logic | Normal cases, boundaries, invalid input and failures. |
| API | Contract, compatibility with existing clients and integration across both sides. |
| Stored data | Migrate existing data, repeat the operation and try rollback on a disposable copy. |
| Distributed work | Timeouts, partial failure, retries and duplicate delivery. Check the final state. |
| UI | Use the rendered screen. Check interactions, keyboard access and accessible names. |
| Performance | Measure before and after with the same workload and conditions. |
| Refactor | Compare behavior through the same public interfaces before and after. |
| Tests only | Cover what callers rely on, starting with the most damaging failure. Break the code briefly to see each test fail, then restore it. Report bugs found instead of fixing them. |

If a bug's cause is unknown, find it before fixing. Reproduce it, or gather evidence if you cannot. Check what changed just before it began. List the likely causes and, for each, a result that would rule it out. Test one at a time. If you cannot confirm the cause, say so and name the next check. Call a change that only hides the symptom a stopgap.

## 2. Build one working change at a time

Build the smallest useful change you can check on its own. Write a focused test that would survive a rewrite. Test what callers see, not private methods, incidental call order or mocks that copy the code. Wait for the event itself, not a fixed sleep. Check the kind of error, not its wording. A fake must reject what the real thing rejects and be able to return its slow and failed answers. Keep at least one test against the real thing for each important connection, and check that CI runs it.

For new behavior, break the code in the way each new test's name or comment says it catches, not only the easiest way, to see it fail, then restore it. Look at what the test's data can reach: a test passes when its data never gets to the case it names.

- Preserve contracts unless a change was agreed. Skip unrelated cleanup and abstractions without a present need.
- Use the domain's names. Give each piece of state one owner. Keep business rules separate from storage, network and framework code.
- Reuse existing utilities and the standard library. Explain why a new dependency is needed.
- Make recoverable errors explicit to callers. Keep enough context to diagnose important failures without exposing sensitive data in messages or logs. Log a returned error once, at the entry point that received the work, such as the API handler or event consumer. Lower layers add context and pass it up without logging. They log only an error they handle and do not return, usually as a warning.
- Explain non-obvious choices and update affected callers and docs. For a shared interface, document what callers can rely on: units, limits, order, errors, and whether calls can repeat or overlap. Leave out who calls it and how it works inside. State each rule once.

Run the focused check before moving on, then the planned build and tests on the combined change. Diagnose failures. Fix the cause, not the expectation. Search for the same mistake elsewhere. If it can easily be repeated, fix it once in shared code or add a check that catches it. Report copies outside the agreed scope. Revisit a boundary that prevents testing. If blocked, explain why instead of repeating the same attempt.

## 3. Verify before finishing

Unless the user opts out, use the file reader to open `../verify/SKILL.md` relative to this file and follow it now. Do not make a nested skill call.

If that file is unavailable, say so and use these instructions instead: without editing, try the real interface with disposable data in a safe test environment. Check normal use and the most important failure. For each measure, report steps, expected and observed results, and whether it passed, failed or was blocked.

- **Independent check:** Prefer this for high-risk work when authorized. Use a fresh context, ideally another model family. Send the verification instructions with only the original request, success measures, changed version, how to run it and constraints. Let the verifier choose its checks before sharing conclusions, results or gaps. For a single exchange, compare evidence after it returns.
- **Self-check:** If working in the same context, use the plan made before coding. Say it was not independent.

## 4. Review the change

Review behavior changes even if verification was blocked or skipped. Read `../review/SKILL.md` relative to this file and follow it without a nested skill call. For a small fix, briefly check its caller, likely failure and regression test. Skip trivial edits. If the file is unavailable, trace the change through unchanged callers and consumers, checking contracts, failure paths, tests and project conventions.

If either check proves an issue in scope, fix those issues together as the author. Verification and review share **one repair pass**. Leave open questions and optional cleanup alone. Rerun affected checks, verify the revised version unless opted out, and recheck the findings once. Do not restart the flow or count earlier results as proof for changed behavior. If checks remain blocked or problems remain, report them and stop.

Lead with the outcome, what changed and why. Report the evidence and what was independent. Separate assumptions and skipped checks from results. Never call the change verified unless every measure and required check passed.

Stop there unless the user asked for a pull request or a merge. If they did, read `../pr/SKILL.md` relative to this file and follow it. If it is unavailable, use the project's rules.

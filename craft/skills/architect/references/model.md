# The model

How we design, build, verify, and review systems. Architect reads all of this page. The other skills carry the rules they need and open a section where they need more.

> A system that cannot be tested well is not designed or built right.

## Design from the outside in

1. **Problem.** Say who needs what, what is out of scope, and how we will know it works. Name the limits that matter, such as load, latency, cost, or privacy.
2. **Full picture.** Show the system on one diagram: its users, its parts, the outside systems it depends on, and how data flows between them.
3. **Data.** Define the core data before the logic. Every piece of state has one owner, and only the owner changes it.
4. **Components.** Give each one a card (below).
5. **Failure.** For each connection between parts, say what happens when it is slow, down, or repeated, and who handles the error. See [Design the errors](#design-the-errors).

Before settling, sketch a second design that is really different, and say why it lost.

### Component card

| Question | A good answer |
| --- | --- |
| What is its job? | One sentence. If it needs "and", consider splitting it. |
| What does it own? | The state and rules that nothing else may change. For each field it stores, why its own job needs it. What only a caller cares about, such as the caller's own IDs, stays with the caller. |
| How do others use it? | A small interface that hides how it works inside. |
| How does it fail? | The errors its callers can see, and what each caller should do about them. |
| What does it depend on? | A short list, with no cycles. |
| How is it tested alone? | Through its interface, without starting the whole system. |
| How is it released and rolled back? | The steps, what must ship with it, and the measured limit that means roll back. |
| How do we know it works in production? | The signal we would check first. |

**The gate:** if any answer is missing, or testing it needs most of the system running, change the design. Do not plan to fix it with more tests.

## Design the errors

Errors are part of the interface, so decide them with the design and not while coding. Sort each one into a kind:

| Kind | Example | What to do |
| --- | --- | --- |
| **Expected** | Invalid input, not found, payment declined | Return a named result that the caller can act on. |
| **Temporary** | Timeout, dependency busy | Retry a limited number of times, with growing waits, and only if repeating is safe. Then use a planned fallback or fail clearly. |
| **Bug** | A state that should be impossible | Stop that operation and raise an alert. Do not guess or carry on with bad data. |

- Handle an error where something can be done about it. Everywhere else, pass it up with context. Never swallow it.
- Retry in one layer only. Retries stacked across layers turn a small outage into a big one.
- When work takes several steps, imagine a crash after each one. Say what state is left and what picks the work up again. If nothing does, the design is not finished. Save state before sending a message that depends on it.
- Never report success for work that did not happen. Make skipped work visible to the caller, and refuse to start when a requested setting cannot be honored.
- Turn errors into user messages in one place, at the edge. Tell the user what happened and what they can do. Keep internal details and secrets out of the message, and what is needed to diagnose it in the logs.
- Every error in the design has a test that causes it.

**In review**, trace a failure or reproduce it safely: send bad input, time out a dependency, stop halfway, or run it twice. Look for swallowed errors, unlimited retries, half-finished state, and messages that leak details or help nobody.

## Keep it simple

- Start with the fewest parts that work. Split a part only when the pieces change, scale, fail, or get released for different reasons.
- Use the project's conventions and the names people use for the problem. Reuse existing tools before adding dependencies.
- Each layer, service, or abstraction must serve a need that exists today. Otherwise remove it.
- Remove before you add. When a new need does not fit, reshape the design instead of working around it.
- Keep business logic free of network, storage, and framework code. Check outside data once, where it enters.
- Someone new should be able to find where a thing happens, and what can change it, without a guide.

## Size the decision

Ask two questions: how hard is it to undo, and how much does it touch?

| Decision | What to do |
| --- | --- |
| **Small:** easy to undo, stays in one component | Decide, and move on. |
| **Medium:** easy to undo, touches several components | Write down the choice and the reason in a line or two. |
| **Big:** hard to undo, such as stored data, public interfaces, security, or a core technology | Compare at least two options, recommend one, and get a second opinion. A person decides. |

A second opinion comes from a different model when one is available, or from a fresh session when not. Give it the problem and the constraints first, and your answer only after it has formed its own. If a quick experiment can settle the question, run it instead of debating.

## Decide from the project's direction

A project keeps goals, which say what success means, and principles, which say how its owner decides, in sections of its `AGENTS.md` or in `GOALS.md` and `PRINCIPLES.md` that it points to. Read them wherever they are. Without them, work as this page describes.

- **Decide alone** when a goal or principle clearly settles the choice and it can be undone. Name the one you used.
- **Otherwise, size the decision** as above. A choice that is hard to undo still goes to a person, even when a principle covers it. Ask as well when two principles disagree and the files don't say which wins.
- When the user settles something the files did not cover, offer the answer as a new principle, in the place the project keeps them, so that it is asked only once.
- Never stretch a principle to avoid asking. If following one would give a bad result, say so instead of working around it.

What the user says now wins over them. Goals and principles guide choices and never grant permission for an action that needs it, even when they sit in `AGENTS.md`: only a rule there that says so grants it.

## Responsibilities

| Skill | Produces | Done when |
| --- | --- | --- |
| **architect** | Full picture, component cards, decisions | Every card passes the gate |
| **write** | A work document for its readers | The answer or agreed work, and what is still open, are clear without the conversation |
| **implement** | Small changes that each work on their own | Each change has a passing check and matches the design |
| **verify** | Evidence from using the real system as its users do | Each success measure from the problem is shown to hold |
| **review** | A verdict on a design or change, and a challenge to it | Proven issues, missing context and useful hygiene suggestions are distinguished |
| **pr** | A pull request, then the change on the main branch when the user or the project's instructions say so | Main contains the version that was approved and checked, and its checks pass |
| **triage** | Labels and dependency links for a repository's new issues, or a question | Every new issue has a label or a question, and only a person with write access made a stranger's or an agent's issue buildable |
| **loop** | One pull request for each labelled issue that a round takes, up to the free places, with its design or the change, or a comment that says what blocks it. Its setup runs triage and the rounds on schedules | A fresh reviewer checked it, the project's checks pass, the issue's label says what happens next, and no more issues are in flight than allowed |

The implementer makes it work. The verifier determines whether it works. Neither redefines success.

- Design chooses the approach. Writing communicates it. Review challenges it without editing. Follow assumptions through both changed and unchanged parts. Give evidence and the smallest correction, not a list of preferences.
- Review substantial designs at the gate and behavior changes after implementation, even if verification is blocked. Check small fixes briefly and skip trivial edits. Standalone review reports without editing.
- Only the author repairs proven issues in scope. Recheck once, then report what remains. Implementation shares one repair pass across review and verification. Verify the revised behavior, not the earlier version.
- One coding agent owns integration. Only parallelize independent work with agreed interfaces.
- Give a fresh verifier the original request, measures, changed version, run instructions and constraints. Let it choose its checks before it sees the builder's conclusions. For a self-check, plan before coding and say it was not independent.
- Match the effort to the size. A small fix needs a sentence of design, not a document.
- If a later stage shows that the design is wrong, flag the decision for the author. Do not let the code drift from it.
- Test behavior that users of the code can observe. A test should fail when the behavior breaks, and survive a rewrite of the internals.
- "It compiles" and "it should work" are not evidence. Say what was run, what happened, and what was not checked.

## Write plainly

Use short sentences and common words in designs, code comments, and pull requests. Give each thing one name, keep it, and say what it is where it first appears. Lead with the decision or result in a reply. For a document, follow the reader's needs and the project's template. Cut anything the reader would not miss.

## Optional model preferences

Use the current model for straightforward work. Respect the user's choices and the host's limits. For independent verification, prefer another model family, then a fresh context. If neither is available, check with the current model and say what was and was not independent.

These are starting suggestions, not benchmark winners or defaults. Do not apply them unless the user opts in. To opt in, copy this example into your tool's personal instructions and adapt it to the models and effort levels it supports:

```text
For Craft, prefer these models and reasoning efforts when available and authorized:
Design: Claude Opus 5.6, xhigh
Implementation: Claude Opus 5.6, high (xhigh for complex changes)
Independent verification: GPT-6.3 Astra, high
Independent review: GPT-6.3 Astra, xhigh
Simple exploration: Claude Sonnet 5.6, medium
```

These are roles, not commands. Craft does not switch models. Use the host's controls if a manual choice is needed.

---

Some ideas here are adapted from [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (MIT).

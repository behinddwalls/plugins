---
name: verify
description: Check an existing change against the user's success measures without editing code or tests. Use when asked to verify a fix, try a feature end to end, or show whether the result works. Not for implementing changes or critiquing designs or code.
---

# Verify

The implementer makes it work. The verifier determines whether it works. Neither redefines success. Do not edit source, tests or expected results.

## 1. Choose the checks before reading the verdict

Start from the project's `AGENTS.md`, or the file it keeps for agents instead, and what it points to. Then take the original request, success measures, changed version, run instructions and constraints. Without a handoff, find these in the request, agreed design, those instructions, including any Goals section, `GOALS.md` if the project already keeps one, and change under test. Check only the goals this change affects. Do not infer the right answer from the new code. Ask for a missing expectation or mark that measure blocked.

Respect user and host settings. Use the current model for straightforward checks. For high-risk work such as migrations, prefer an independent check when authorized. Use a fresh context with another model family if possible, otherwise the same model. Send only these instructions and the inputs above. If you are that verifier, do the checks yourself.

For each measure, choose your own input, interface and expected result **before** reading the implementer's conclusions or test results. Include what must not change. If you built it in this context, use the plan made before coding. If you already saw the results, say so. Still run the checks, but do not claim independence.

## 2. Try the change

- Confirm you are running the changed version. Use a local or approved test environment and disposable data. Do not deploy, touch production data, or trigger real payments or messages. If you cannot isolate a check safely, mark it blocked.
- Use the actual screen, command, API, or public library call. Try the normal case, the most damaging likely failure, and any boundary the measure depends on. Check the state left behind, not just the response. For example, after a rate limit rejects a request, check that no delivery was queued. Give any check that can hang (a prompt, a lock, a server) a time limit of its own, so later checks still run. Report reaching it as a failed check, with what was still running.
- Compare actual numbers with the requested limits under the stated conditions. Only then compare notes with the implementer. A mock, a build or someone else's test report cannot prove a path you did not exercise.

## What to hand back

Lead with whether the change met all the measures. Name the version, environment and which checks were independent. Give one short result per measure:

- **Passed**: how to repeat the check, what you expected, and what you observed.
- **Failed**: the smallest example that shows the difference between expected and actual results.
- **Blocked**: what you could not check, why, and what would let you check it.

List assumptions separately. One failed or unchecked measure means the change is not verified.

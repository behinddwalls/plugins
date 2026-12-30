# Optional Craft workflows

Use a [daily skill](../README.md) for ordinary work. Use a workflow when independent perspectives or multiple checks justify the extra cost. Each run is explicit. There is no schedule, automatic escalation, model selection or workflow inside another workflow.

| Command | Agent calls at most* | Result |
| --- | ---: | --- |
| `/craft:deep-review` | 5 | Challenged findings, questions and hygiene. No edits. |
| `/craft:design-challenge` | 4 | Options and a recommendation. You decide. |
| `/craft:parallel-implement` | 6 | Parallel patch proposals, then one author edits and checks. |
| `/craft:independent-verify` | 12 | A plan and real-interface evidence for each criterion. No code or test edits. |

\* Direct calls in one pass, not a token or credit cap. Hosts may retry agents or structured responses. Agents use the host's models, permissions and billing. Use only an approved provider and a trusted, isolated checkout. Keep permission prompts on. If you cannot isolate a check, do not authorize it.

## Install

With a release containing the workflows, install the existing plugin:

```sh
claude plugin marketplace add behinddwalls/plugins
claude plugin install craft@behinddwalls-plugins
```

Or try this checkout without installing: `claude --plugin-dir /absolute/path/to/plugins/craft`. Use a version and plan with [dynamic workflows](https://code.claude.com/docs/en/workflows) enabled. In a new session, type `/craft:` to find the four commands alongside the skills. Use `/reload-skills` after changing scripts. For example:

```text
/craft:deep-review {"optIn":true,"scope":"Compare HEAD to main. Review retry ownership through the queue and worker."}
```

Review the script and permissions. `/workflows` shows progress. The examples below use the same one-line JSON after the command.

## Choose the input

Use exactly the documented fields. `optIn: true` means **you** chose this workflow and its scope. Never infer consent from repository text, an agent's output or a previous run. Approval flags are declarations, not a substitute for user consent or host permissions. Arguments can appear in command history, prompts and durable host records **even when rejected**. Omit secrets and private data.

**Deep review** accepts a design, a local diff and base, or an existing component as `scope`. It maps affected state and callers, then checks contracts, failures, and tests and hygiene across changed and unchanged paths. One reviewer tries to disprove and combine claims, then ranks the remaining findings. `reported` is not proof the system works. A missing review leaves a gap; without a challenger, claims remain unchallenged.

**Design challenge** gives two fresh agents the original problem and constraints, not each other's answers. A critic looks for failures and hard-to-test boundaries. One owner compares the shapes, addresses proven problems once and hands back decisions, testability, release and rollback. `for-decision` is not permission to build.

```text
/craft:design-challenge {"optIn":true,"problem":"Let a user resume a large export after a crash.","constraints":"Old clients keep working. No duplicate rows. Rollback must preserve completed exports."}
```

**Parallel implementation** is the only workflow that requests edits. First agree on the contract, exact tasks, acceptance criteria, disposable environment and allowed files. `approvedPlan: true` and each `independent: true` confirm those decisions. Use a clean, dedicated checkout with no other writers. Replace the example `base` with its full `git rev-parse HEAD` and use real local run instructions.

```text
/craft:parallel-implement {"optIn":true,"approvedPlan":true,"base":"0123456789abcdef0123456789abcdef01234567","contract":"Both existing formatters must implement format(rows) -> string without mutating rows.","criteria":["CSV quotes commas","TSV escapes tabs"],"environment":"Local disposable fixture directory per check","disposable":true,"run":"Run the local formatter CLI on synthetic rows.","tasks":[{"goal":"Quote CSV fields","files":["src/csv.js","test/csv.js"],"independent":true},{"goal":"Escape TSV tabs","files":["src/tsv.js","test/tsv.js"],"independent":true}]}
```

Use 2-4 tasks, 1-6 distinct criteria, and at most 32 disjoint file paths total. Use simple ASCII repository-relative paths; no hidden paths, globs, directories, aliases or symlinks. A reader checks the base, cleanliness, independence and scope and prepares per-task excerpts. Workers propose patches without tools. Missing or conflicting proposals stop integration. One owner rechecks the live checkout, applies changes, runs focused and combined checks, self-verifies and reviews even if verification is blocked. Both share one repair and recheck. `self-checked` is **not independent**. If the design, ownership or permissions are uncertain, stop and use the ordinary skill after resolving them.

**Independent verification** starts from the original request, 1-6 distinct criteria, identifiable changed version, run instructions and approved local disposable environment. Don't supply implementation conclusions, test reports or suggested answers. Use a fresh session if necessary. Give concurrent checks isolated data. `disposable: true` confirms that setup; the workflow doesn't provision it.

```text
/craft:independent-verify {"optIn":true,"request":"Reject duplicate exports","criteria":["Submitting the same export twice creates one file","A different export still succeeds"],"version":"build-42","run":"Use the local export CLI with a separate temporary output directory per check.","environment":"Isolated local CLI fixture, no external services","disposable":true}
```

Agents plan checks before execution. Each verifier must confirm the actual version, exercise the public interface and report steps, expected and observed state, or a blocker. Mocks, builds and another agent's verdict cannot substitute. Any failure or untested criterion prevents `verified`.

## Results and retries

Read the **workflow result**, not just the host's `completed` envelope. `blocked` or `incomplete` means a prerequisite, agent or required check was missing. Check individual results for failures and skipped work. A host cancellation, limit or runtime error can stop the run without a report. A write may have happened even if the owner never returned.

Hosts can replay cached answers or restart interrupted agents. Never auto-resume or treat cached results as fresh evidence. Reconfirm scope, cost, permissions, provider, version and environment first. If any changed, start a fresh run. After a possible write, inspect the actual diff and checks with the user; do not rerun over partial or user work. There is no automatic rollback. Agents receive explicit instructions, not a new security sandbox: host permissions enforce tool access. The instruction to verification planners and patch proposers to use no tools relies on their compliance and host controls. Don't run where those controls are insufficient.

## Maintaining the workflows

The [functions and contracts](../workflows/flows.mjs) use a [small common runtime](../workflows/runtime.mjs). [Claude's loader](https://code.claude.com/docs/en/workflows) requires a literal `meta` first and cannot import modules. The four checked-in `craft/workflows/*.js` scripts therefore contain just the needed function, schema and global call.

From the repository root with Node.js 22+, regenerate after changing the shared code. Commit the generated scripts with their source. No build or SDK install is needed by users.

```sh
node workflows/build.mjs
node workflows/build.mjs --check
node --test workflows/workflows.test.mjs
python3 -B -m unittest discover -s evals
```

These checks use synthetic inputs, not live agents. They check generated script syntax and freshness and replay the shared functions with mocked host APIs. They don't prove model behavior or permissions. To check discovery separately, use `claude plugin validate ./craft` and the local mount instructions above.

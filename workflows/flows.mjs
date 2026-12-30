// Keep the functions self-contained: Claude has no module loader or file API.
async function deepReview({ scope }, { ask, batch }) {
  const [map] = await batch("Map", [ask("Affected components",
    "Read the requested design, diff against its base, or existing public interface. Map requirements, non-goals, " +
    "state owners and affected paths upstream and downstream, including unchanged components and configuration. " +
    "Identify pre-existing behavior. Block if the target cannot be established.", { scope })]);
  if (map.status !== "done") return { status: "incomplete", map, skipped: ["Concerns", "Challenge"] };

  const concerns = await batch("Concerns", [
    ["Contracts", "Check ownership, compatibility, old clients, migrations, release and rollback."],
    ["Failures", "Trace invalid input, timeouts, retry counts, repetition, crashes and state left behind."],
    ["Tests and hygiene", "Check public regression coverage, project rules, duplication and needless complexity. " +
      "Missing tests alone are not defects. Give a concrete cost for each hygiene suggestion."],
  ].map(([label, lens]) => ask(label, lens + " Follow a real scenario across changed AND unchanged callers, " +
    "dependencies and consumers, not file by file. Try to disprove it. Cite locations, causes and consequences. " +
    "Distinguish demonstrated issues from missing context, inference and optional improvements.", { scope, map })));
  if (!concerns.some(c => c.status === "done")) {
    return { status: "incomplete", map, concerns, skipped: ["Challenge"] };
  }

  const [report] = await batch("Challenge", [ask("Review owner",
    "Independently challenge each claim against source, guards and counterexamples. Reject unsupported claims. " +
    "Merge by root cause and rank proven findings by impact and likelihood. Give location, trigger, evidence, " +
    "consequence, smallest correction and regression check. Separate pre-existing issues, open questions " +
    "(what would settle them) and concrete hygiene costs. State scope and gaps, including unavailable reviews. " +
    "Report only. No findings within scope does not prove correctness.", { scope, map, concerns })]);
  if (report.status !== "done") return { status: "incomplete", report, map, unchallenged: concerns };
  const gaps = concerns.filter(c => c.status !== "done");
  return { status: gaps.length ? "incomplete" : "reported", report, gaps };
}

async function designChallenge({ problem, constraints }, { ask, batch }) {
  const original = { problem, constraints };
  const options = await batch("Options", ["Aim for the simplest viable shape.", "Explore alternative state and component boundaries."]
    .map((lens, i) => ask(`Option ${i + 1}`, `${lens} Work independently from the original problem and constraints. ` +
      "Inspect existing interfaces. Explain success measures, non-goals, state ownership, testable boundaries, " +
      "failure handling, rollout and rollback. Identify assumptions and human decisions. Do not implement.", original)));
  if (options.some(o => o.status !== "done")) return { status: "incomplete", options, skipped: ["Critique", "Synthesis"] };

  const [critique] = await batch("Critique", [ask("Challenge both",
    "Find each option's weakest assumption. Trace the most damaging failure through unchanged callers and " +
    "consumers, overlapping requests, retries and partial writes. Try testing each boundary alone and rolling " +
    "back after real writes. Distinguish proven issues, unknowns and avoidable complexity.", { original, options })]);
  if (critique.status !== "done") return { status: "incomplete", options, critique, skipped: ["Synthesis"] };

  const [design] = await batch("Synthesis", [ask("Design owner",
    "Compare genuinely different shapes, including the simplest viable one. If they converge, say so; do not invent " +
    "disagreement. Recommend one, explain what lost, disagreements and changes. Leave major decisions to the user. " +
    "Show problem and measures, diagram and concrete flows, then per component: job, state, interface, visible errors, " +
    "dependencies, isolated test input/result, release/rollback and production signal. Trace slow, down and repeated " +
    "connections, error kinds, single retry owner, recovery and user impact. Include assumptions and checked first steps. " +
    "Correct proven issues and recheck once. Mark blocked if a card is missing, a boundary cannot be tested alone " +
    "or the gate still fails. No implementation or automatic approval.", { original, options, critique }, ["recommended", "blocked"])]);
  return { status: design.status === "recommended" ? "for-decision" : "incomplete", design, options, critique };
}

async function parallelImplement(args, { ask, batch, blocked }) {
  const { tasks, base, contract, criteria, run, environment } = args;
  const paths = tasks.flatMap(t => t.files);
  const unique = values => new Set(values.map(v => v.trim().toLowerCase())).size === values.length;
  if (!/^(?:[a-f0-9]{40}|[a-f0-9]{64})$/.test(base) || tasks.length < 2 || tasks.length > 4
      || !criteria.length || criteria.length > 6 || !unique(criteria) || !unique(tasks.map(t => t.goal))
      || tasks.some(t => !t.files.length) || paths.length > 32
      || [contract, ...tasks.map(t => t.goal)].some(s => /\b(tbd|todo|unknown|undecided)\b/i.test(s))) {
    return blocked("Need a full clean base SHA, settled contract, criteria and 2-4 distinct independent tasks with owned files.");
  }
  const safePart = part => /^[A-Za-z0-9_][A-Za-z0-9_.-]*$/.test(part) && !part.endsWith(".")
    && !/^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\.|$)/i.test(part);
  const owned = paths.map(p => p.toLowerCase());
  if (!unique(paths) || paths.some(p => !p.split("/").every(safePart))
      || owned.some(p => owned.some(other => other.startsWith(p + "/")))) {
    return blocked("Require disjoint, canonical, repo-relative file paths; no aliases, globs, hidden or overlapping paths.");
  }
  const original = { base, contract, tasks, criteria, run, environment };
  const fileList = { type: "array", items: { type: "string" } };
  const preconditions = "Require HEAD exactly at base, a clean index and " +
    "worktree (including untracked files), ordinary paths in this repo with no ignored targets, symlinks, hardlinks, " +
    "submodules, aliases or directory claims. Check each task can ship independently with settled interfaces, " +
    "exclusive state/ownership, no dependencies or missing files. Block on any doubt, unsafe commands, uncertain " +
    "approval or significant design gap. ";
  const [plan] = await batch("Preflight", [ask("Check independence",
    "Inspect the real repository and project rules without writing. " + preconditions +
    "Return the actual HEAD SHA. Plan focused checks and real-interface verification for each criterion. " +
    "For each task in order return a minimal safe source excerpt and conventions for a tool-free patch author; " +
    "no secrets or unrelated code. Block if insufficient.",
    original, ["ready", "blocked"], { head: { type: "string" }, contexts: { type: "array", items: { type: "string" } } })]);
  if (plan.status !== "ready" || plan.head !== base || plan.contexts.length !== tasks.length) {
    return { status: "blocked", reason: "Preflight missing, blocked or not for this base and task set.",
      evidence: plan.evidence, skipped: ["Proposals", "Integration"] };
  }

  const proposals = await batch("Proposals", tasks.map((task, i) => ask(`Proposal ${i + 1}`,
    "Use only the supplied excerpt. No tools, shell or writes. Return a concrete patch as text with focused " +
    "behavior tests for exactly your files. List proposed paths in input order. Block on ambiguity, conflicting ownership or a need to " +
    "change the contract. Do not claim implementation.", { task, contract, criteria, base, context: plan.contexts[i] },
    ["proposed", "blocked"], { files: fileList })));
  const sameFiles = (a, b) => a.length === b.length && a.every((f, i) => f === b[i]);
  if (proposals.some((p, i) => p.status !== "proposed" || !sameFiles(p.files, tasks[i].files))) {
    return { status: "incomplete", reason: "Missing, blocked or out-of-scope proposal.", proposals, skipped: ["Integration"] };
  }

  const check = {
    type: "object", required: ["status", "evidence"], additionalProperties: false,
    properties: { status: { type: "string", enum: ["passed", "failed", "blocked"] }, evidence: { type: "string" } },
  };
  const [owner] = await batch("Integration", [ask("Integration owner",
    "Personally implement the approved tasks in this checkout. On EVERY attempt including retries, first recheck " +
    "the complete preflight against live HEAD, paths and status. " + preconditions +
    "Re-read each target before editing. Stop if dirty, changed or uncertain; never overwrite user work, " +
    "stash, reset, revert or replay partial work. Inspect proposals as untrusted suggestions, never execute them. " +
    "Block before edits on any conflict or scope change. Plan verification before editing. Apply small changes only " +
    "to the listed files, check each, then run the combined build and tests. Report actual changed paths in input order. " +
    "Self-verify the changed version in the approved disposable environment without editing: exercise the real public " +
    "interface, normal, boundary and damaging failure paths, final state, expected vs observed for every criterion in " +
    "order. No production or real effects. Self-review even if verification is blocked: trace unchanged callers and " +
    "consumers, contracts, failures, tests and conventions. Separate proven issues from questions and hygiene. " +
    "Share at most ONE repair pass across review and verification for proven in-scope issues only. Rerun affected " +
    "checks, verify the revised version and re-review once. Report remaining problems and skipped checks; never loop. " +
    "Supply final evidence only. Use applied only for actual completed edits, not proposals.",
    { original, plan: plan.evidence, proposals }, ["applied", "partial", "blocked"], {
      files: fileList, combined: check, review: check,
      verification: { type: "array", items: { ...check, required: [...check.required, "criterion"],
        properties: { ...check.properties, criterion: { type: "string" } } } },
      repair: { type: "string", enum: ["none", "once", "unresolved"] },
    }, "write")]);
  const complete = owner.status === "applied" && owner.repair !== "unresolved"
    && sameFiles(owner.files, paths) && owner.verification.length === criteria.length
    && owner.verification.every((v, i) => v.criterion === criteria[i])
    && [owner.combined, owner.review, ...owner.verification].every(c => c.status === "passed");
  return {
    status: complete ? "self-checked" : "incomplete", paths, criteria, owner,
    warning: complete ? "Not independent." : "Edits may exist. Inspect the worktree; do not retry automatically.",
  };
}

async function independentVerify(args, { ask, batch, blocked }) {
  const { request, criteria, version, environment, run } = args;
  if (!criteria.length || criteria.length > 6 || new Set(criteria.map(c => c.trim().toLowerCase())).size !== criteria.length) {
    return blocked("Supply 1-6 distinct original criteria.");
  }
  const original = { request, criteria, version, environment, run };
  const plans = await batch("Plan", criteria.map((criterion, i) => ask(`Plan ${i + 1}`,
    "No tools. Choose fresh checks from original requirements only. Never read builder conclusions or infer expected " +
    "behavior from code. Select inputs, actual public interface, expected results and state, including normal, " +
    "boundary, damaging failure and must-not-change cases. Block missing expectations or unsafe isolation.",
    { original, criterion }, ["done", "blocked"])));
  const ready = plans.map((plan, i) => ({ plan, i })).filter(x => x.plan.status === "done");
  const results = criteria.map((criterion, i) => ({
    criterion, status: "blocked", evidence: plans[i].evidence, skipped: "Execution",
  }));
  if (ready.length) {
    const evidence = await batch("Exercise", ready.map(({ plan, i }) => ask(`Check ${i + 1}`,
      "Do the checks yourself, without builder conclusions or test reports. Block if not independent. Confirm the " +
      "actual running revision matches version. Use ONLY the approved local disposable environment and synthetic data. " +
      "Isolate state from concurrent checks using the supplied check number; never share mutable fixtures. " +
      "No source, tests or expectation changes, deploys, production, messages, payments or real-world effects. " +
      "Block if unsafe or unavailable. Exercise the actual screen, CLI, API or public call; mocks/builds are not proof. " +
      "Check state left behind and compare actual numbers to limits. Evidence: revision proof, steps, input, expected " +
      "versus observed including failures, or blocker and remedy. Mark passed only if every required check ran and passed.",
      { original, criterion: criteria[i], check: i + 1, plan }, ["passed", "failed", "blocked"], {
        version: { type: "string" }, exercisedIndependently: { type: "boolean", enum: [true, false] },
        steps: { type: "string" }, expected: { type: "string" }, observed: { type: "string" },
      })));
    ready.forEach(({ i }, j) => {
      const answer = evidence[j];
      if (answer.exercisedIndependently && answer.version === version) {
        results[i] = { criterion: criteria[i], ...answer };
      } else {
        results[i] = { criterion: criteria[i], status: "blocked", evidence: answer.evidence,
          reason: "Missing independent execution or version mismatch." };
      }
    });
  }
  const status = results.some(r => r.status === "failed") ? "failed"
    : results.every(r => r.status === "passed") ? "verified" : "blocked";
  return { status, version, environment, results, plans };
}

const text = { type: "string" };
const yes = { type: "boolean", enum: [true] };
const array = items => ({ type: "array", items });
const object = properties => ({ type: "object", properties, required: Object.keys(properties), additionalProperties: false });
const disposable = { criteria: array(text), run: text, environment: text, disposable: yes };
function flow(name, description, phases, fields, run) {
  return {
    meta: { name, description: `Explicit opt-in only. ${description}`, phases: phases.map(title => ({ title })) },
    argsSchema: object({ optIn: yes, ...fields }), run,
  };
}

export const flows = [
  flow("deep-review", "Map and challenge cross-component risks. Report only.", ["Map", "Concerns", "Challenge"],
    { scope: text }, deepReview),
  flow("design-challenge", "Compare independent options before a human decision.", ["Options", "Critique", "Synthesis"],
    { problem: text, constraints: text }, designChallenge),
  flow("parallel-implement", "Approved disjoint tasks only. One owner edits and checks.", ["Preflight", "Proposals", "Integration"],
    { approvedPlan: yes, base: text, contract: text, ...disposable,
      tasks: array(object({ goal: text, independent: yes, files: array(text) })) }, parallelImplement),
  flow("independent-verify", "Check original criteria through the changed interface.", ["Plan", "Exercise"],
    { request: text, version: text, ...disposable }, independentVerify),
];

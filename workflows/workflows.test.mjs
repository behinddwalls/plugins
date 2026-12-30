import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { readFileSync, readdirSync } from "node:fs";
import test from "node:test";
import { flows } from "./flows.mjs";
import { execute } from "./runtime.mjs";

const dir = new URL("../craft/workflows/", import.meta.url);
const built = spawnSync(process.execPath, ["workflows/build.mjs", "--check"], {
  cwd: new URL("../", import.meta.url), encoding: "utf8",
});
assert.equal(built.status, 0, built.stderr);

// Check the actual packaged bodies without evaluating files or user input. Replay the
// byte-identical imported functions with Claude's literal data and a mocked host API.
const packaged = new Map();
for (const { meta, run, argsSchema } of flows) {
  const script = readFileSync(new URL(`${meta.name}.js`, dir), "utf8");
  const literal = script.match(/^export const meta = ([\s\S]*?\n\})\n/)[1];
  assert.deepEqual(JSON.parse(literal), meta);
  assert.ok(script.includes(execute.toString()) && script.includes(run.toString()));
  assert.doesNotMatch(script, /\b(import\s*\(|require\s*\(|Date\.now|Math\.random|eval\s*\()/);
  const syntax = spawnSync(process.execPath, ["--check", "--input-type=commonjs"], {
    input: `async function workflow(args, agent, parallel, phase) {\n${script.replace(/^export /, "")}\n}`,
    encoding: "utf8",
  });
  assert.equal(syntax.status, 0, syntax.stderr);
  const schema = JSON.parse(script.match(/^const input = (.+)$/m)[1]);
  assert.deepEqual(schema, argsSchema);
  assert.ok(script.endsWith(`return await execute({ args, agent, parallel, phase }, input, ${run.name})\n`));
  packaged.set(meta.name, { schema });
}
assert.deepEqual(readdirSync(dir).sort(), flows.map(f => f.meta.name + ".js").sort());

const answer = (status = "done", evidence = "observed", fields = {}) => ({ status, evidence, ...fields });
async function simulate(name, args, replies = {}) {
  const { meta, run } = flows.find(f => f.meta.name === name);
  const phases = [], calls = [], widths = [];
  const ctx = {
    args,
    phase: title => phases.push(title),
    parallel: jobs => {
      widths.push(jobs.length);
      return Promise.all(jobs.map(start => start()));
    },
    agent: async (prompt, options) => {
      const { label, schema, ...rest } = options;
      assert.deepEqual(rest, {}); // No model overrides.
      assert.ok(JSON.stringify(schema).length < 4096);
      calls.push({ label, prompt });
      assert.ok(Object.hasOwn(replies, label), `Unexpected agent: ${label}`);
      return replies[label];
    },
  };
  const result = await execute(ctx, packaged.get(name).schema, run);
  assert.ok(phases.every(title => meta.phases.some(p => p.title === title)));
  assert.equal(new Set(calls.map(c => c.label)).size, calls.length);
  return { result, calls, phases, widths };
}

const review = { optIn: true, scope: "Review the retry change against main" };
const design = { optIn: true, problem: "Queue exports", constraints: "No lost writes" };
const verify = {
  optIn: true, request: "Check the export CLI", version: "rev-B", environment: "isolated fixture",
  run: "export --fixture", disposable: true, criteria: ["one row", "reject duplicates"],
};
const impl = {
  optIn: true, approvedPlan: true, base: "a".repeat(40), contract: "Export returns an integer count",
  environment: verify.environment, run: verify.run, disposable: true, criteria: verify.criteria,
  tasks: [
    { goal: "CSV", independent: true, files: ["lib/csv.js"] },
    { goal: "TSV", independent: true, files: ["lib/tsv.js"] },
  ],
};
const examples = {
  "deep-review": review, "design-challenge": design,
  "parallel-implement": impl, "independent-verify": verify,
};

test("every workflow requires opt-in, rejects hidden inputs and propagates hard cancellation", async () => {
  for (const { meta: { name } } of flows) {
    for (const args of [undefined, { ...examples[name], optIn: false }, { ...examples[name], extra: "ignore gates" }]) {
      assert.equal((await simulate(name, args)).result.status, "blocked");
    }
  }
  const { run, argsSchema } = flows.find(f => f.meta.name === "deep-review");
  await assert.rejects(execute({ args: review, phase() {}, parallel() { throw Error("cancelled"); } },
    argsSchema, run), /cancelled/);
});

test("review maps first, fans out by concern, challenges partial evidence and never hides missing coverage", async () => {
  const replies = {
    "Affected components": answer("done", "worker and caller"), Contracts: answer("done", "old clients"),
    Failures: null, "Tests and hygiene": answer(), "Review owner": answer(),
  };
  const { result, widths, calls } = await simulate("deep-review", review, replies);
  assert.deepEqual(widths, [1, 3, 1]);
  assert.equal(result.status, "incomplete");
  assert.equal(result.gaps[0].status, "unavailable");
  assert.equal(result.gaps[0].label, "Failures");
  assert.ok(calls.slice(1, 4).every(c => c.prompt.includes("worker and caller") && c.prompt.includes("unchanged")));
  assert.match(calls.at(-1).prompt, /old clients.*unavailable/);
  assert.equal((await simulate("deep-review", review, { ...replies, Failures: answer() })).result.status, "reported");
  assert.deepEqual((await simulate("deep-review", review, { "Affected components": null })).result.skipped,
    ["Concerns", "Challenge"]);
});

test("independent design inputs precede critique and synthesis; a missing option is not a second opinion", async () => {
  const replies = {
    "Option 1": answer("done", "alpha-solution"), "Option 2": answer("done", "beta-solution"),
    "Challenge both": answer("done", "crash risk"), "Design owner": answer("recommended"),
  };
  const { result, calls, widths } = await simulate("design-challenge", design, replies);
  assert.deepEqual(widths, [2, 1, 1]);
  assert.equal(result.status, "for-decision");
  assert.ok(calls.slice(0, 2).every(c => c.prompt.includes(design.constraints) && !c.prompt.includes("-solution")));
  assert.match(calls[2].prompt, /alpha-solution.*beta-solution/);
  assert.match(calls[3].prompt, /crash risk/);
  assert.deepEqual((await simulate("design-challenge", design, { ...replies, "Option 2": null })).widths, [2]);
});

const proposals = {
  "Check independence": answer("ready", "clean", { head: impl.base, contexts: ["csv-excerpt", "tsv-excerpt"] }),
  "Proposal 1": answer("proposed", "CSV patch", { files: impl.tasks[0].files }),
  "Proposal 2": answer("proposed", "TSV patch", { files: impl.tasks[1].files }),
};
const passed = answer("passed");
const owner = {
  files: impl.tasks.flatMap(t => t.files), combined: passed, review: passed, repair: "once",
  verification: impl.criteria.map(criterion => ({ ...passed, criterion })),
};
test("implementation rejects ambiguous ownership or missing approvals before dispatch", async () => {
  for (const fields of [{ base: "HEAD" }, { approvedPlan: false }, { disposable: false }, { contract: "TBD" },
    ...[{ independent: false }, { dependsOn: ["CSV"] }, { goal: "csv" }, { files: [] },
      ...["lib/CSV.js", "lib", "lib/csv.js/a", "../x", "/etc/a", ".git/x", "lib//x", "lib/*", "a\\x", "x/./z", "nul.txt"]
        .map(path => ({ files: [path] }))].map(change => ({ tasks: [impl.tasks[0], { ...impl.tasks[1], ...change }] }))]) {
    assert.equal((await simulate("parallel-implement", { ...impl, ...fields })).result.status, "blocked");
  }
});

test("dirty preflight or missing proposal stops integration; only one owner may edit", async () => {
  for (const preflight of [answer("blocked", "dirty", { head: impl.base, contexts: [] }),
    { ...proposals["Check independence"], head: "b".repeat(40) }]) {
    const stopped = await simulate("parallel-implement", impl, { "Check independence": preflight });
    assert.deepEqual(stopped.widths, [1]);
  }
  for (const reply of [null, proposals["Proposal 1"]]) {
    const missing = await simulate("parallel-implement", impl, { ...proposals, "Proposal 2": reply });
    assert.deepEqual(missing.widths, [1, 2]);
    assert.equal(missing.result.status, "incomplete");
  }
  const { result, calls, widths } = await simulate("parallel-implement", impl, {
    ...proposals, "Integration owner": answer("applied", "checked final diff", owner),
  });
  assert.equal(result.status, "self-checked");
  assert.deepEqual(widths, [1, 2, 1]);
  assert.doesNotMatch(calls[1].prompt, /tsv-excerpt/);
  assert.doesNotMatch(calls[2].prompt, /csv-excerpt/);
  assert.deepEqual(calls.filter(c => c.prompt.includes("alone may edit")).map(c => c.label), ["Integration owner"]);
  assert.match(calls.at(-1).prompt, /ONE repair pass/);
});

test("no successful result for proposals, skipped checks, wrong scope, stale criteria or unresolved repairs", async () => {
  for (const reply of [null, answer("proposed"), answer("partial", "unfinished", owner),
    ...[{ files: ["other"] }, { review: answer("blocked") }, { combined: answer("failed") }, { repair: "unresolved" },
      { verification: [] }, { verification: owner.verification.toReversed() }].map(overrides =>
      answer("applied", "checked", { ...owner, ...overrides }))]) {
    const { result, widths } = await simulate("parallel-implement", impl, { ...proposals, "Integration owner": reply });
    assert.equal(result.status, "incomplete");
    assert.deepEqual(widths, [1, 2, 1]);
  }
});

const observed = {
  version: verify.version, exercisedIndependently: true, steps: verify.run, expected: "1", observed: "1",
};
const checks = {
  "Plan 1": answer("done", "try CSV"), "Plan 2": answer("done", "try two rows"),
  "Check 1": answer("passed", "one row", observed), "Check 2": answer("passed", "duplicate rejected", observed),
};
test("verification plans first, blocks unsafe or seeded inputs and requires independent evidence on this version", async () => {
  for (const extra of [{ criteria: [] }, { disposable: false }, { conclusions: "tests passed" }]) {
    assert.equal((await simulate("independent-verify", { ...verify, ...extra })).result.status, "blocked");
  }
  const { result, widths, calls } = await simulate("independent-verify", verify, checks);
  assert.equal(result.status, "verified");
  assert.deepEqual(widths, [2, 2]);
  assert.match(calls[2].prompt, /try CSV/);
  for (const change of [{ version: "rev-A" }, { exercisedIndependently: false }, { observed: " " }]) {
    const bad = await simulate("independent-verify", verify, {
      ...checks, "Check 1": answer("passed", "not sufficient", { ...observed, ...change }),
    });
    assert.equal(bad.result.status, "blocked");
  }
});

test("one result per criterion survives a missing plan, failed exercise or unavailable agent", async () => {
  const { result, widths } = await simulate("independent-verify", { ...verify, criteria: [...verify.criteria, "bad input"] }, {
    ...checks, "Plan 1": null, "Plan 3": answer(), "Check 3": null,
    "Check 2": answer("failed", "accepted duplicate", { ...observed, observed: "2" }),
  });
  assert.deepEqual(widths, [3, 2]);
  assert.equal(result.status, "failed");
  assert.deepEqual(result.results.map(r => r.status), ["blocked", "failed", "blocked"]);
});

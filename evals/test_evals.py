import contextlib
import io
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import run


SKILLS = {"agents-md", "architect", "write", "implement", "verify", "review", "pr", "triage", "loop", "learn"}


class Evaluations(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.answers, self.judged, self.models = [], [], set()
        self.passes = lambda text: "new wording" in text  # what the judge accepts
        self.picks = lambda prompt: "none"
        self.asked = []  # the loading prompts handed out
        self.generous = False  # a benchmark judge that credits the generic control draft
        self.kinds = ("code", "person")  # where the benchmark judge finds its two rules
        self.mangle = lambda reply: reply  # how the benchmark judge spoils its reply
        # What a benchmark contestant drafts, from the skill it was given ("" for none).
        self.drafts = lambda wording: ("rule one\nrule two" if "new wording" in wording
                                       else "rule one" if wording else "nothing specific")
        self.old_probes = run.read_json(run.EVALS / "loading.json")  # the prompts the old commit had
        # The old plugin differs from the new one in a single line of architect.
        new = run.plugin_at()
        self.versions = {None: dict(new, **{"skills/architect/SKILL.md":
                                            b"---\ndescription: Design things.\n---\nnew wording"}), "before": new}

    def agent(self, model, prompt):
        """Stand in for one subagent: do what its prompt file says and save the answer."""
        self.models.add(model)
        text = prompt.read_text()
        if text.startswith(run.JUDGE):
            self.judged.append(text)
            packet = json.JSONDecoder().raw_decode(text[len(run.JUDGE):])[0]
            reply = "```json\n" + json.dumps({
                n: {rule: {"met": self.passes(answer), "why": "because"} for rule in packet["rules"]}
                for n, answer in packet["answers"].items()}) + "\n```"
        elif text.startswith(run.BENCH_JUDGE[:40]):
            self.judged.append(text)
            drafts = json.loads(text[text.index('{"reference"'):text.rindex("\n\n---")])["drafts"]
            reply = json.dumps(self.mangle(dict(rules=[dict(rule="Rule one", found_in=self.kinds[0]),
                                                       dict(rule="Rule two", found_in=self.kinds[1])], drafts={
                n: dict(recalled=[n for n, rule in ((1, "rule one"), (2, "rule two")) if rule in d or self.generous],
                        wrong=["a wrong claim"] if "wrong" in d else [],
                        filler=["Write clean"] if "Write clean" in d else [])
                for n, d in drafts.items()})))
        elif "- the repository in " in text:
            repo = Path(re.search(r"- the repository in (\S+)", text)[1])
            self.assertEqual(sorted(p.name for p in repo.iterdir()), [".gitattributes", "src"])
            skill = re.search(r"Read (\S+/SKILL\.md) first", text)
            wording = Path(skill[1]).read_text() if skill else ""
            self.answers.append(text)
            body = self.drafts(wording)
            reply = body if body.startswith("#") else f"A guess.\n{run.DRAFT[0]}\n# Guide\n{body}\n{run.DRAFT[1]}\nA question?"
            # The reference is nowhere in the run folder while the contestants work.
            folder = prompt.parents[2]
            self.assertFalse([f for f in folder.rglob("*") if f.is_file() and b"rule two" in f.read_bytes()
                              and "tasks" not in f.parts])
        elif "Which skill in this list" in text:
            self.asked.append(text.split("Request:\n")[1].split("\n\n---\n")[0])
            reply = self.picks(self.asked[-1])
        else:
            page = Path(re.search(r"Read (\S+/SKILL\.md) first", text)[1])
            self.assertEqual({p.name for p in page.parents[1].iterdir()}, SKILLS)
            self.answers.append(text)
            # The task's number tells the answers apart, so a test can pass some and not others.
            reply = f"Answer from {page.read_text()} ({prompt.parent.name})"
        self.assertIn(str(prompt.parent / "answer.md"), text)
        (prompt.parent / "answer.md").write_text(reply)

    def call(self, *args):
        out = io.StringIO()
        with patch("tempfile.tempdir", str(self.home)), contextlib.redirect_stdout(out), \
                patch("run.git", lambda *args: b"" if args[0] == "status" else b"abc1234\n"), \
                patch("run.plugin_at", lambda ref=None: self.versions[ref]), \
                patch("run.probes_at", lambda ref: self.old_probes):
            return run.main(list(args)), out.getvalue()

    def check(self, *args):
        """Run a check to its end. Return the exit code, the last output, and the saved report."""
        code, out = self.call(*args)
        while code == 3:
            tasks = re.findall(r"^- (\w+): Read (\S+) and do", out, re.M)
            self.assertTrue(tasks)
            for model, prompt in tasks:
                self.agent(model, Path(prompt))
            code, out = self.call("--resume", re.search(r"--resume (\S+)", out)[1])
        report = re.search(r"Report: (\S+)", out)
        return code, out, Path(report[1]).read_text() if report else ""

    def edit(self, *args):
        return self.check(*(args or ["architect/museum-loans"]), "--old", "before", "--start")

    def test_preview_starts_nothing(self):
        both = ["architect/museum-loans", "architect/invoice-download", "--old", "before"]
        for args, count in ((both, 6), (both + ["--final"], 14)):
            code, out, report = self.check(*args)
            self.assertEqual((code, self.answers, self.judged, report), (0, [], [], ""))
            self.assertRegex(out, rf"(?m)^{count} subagents")
            self.assertIn("Changed: skills/architect/SKILL.md", out)

    def test_single_run_that_helps(self):
        code, out, report = self.edit()
        # One old and one new answer, judged together.
        self.assertEqual((code, len(self.answers), len(self.judged)), (0, 2, 1))
        self.assertIn("Old: abc1234. New: abc1234. Models requested: opus answers, sonnet judges.", report)
        self.assertIn("museum-loans: FIXED. Passes went from 0 to 1 of 1", out)
        self.assertIn("--final", out)
        self.assertNotIn("merge-queue", report)
        self.assertRegex(report, r"Answer from [^#]*new wording")
        self.assertEqual(self.models, {"opus", "sonnet"})
        # Neither the agents nor the judge are told which version they have.
        self.assertNotRegex("".join(self.answers + self.judged), r"old skill|new skill|/old|/new")

    def test_final_check(self):
        code, out, report = self.edit("architect/museum-loans", "--final")
        self.assertEqual((code, len(self.answers), len(self.judged)), (0, 6, 3))
        self.assertIn("museum-loans: FIXED. Passes went from 0 to 2 of 2", out)
        self.assertIn("merge-queue: STILL PASSES", report)
        self.assertIn("small-choice: STILL PASSES", report)
        self.assertNotIn("single run", out)
        self.assertNotRegex("".join(self.answers + self.judged), r"old skill|new skill|/old|/new")

    def test_final_verdicts(self):
        # Tasks 01 and 02 are the old answers, 03 and 04 the new ones, 05 and 06 the standing cases.
        for passes, code, verdict in (
                (lambda t: "new wording" in t or "(01)" in t, 0, "FIXED. Passes went from 1 to 2 of 2"),
                (lambda t: t.startswith("Answer from"), 1, "NOT NEEDED. The old skill already passes 2 of 2"),
                (lambda t: bool(re.search(r"\((03|05|06)\)", t)), 1, "NOT FIXED. Passes went from 0 to 1 of 2"),
                (lambda t: "new wording" in t and "(06)" not in t, 1, "small-choice: FAILS on the new skill")):
            with self.subTest(verdict):
                self.passes = passes
                result, out, _ = self.edit("architect/museum-loans", "--final")
                self.assertEqual(result, code)
                self.assertIn(verdict, out)

    def test_old_skill_that_already_passes(self):
        self.passes = lambda text: text.startswith("Answer from")
        code, out, _ = self.edit()
        self.assertEqual((code, len(self.answers), len(self.judged)), (1, 2, 1))
        self.assertIn("NOT NEEDED. The old skill already passes 1 of 1", out)
        self.assertNotIn("--final", out)

    def test_edit_that_does_not_help(self):
        self.passes = lambda text: False
        code, out, _ = self.edit()
        self.assertEqual((code, len(self.answers), len(self.judged)), (1, 2, 1))
        self.assertIn("NOT FIXED", out)

    def test_nothing_counts_when_the_evidence_is_bad(self):
        self.passes = lambda text: True
        code, out, _ = self.edit()
        self.assertEqual(code, 2)
        self.assertIn("Stopped, no result", out)
        self.assertIn("known bad answer", out)

    def test_resuming(self):
        code, out = self.call("architect/museum-loans", "--old", "before", "--start")
        self.assertEqual((code, out.count("- opus: Read")), (3, 2))
        folder = re.search(r"--resume (\S+)", out)[1]
        self.agent("opus", Path(folder) / "tasks/02/prompt.md")
        # A task without an answer is handed out again, and edits made meanwhile don't reach the run.
        self.versions = {}
        code, out = self.call("--resume", folder)
        self.assertEqual((code, re.findall(r"tasks/(\d+)", out)), (3, ["01"]))
        with self.assertRaisesRegex(ValueError, "No run in"):
            self.call("--resume", str(self.home))
        for args in ([], ["loading", "--resume", folder], ["loading", "--final"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                self.call(*args)

    def test_marks_stay_with_their_answers(self):
        # Old and new answers are judged in one shuffled call, so the shuffle must be undone the same way each time.
        self.passes = lambda text: text == "good"
        code, out = self.call("architect/museum-loans", "--old", "before", "--final", "--start")
        folder = Path(re.search(r"--resume (\S+)", out)[1])
        for n, text in zip(("01", "02", "03", "04", "05", "06"), ("poor", "good", "good", "poor", "good", "good")):
            (folder / f"tasks/{n}/answer.md").write_text(text)
        self.call("--resume", str(folder))
        for n in ("07", "08", "09"):
            self.agent("sonnet", folder / f"tasks/{n}/prompt.md")
        _, out = self.call("--resume", str(folder))
        self.assertEqual(re.findall(r"museum-loans, (\w+) skill, run (\d): (pass|fail)", out),
                         [("old", "1", "fail"), ("old", "2", "pass"), ("new", "1", "pass"), ("new", "2", "fail")])
        # An answer replaced after judging must be judged again, not take over the old marks.
        (folder / "tasks/01/answer.md").write_text("good")
        code, out = self.call("--resume", str(folder))
        self.assertEqual((code, re.findall(r"run \d: (?:pass|fail)", out)), (2, []))
        redo = Path(re.search(r"Delete (\S+/07/answer\.md)", out)[1])
        redo.unlink()
        self.call("--resume", str(folder))
        self.agent("sonnet", redo.parent / "prompt.md")
        self.assertIn("NOT NEEDED", self.call("--resume", str(folder))[1])

    def test_a_run_keeps_its_input_files(self):
        fixtures = self.home / "fixtures"
        fixtures.mkdir()
        (fixtures / "input.md").write_text("before")
        case = dict(prompt="Do it", files=["input.md"])
        kept = run.fixtures(case, fixtures)
        run.write_files(self.home / "run/fixtures", kept)
        (fixtures / "input.md").write_text("after")
        self.assertEqual(run.Run(self.home / "run", {}, "").files(case), {"input.md": b"before"})

    def test_unusable_judge_replies(self):
        case = run.load_cases("architect")["museum-loans"]
        for reply in ("no", "{}", '{"1": {}, "2": {}}', '{"1": {"1": {"met": "yes", "why": ""}}}'):
            fake = type("Fake", (), {"ask": lambda self, *a, **k: reply, "wait": lambda self: None,
                                     "files": lambda self, case: {}, "answer": "/run/04/answer.md"})()
            with self.subTest(reply), self.assertRaisesRegex(ValueError, "(?s)Cannot read the judge.*Delete /run/04"):
                run.judge(fake, case, ["an answer"])()

    def test_mistakes_are_caught_before_any_session(self):
        self.versions["same"] = self.versions[None]
        self.versions["extra"] = dict(self.versions[None], **{"skills/extra/SKILL.md": b"---\ndescription: More.\n---\n"})
        self.versions["renamed"] = {n: text for n, text in self.versions[None].items() if "architect" not in n}
        for args, message in ((["architect/museum-loans", "--old", "same"], "is the same"),
                              (["architect/museum-loans", "--old", "renamed"], "There is no architect skill at renamed"),
                              (["architect/nope", "--old", "before"], "Not in the architect cases"),
                              (["loading", "--old", "same"], "No description changed and no prompt is new since same"),
                              (["loading", "--old", "extra"], "No prompt in loading.json expects or competes with extra"),
                              (["architect/museum-loans", "review/job-budget", "--old", "before"], "Not in the architect cases"),
                              (["verify/any", "--old", "before"], "No cases for verify")):
            with self.subTest(args), self.assertRaisesRegex(ValueError, message):
                self.check(*args, "--start")
        self.assertEqual(self.answers, [])

    def test_loading(self):
        # Only the architect description changed, so only the prompts that expect or compete with it run.
        probes = run.read_json(run.EVALS / "loading.json")
        expected = {p["prompt"]: p["expect"] for p in probes if "architect" in [p["expect"], *p["competes"]]}
        self.assertLess(len(expected), len(probes))
        self.picks = lambda prompt: f"`craft:{expected[prompt]}`" if expected[prompt] else "None."
        code, out, report = self.check("loading", "--old", "before", "--start")
        self.assertEqual((code, self.answers, self.judged), (0, [], []))
        self.assertEqual(sorted(self.asked), sorted(expected))
        self.assertIn(f"{len(expected)} of {len(expected)}", out)
        self.assertIn("Changed descriptions: architect", report)
        self.picks = lambda prompt: "architect" if "SQL" in prompt else "I would open review"
        code, out, _ = self.check("loading", "--old", "before", "--start")
        self.assertEqual(code, 1)
        self.assertIn("expected none, got architect", out)
        self.assertIn("got an unclear reply (I would open review)", out)

    def test_loading_new_prompts(self):
        # A prompt that the old commit lacks runs even when no description changed.
        self.versions["before"] = self.versions[None]
        self.old_probes = self.old_probes[1:]
        self.picks = lambda prompt: "none"
        code, out, report = self.check("loading", "--old", "before", "--start")
        self.assertEqual(len(self.asked), 1)
        self.assertIn("Result: 0 of 1", report)

    def project(self):
        """Make a small git repository to stand in for a public one. Return its benchmark."""
        repo = Path(tempfile.mkdtemp(dir=self.home)) / "project"
        (repo / "src").mkdir(parents=True)
        (repo / "src/main.py").write_text("print('hi')\n")
        (repo / "AGENTS.md").write_text("# Guide\nrule one\nrule two\n")
        (repo / "CLAUDE.md").write_text("# Guide\nrule one\nrule two\n")
        (repo / "README.md").symlink_to("AGENTS.md")
        (repo / "src/out").symlink_to("../../outside")
        (repo / ".gitattributes").write_text("src/** export-ignore\n")
        (repo / ".agents").mkdir()
        (repo / ".agents/SKILL.md").write_text("a skill\n")
        for args in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"]):
            subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)
        commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True).stdout.decode().strip()
        return dict(url=str(repo), commit=commit, license="MIT", reference="AGENTS.md",
                    remove=["AGENTS.md", "CLAUDE.md", "README.md", ".agents"], project="project", prompt="Write an AGENTS.md.",
                    name="architect/project", skill="architect")

    def bench(self, *args):
        bench = self.project()
        with patch("run.load_benchmarks", lambda: {bench["name"]: bench}):
            return self.check("benchmark", bench["name"], "--old", "before", *args)

    def test_benchmark(self):
        code, out, report = self.bench("--final", "--start")
        # Two drafts each from no skill, the old skill and the new one, then one judge for all of them.
        self.assertEqual((code, len(self.answers), len(self.judged)), (0, 6, 1))
        self.assertIn("| new skill, run 2 | 100% | 100% | 100% | 0 | 0 | 3 |", report)
        self.assertIn("| old skill, run 1 | 50% | 100% | 0% | 0 | 0 | 2 |", report)
        self.assertIn("| no skill, run 1 | 0% | 0% | 0% | 0 | 0 | 2 |", report)
        self.assertIn("Missed in every run by the new skill: none", report)
        self.assertIn("Missed in every run by no skill: \n- 1. Rule one (in the code)\n- 2. Rule two (only a person)",
                      report)
        self.assertIn("the new skill is BETTER than no skill; BETTER than the old skill", out)
        # Neither the contestants nor the judge learn which is which, and only the judge sees the reference.
        self.assertNotRegex("".join(self.answers + self.judged), r"old skill|new skill|no skill|/old|/new")
        self.assertNotIn("rule two", "".join(self.answers))
        self.assertIn("rule two", self.judged[0])
        self.assertFalse((Path(re.search(r"Report: (\S+)", out)[1]).parent / "repo").exists())

    def test_benchmark_verdicts(self):
        for drafts, verdict in ((lambda w: "rule one" if w else "rule one\nrule two", "WORSE than no skill"),
                                (lambda w: "rule one", "MIXED against no skill")):
            with self.subTest(verdict):
                self.drafts = drafts
                code, out, _ = self.bench("--start")
                self.assertEqual(code, 1)
                self.assertIn(verdict, out)

    def test_benchmark_trade_off_and_one_kind(self):
        self.drafts = lambda w: "rule one\nrule two\nwrong" if w else "rule one"
        self.kinds = ("code", "code")
        code, out, report = self.bench("--start")
        self.assertEqual(code, 1)
        self.assertIn("MIXED against no skill", out)
        self.assertIn("| new skill, run 1 | 100% | 100% | – | 1 | 0 | 4 |", report)

    def test_benchmark_judge_replies_that_cannot_be_read(self):
        for spoil in (lambda r: dict(r, rules=[dict(rule="Rule one")]), lambda r: dict(r, drafts={}),
                      lambda r: dict(r, drafts={n: dict(d, wrong="none") for n, d in r["drafts"].items()}),
                      lambda r: dict(r, drafts={n: dict(d, recalled=[0]) for n, d in r["drafts"].items()})):
            with self.subTest(spoil):
                self.mangle = spoil
                code, out, _ = self.bench("--start")
                self.assertEqual(code, 2)
                self.assertIn("Cannot read the judge's reply", out)

    def test_benchmark_answer_without_markers(self):
        self.drafts = lambda wording: "# Guide\nrule one, and I used a skill"
        code, out, _ = self.bench("--start")
        self.assertEqual(code, 2)
        self.assertRegex(out, r"no <<<DRAFT and DRAFT>>> lines\. Delete \S+/tasks/01/answer\.md")

    def test_removed_paths(self):
        patterns = ["AGENTS.md", ".agents", "docs/*.local.md", "/build"]
        for name, gone in (("AGENTS.md", True), ("src/gateway/AGENTS.md", True), (".agents/skills/x/SKILL.md", True),
                           ("src/.agents", True), ("docs/a.local.md", True), ("src/docs/a.local.md", False),
                           ("build/out", True), ("src/build/out", False), ("src/agents.md", False)):
            with self.subTest(name):
                self.assertEqual(run.removed(name, patterns), gone)

    def test_benchmark_judge_that_credits_anything(self):
        self.generous = True
        code, out, _ = self.bench("--start")
        self.assertEqual(code, 2)
        self.assertIn("credited a generic draft", out)

    def test_benchmark_copy(self):
        bench = self.project()
        copy = self.home / "copy"
        self.assertEqual(run.fetch(bench, copy), "# Guide\nrule one\nrule two\n")
        # Everything in the commit, even what .gitattributes leaves out of an archive, and nothing to write to.
        self.assertEqual(sorted(p.name for p in copy.iterdir()), [".gitattributes", "src"])
        self.assertTrue((copy / "src/main.py").is_file())
        self.assertFalse((copy / "src/out").is_symlink())  # a link out of the copy is left out
        with self.assertRaises(PermissionError):
            (copy / "src/new.py").write_text("x")
        run.remove_copy(copy)
        self.assertFalse(copy.exists())
        for change, message in ((dict(commit="0" * 40), "git fetch"),
                                (dict(remove=["AGENTS.md", "README.md", ".agents"]), "still has CLAUDE.md"),
                                (dict(reference="README.md", remove=["README.md"]), "is missing or a link")):
            with self.subTest(message), self.assertRaisesRegex(ValueError, message):
                run.fetch(dict(bench, **change), self.home / message.split()[0])
        nested = Path(bench["url"]) / "docs"
        nested.mkdir()
        (nested / "AGENTS.md").write_text("other\n")
        (nested / "GEMINI.md").write_text("other\n")
        (nested / "review.instructions.md").write_text("other\n")
        (nested / "cli").mkdir()  # its own folder, so a disk that ignores case keeps both files
        (nested / "cli/agents.md").write_text("a page about the agents command\n")
        subprocess.run(["git", "-C", str(nested.parent), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(nested.parent), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "y"],
                       check=True)
        head = subprocess.run(["git", "-C", str(nested.parent), "rev-parse", "HEAD"], capture_output=True).stdout
        # Any file named like instructions for agents is caught, whatever it says, but not a page that only shares a name.
        with self.assertRaisesRegex(ValueError, r"still has docs/AGENTS\.md, docs/GEMINI\.md, docs/review\.instructions\.md\. "):
            run.fetch(dict(bench, commit=head.decode().strip(), remove=["/AGENTS.md", "CLAUDE.md", "README.md", ".agents"]),
                      self.home / "nested")

    def test_committed_benchmarks(self):
        benchmarks = run.load_benchmarks()
        self.assertTrue(benchmarks)
        for bench in benchmarks.values():
            self.assertIn(bench["skill"], SKILLS)

    def test_committed_cases(self):
        used = set()
        for path in (run.EVALS / "cases").glob("*.json"):
            cases = run.load_cases(path.stem)
            self.assertIn(path.stem, SKILLS)
            self.assertEqual(sum(c.get("standing", False) for c in cases.values()), 2)
            for case in cases.values():
                used |= run.fixtures(case).keys()
        for probe in run.read_json(run.EVALS / "loading.json"):
            self.assertIn(probe["expect"], SKILLS | {None})
            self.assertLessEqual(set(probe["competes"]), SKILLS - {probe["expect"]})
            used |= run.fixtures(probe).keys()
        self.assertEqual(used, {p.name for p in (run.EVALS / "fixtures").iterdir()})

    def test_links_between_skills(self):
        skills = run.ROOT / run.PLUGIN / "skills"
        linked = set()
        for page in skills.rglob("*.md"):
            text = page.read_text(encoding="utf-8")
            # Skills also name files to open in backticks, such as `../verify/SKILL.md`.
            for target in re.findall(r"\]\(([^)#\s]+)", text) + re.findall(r"`(\.\./[^`#\s]+)", text):
                if "://" not in target:
                    self.assertTrue((page.parent / target).is_file(), f"{page}: {target}")
                    linked.add((page.parent / target).resolve())
        # A reference that nothing links to is never read.
        self.assertEqual({p.resolve() for p in skills.glob("*/references/**/*.md")} - linked, set())

    def test_reading_the_plugin(self):
        now, before = run.plugin_at(), run.plugin_at("HEAD")
        self.assertIn("skills/architect/references/model.md", now)
        self.assertIn(".claude-plugin/plugin.json", before)
        self.assertIn(b"name: architect", before["skills/architect/SKILL.md"])
        with self.assertRaisesRegex(ValueError, "git: .*nope"):
            run.plugin_at("nope")


if __name__ == "__main__":
    unittest.main()

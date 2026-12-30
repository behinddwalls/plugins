"""Tests for the script that the learn skill reads past sessions with. All data is made up."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "craft/skills/learn/scripts"))
import sessions


def at(day, minute=0):
    return f"2026-03-{day:02}T12:{minute:02}:00.000Z"


def user(content, when=at(2), **extra):
    return {"type": "user", "timestamp": when, "cwd": "/work/app", "message": {"content": content}, **extra}


def assistant(*blocks):
    return {"type": "assistant", "timestamp": at(2), "message": {"content": list(blocks)}}


def text(value):
    return {"type": "text", "text": value}


def queued(prompt, **extra):
    return {"type": "attachment", "timestamp": at(2, 5), "cwd": "/work/app",
            "attachment": {"type": "queued_command", "prompt": prompt, "commandMode": "prompt", **extra}}


def event(kind, when=at(3), top=None, **data):
    return {"type": kind, "timestamp": when, "data": data, **(top or {})}


class Sessions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        env = {"CLAUDE_CONFIG_DIR": str(self.root / "c"), "COPILOT_HOME": str(self.root / "g")}
        patcher = patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)

    def save(self, tool, name, entries, mtime=None):
        path = (self.root / "c/projects/-work-app" / f"{name}.jsonl" if tool == "claude"
                else self.root / "g/session-state" / name / "events.jsonl")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join((e if isinstance(e, str) else json.dumps(e)) + "\n" for e in entries))
        if mtime:
            os.utime(path, (mtime, mtime))

    def run_script(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = sessions.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_claude_keeps_what_was_typed(self):
        self.save("claude", "s1", [
            user("Fix the total"),
            assistant({"type": "tool_use", "name": "Skill", "input": {"skill": "craft:implement"}}),
            assistant(text("Working on it.")),
            assistant(text("Done.")),
            user([text("Did you run it?"), text("<system-reminder>hidden note</system-reminder>")]),
            queued("Keep the old name"),
            queued([text("Blocks work too")]),
            user("<command-name>/craft:verify</command-name><command-args>the total</command-args>"),
            user([{"type": "tool_result", "content": sessions.REJECTED + " (eg. x) To tell you how to proceed, "
                   "the user said:\nUse the test database"}]),
        ])
        code, out, _ = self.run_script("show", "s1")
        self.assertEqual(code, 0)
        self.assertEqual([line for line in out.splitlines() if line], [
            "# claude s1, 2026-03-02", "USER: Fix the total", "[Skill loaded: craft:implement]",
            "ASSISTANT: Done.", "USER: Did you run it?", "USER: Keep the old name", "USER: Blocks work too",
            "USER: /craft:verify the total", "USER: (refused a tool call) Use the test database"])

    def test_claude_leaves_out_what_was_not_typed(self):
        self.save("claude", "s1", [
            user("Real"),
            user("hidden skill body", isMeta=True),
            user("hidden summary", isCompactSummary=True),
            user("hidden subagent", isSidechain=True),
            user("hidden event", origin={"kind": "task-notification"}),
            user("<task-notification>hidden</task-notification>"),
            user("<local-command-stdout>hidden</local-command-stdout>"),
            user([{"type": "tool_result", "content": "hidden output. the user said: hidden"}]),
            queued("hidden task", commandMode="task-notification"),
            queued("hidden peer", origin={"kind": "peer"}),
        ])
        _, out, _ = self.run_script("show", "s1")
        self.assertIn("USER: Real", out)
        self.assertNotIn("hidden", out)

    def test_automated_messages_are_not_the_users(self):
        automated = [
            "[SYSTEM NOTIFICATION - NOT USER INPUT]\nhidden",
            "<system-reminder>\n[SYSTEM NOTIFICATION - NOT USER INPUT]\nhidden</system-reminder>",
            "[MESSAGE FROM NON-USER SOURCE - NOT USER INPUT]\n<system-note>hidden</system-note>",
            "<system-note>hidden</system-note>\nA message from this project\u2019s coordinator session. hidden",
            "A message from another thread of this project. hidden",
            '<wake reason="computer-status"><system-note>hidden</system-note></wake>',
            '<wake><message from="system" trust="principal">hidden</message>'
            '<message from="human" trust="peer">hidden</message></wake>',
            "<github-webhook-activity>hidden</github-webhook-activity>",
        ]
        self.save("claude", "s1", [user("Real")] + [user(message) for message in automated])
        _, out, err = self.run_script("show", "s1")
        self.assertEqual(out.count("USER:"), 1)
        self.assertNotIn("hidden", out)
        self.assertIn(f"did not type: {len(automated)} automated", err)

    def test_notifications_in_both_tools(self):
        notices = [f"<{tag}>hidden</{tag}>" for tag in
                   ("system_notification", "system-notification", "task-notification", "system_reminder")]
        messages = notices + [f"{notices[0]}\nYou missed the test", f"Wrong file\n{notices[2]}"]
        self.save("claude", "c1", [user(m, at(2, i)) for i, m in enumerate(messages)])
        self.save("copilot", "g1", [event("user.message", at(3, i), content=m) for i, m in enumerate(messages)]
                  + [event("system.notification", content=notices[0])])
        for name in ("c1", "g1"):
            with self.subTest(name):
                _, out, err = self.run_script("show", name)
                self.assertEqual([line for line in out.splitlines() if line][1:],
                                 ["USER: You missed the test", "USER: Wrong file"])
                self.assertIn(f"did not type: {len(notices)} automated", err)

    def test_typed_words_survive_what_is_added_around_them(self):
        wake = ('<session-context nonce="1">hidden</session-context>\n<wake reason="mention"><thread>'
                '<message trigger="true" from="human" trust="principal" author="A">that&#39;s wrong</message>'
                "</thread><system-note>hidden</system-note></wake>")
        self.save("claude", "s1", [
            user([text(wake)], at(2, 1)),
            user([text("[SYSTEM NOTIFICATION - NOT USER INPUT]\nhidden"), text("Second block")], at(2, 2)),
            user("<ide_opened_file>hidden</ide_opened_file>Use the helper", at(2, 3)),
            user("[WIP] keep this title, and explain <wake> in the docs", at(2, 4)),
            user("Why does <command-name>x</command-name> show up?", at(2, 5)),
        ])
        _, out, _ = self.run_script("show", "s1")
        self.assertEqual([line for line in out.splitlines() if line][1:], [
            "USER: that's wrong", "USER: Second block", "USER: Use the helper",
            "USER: [WIP] keep this title, and explain <wake> in the docs",
            "USER: Why does <command-name>x</command-name> show up?"])

    def test_copilot(self):
        self.save("copilot", "g1", [
            event("session.start", context={"cwd": "/work/app"}),
            event("user.message", content="Add a limit", transformedContent="hidden wrapping"),
            event("skill.invoked", name="craft:implement"),
            event("assistant.message", content="Added."),
            event("assistant.message", content="hidden", top={"agentId": "a"}),
            event("user.message", content="And zero?", source="user"),
            event("user.message", content="hidden", source="skill-pdf"),
            event("user.message", content="hidden", isAutopilotContinuation=True),
            event("user.message", content="hidden", top={"checkpoint": True}),
        ])
        _, out, err = self.run_script("show", "g1")
        self.assertEqual([line for line in out.splitlines() if line], [
            "# copilot g1, 2026-03-03", "USER: Add a limit", "[Skill loaded: craft:implement]",
            "ASSISTANT: Added.", "USER: And zero?"])
        self.assertIn("1 skill-pdf", err)
        self.assertIn("1 autopilot", err)

    def test_list_filters_by_project_and_date_and_shows_no_text(self):
        self.save("claude", "early", [user("private words", at(2))])
        self.save("claude", "elsewhere", [dict(user("x", at(9)), cwd="/work/app-two")])
        self.save("copilot", "late", [event("session.start", context={"cwd": "/work/app/api"}),
                                      event("user.message", at(9), content="y")])
        ids = lambda *args: [line.split()[2] for line in self.run_script("list", *args)[1].splitlines()]
        self.assertEqual(ids("--project", "/work/app"), ["early", "late"])
        self.assertEqual(ids("--project", "/work/app", "--since", "2026-03-05"), ["late"])
        self.assertEqual(ids("--project", "/work/app", "--until", "2026-03-05"), ["early"])
        self.assertEqual(len(ids("--all")), 3)
        self.assertNotIn("private words", self.run_script("list", "--all")[1])

    def test_a_fork_does_not_count_copied_messages_again(self):
        first = user("Same correction", at(2))
        self.save("claude", "fork", [first, user("New words", at(4))], mtime=2000)
        self.save("claude", "original", [first], mtime=1000)
        _, out, _ = self.run_script("show", "fork", "original")
        self.assertEqual(out.count("Same correction"), 1)
        self.assertLess(out.index("Same correction"), out.index("# claude fork"))

    def test_gaps_are_reported(self):
        self.save("claude", "s1", [user("Hi"), '{"type": "user", "mess', "[1]"])
        self.save("claude", "changed", [{"type": "user-v2", "cwd": "/work/app"}])
        _, out, err = self.run_script("list", "--all")
        self.assertIn("s1", out)
        self.assertIn("Skipped 2 unreadable lines", err)
        self.assertIn("1 of 2 sessions have no typed messages", err)
        code, _, err = self.run_script("show", "nope")
        self.assertEqual(code, 1)
        self.assertIn("Not found: nope", err)

    def test_no_saved_sessions(self):
        code, _, err = self.run_script("list", "--all")
        self.assertEqual(code, 1)
        self.assertIn("No saved sessions", err)

    def test_long_text_is_cut_and_says_so(self):
        self.save("claude", "s1", [assistant(text("a" * 5000 + "THE END")), user("u" * 5000)])
        _, out, _ = self.run_script("show", "s1")
        self.assertIn("THE END", out)
        self.assertIn("[3807 characters cut]", out)
        self.assertIn("[1000 characters cut]", out)


if __name__ == "__main__":
    unittest.main()

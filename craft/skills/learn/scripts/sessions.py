#!/usr/bin/env python3
"""List past coding sessions, or print what the user typed in them.

    sessions.py list --project DIR [--since YYYY-MM-DD] [--until YYYY-MM-DD]
    sessions.py list --all
    sessions.py show ID [ID ...]

Each message is printed with the assistant text it answers. Tool results and
injected text are left out. Nothing is written to disk or sent anywhere.
"""

import argparse
import html
import json
import os
import re
import sys
from collections import Counter
from datetime import date, datetime
from pathlib import Path


TYPED_LIMIT, REPLY_LIMIT = 4000, 1200
REJECTED = "The user doesn't want to proceed with this tool use."
# Tags that hosts wrap automated text in. Some write them with hyphens, others with underscores.
HOST_TAG = (r"(?:system|task)[-_](?:reminder|notification|note)|session-context|ide_opened_file|ide_selection|"
            r"local-command-\w+|bash-\w+|cross-session-message|agent-message|teammate-message|"
            r"coordinator-relay|github-webhook-activity")
# A complete block is cut out, and anything the user typed around it is kept.
ADDED = re.compile(rf"<({HOST_TAG})\b[^>]*>.*?</\1>", re.S)
# Text that starts like this was not typed, and nothing marks where it ends.
AUTOMATED = re.compile(
    rf"<(?:{HOST_TAG}|relay)\b"
    r"|\[[A-Z][A-Z ,'-]* - [A-Z][A-Z ,'-]*\]"  # such as [SYSTEM NOTIFICATION - NOT USER INPUT]
    r"|A message from (this project.s coordinator|another thread of this project)")
# In a Claude project, the user's own words arrive inside a <wake>.
FROM_USER = re.compile(r'<message\b(?=[^>]*\sfrom="human")(?=[^>]*\strust="principal")[^>]*>(.*?)</message>', re.S)


def home(tool):
    if tool == "claude":
        return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    return Path(os.environ.get("COPILOT_HOME") or Path.home() / ".copilot") / "session-state"


def session_files():
    """Yield (tool, id, path). Subagent logs sit deeper, so they are not matched."""
    for path in home("claude").glob("*/*.jsonl"):
        yield "claude", path.stem, path
    for path in home("copilot").glob("*/events.jsonl"):
        yield "copilot", path.parent.name, path


def texts(content):
    """The text blocks of a message, which is a string or a list of blocks."""
    if isinstance(content, str):
        return [content]
    blocks = content if isinstance(content, list) else []
    return [b["text"] for b in blocks if isinstance(b, dict)
            and b.get("type") == "text" and isinstance(b.get("text"), str)]


def plain(content):
    return "\n".join(texts(content))


def typed_block(text):
    text = ADDED.sub("", text).strip()
    if text.startswith("<wake"):
        return "\n".join(html.unescape(m).strip() for m in FROM_USER.findall(text))
    command = re.match(r"<command-(?:name|message)>", text) and re.search(r"<command-name>(.*?)</command-name>", text, re.S)
    if command:
        args = re.search(r"<command-args>(.*?)</command-args>", text, re.S)
        return f"{command[1].strip()} {args[1].strip() if args else ''}".strip()
    return "" if AUTOMATED.match(text) else text


def typed(content):
    """Yield what the user typed, or a note that the whole message was automated."""
    said = "\n".join(filter(None, map(typed_block, texts(content))))
    if said:
        yield "user", said
    elif plain(content).strip():
        yield "other", "automated"


def claude(entry):
    """Yield (kind, text) for each part of one Claude Code log entry that matters here."""
    if entry.get("isSidechain") or entry.get("isMeta") or entry.get("isCompactSummary"):
        return
    kind = entry.get("type")
    message = entry.get("message") or {}
    if kind == "attachment":  # typed while the assistant was still working
        message = entry.get("attachment") or {}
        if (message.get("type") != "queued_command" or message.get("isMeta")
                or message.get("commandMode", "prompt") != "prompt"):
            return
        content = message.get("prompt")
    elif kind in ("user", "assistant"):
        content = message.get("content")
    else:
        return
    if kind == "assistant":
        yield "assistant", plain(content)
        for block in content if isinstance(content, list) else []:
            if isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == "Skill":
                yield "skill", str((block.get("input") or {}).get("skill"))
        return
    origin = entry.get("origin") or message.get("origin") or {}
    if origin.get("kind", "human") != "human":
        yield "other", str(origin["kind"])
        return
    yield from typed(content)
    for block in content if isinstance(content, list) else []:
        if isinstance(block, dict) and block.get("type") == "tool_result":
            result = plain(block.get("content"))
            if result.startswith(REJECTED) and "the user said:" in result:
                said = result.split("the user said:", 1)[1].split("\n\nNote: The user's next message", 1)[0]
                yield "user", "(refused a tool call) " + said.strip()


def copilot(entry):
    """The same for one Copilot CLI event."""
    kind, data = entry.get("type"), entry.get("data") or {}
    if entry.get("agentId") or entry.get("checkpoint") or data.get("parentToolCallId"):
        return
    if kind == "assistant.message":
        yield "assistant", plain(data.get("content"))
    elif kind == "skill.invoked":
        yield "skill", str(data.get("name"))
    elif kind == "user.message":
        source = "autopilot" if data.get("isAutopilotContinuation") else data.get("source") or "user"
        if source == "user":
            yield from typed(data.get("content"))
        else:
            yield "other", source


def local_day(stamp):
    try:
        return datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone().date()
    except (AttributeError, ValueError):
        return None


def read(tool, name, path, seen):
    """Read one session. `seen` drops messages that a fork copied from an earlier session."""
    session = dict(tool=tool, id=name, cwd=None, days=[], items=[], typed=0, bad=0, other=Counter())
    reply = ""
    with path.open(encoding="utf-8", errors="replace") as file:
        for line in file:
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                parts = list((claude if tool == "claude" else copilot)(entry))
                context = entry if tool == "claude" else (entry.get("data") or {}).get("context") or {}
                session["cwd"] = session["cwd"] or context.get("cwd")
            except (ValueError, TypeError, AttributeError):
                session["bad"] += 1
                continue
            stamp = entry.get("timestamp")
            for kind, text in parts:
                if kind == "other":
                    session["other"][text] += 1
                elif kind == "assistant":
                    reply = text.strip() or reply
                elif kind == "skill":
                    session["items"].append((kind, stamp, text, ""))
                elif text and (stamp is None or (stamp, text) not in seen):
                    seen.add((stamp, text))
                    session["items"].append((kind, stamp, text, reply))
                    session["days"].append(local_day(stamp))
                    session["typed"] += 1
                    reply = ""
    session["days"] = [day for day in session["days"] if day]
    return session


def inside(cwd, project):
    return bool(cwd) and (Path(cwd) == project or project in Path(cwd).parents)


def shorten(text, limit, end=False):
    """Cut long text. Keep the end of a reply, where the assistant says what it did."""
    if len(text) <= limit:
        return text
    note = f"[{len(text) - limit} characters cut]"
    return f"{note} {text[-limit:]}" if end else f"{text[:limit]} {note}"


def load(files):
    """Read sessions oldest first, so a fork is the one that loses the copied messages."""
    found, seen, failed = [], set(), 0
    for tool, name, path in sorted(files, key=lambda f: f[2].stat().st_mtime):
        try:
            found.append(read(tool, name, path, seen))
        except OSError as error:
            failed += 1
            print(f"Could not read {path}: {error.strerror}", file=sys.stderr)
    return found, failed


def report_gaps(sessions):
    """Say what was left out, so a changed log format does not look like a quiet week."""
    bad = sum(s["bad"] for s in sessions)
    empty = sum(not s["typed"] for s in sessions)
    other = sum((s["other"] for s in sessions), Counter())
    if bad:
        print(f"Skipped {bad} unreadable lines.", file=sys.stderr)
    if empty:
        print(f"{empty} of {len(sessions)} sessions have no typed messages.", file=sys.stderr)
    if other:
        print("Left out messages the user did not type: "
              + ", ".join(f"{n} {source}" for source, n in other.most_common()), file=sys.stderr)


def list_sessions(files, project, since, until):
    sessions, failed = load(files)
    sessions = [s for s in sessions if project is None or inside(s["cwd"], project)]
    report_gaps(sessions)
    sessions = [s for s in sessions if s["typed"] and s["days"]
                and (not since or max(s["days"]) >= since) and (not until or min(s["days"]) <= until)]
    for s in sorted(sessions, key=lambda s: min(s["days"])):
        print(f"{min(s['days'])}  {s['tool']:<7}  {s['id']}  {s['typed']:>3} messages  {s['cwd']}")
    print(f"{len(sessions)} sessions", file=sys.stderr)
    return 1 if failed else 0


def show(files, names):
    files = [f for f in files if f[1] in names]
    missing = set(names) - {f[1] for f in files}
    sessions, failed = load(files)
    for s in sessions:
        print(f"# {s['tool']} {s['id']}, {min(s['days'], default='no date')}\n")
        for kind, _, text, reply in s["items"]:
            if kind == "skill":
                print(f"[Skill loaded: {text}]\n")
                continue
            if reply:
                print(f"ASSISTANT: {shorten(reply, REPLY_LIMIT, end=True)}\n")
            print(f"USER: {shorten(text, TYPED_LIMIT)}\n")
    report_gaps(sessions)
    if missing:
        print(f"Not found: {', '.join(sorted(missing))}", file=sys.stderr)
    return 1 if missing or failed else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    listing = commands.add_parser("list", help="list sessions without printing their text")
    scope = listing.add_mutually_exclusive_group(required=True)
    scope.add_argument("--project", type=lambda p: Path(p).expanduser().resolve(),
                       help="sessions started in this folder or below it")
    scope.add_argument("--all", action="store_true", help="sessions from every project")
    listing.add_argument("--since", type=date.fromisoformat, metavar="YYYY-MM-DD")
    listing.add_argument("--until", type=date.fromisoformat, metavar="YYYY-MM-DD")
    commands.add_parser("show", help="print sessions by id").add_argument("ids", nargs="+")
    args = parser.parse_args(argv)
    files = list(session_files())
    if not files:
        print(f"No saved sessions in {home('claude')} or {home('copilot')}", file=sys.stderr)
        return 1
    if args.command == "show":
        return show(files, args.ids)
    return list_sessions(files, args.project, args.since, args.until)


if __name__ == "__main__":
    sys.exit(main())

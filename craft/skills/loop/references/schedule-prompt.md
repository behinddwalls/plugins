# The prompts for scheduled runs

Each run starts without any memory of this conversation, so each prompt has to stand on
its own. Replace every `<...>`, and drop the sentences that don't apply. Triage and the
rounds get a schedule each.

## Triage

```text
Run /craft:triage on <repository URL>.

1. Read craft/skills/triage/SKILL.md, and the skills it names, from the latest main of
   https://github.com/behinddwalls/plugins, because an installed copy can be older. If it
   isn't there, say so in one line, change nothing and stop.
2. Follow the skill exactly, together with <AGENTS.md> from the latest main branch of the
   repository. <Name> asked for this loop. Never <what always needs a person>.

Reply with what waits for <Name> first: each issue where a label waits for their
confirmation or a question waits for their answer, with a link. Then list the issues
you labelled and the links you added.
```

## A round

```text
Run a round of /craft:loop on <repository URL>.

1. Read craft/skills/loop/SKILL.md, and the skills it names, from the latest main of
   https://github.com/behinddwalls/plugins, because an installed copy can be older. If it
   isn't there, say so in one line, change nothing and stop.
2. Follow the skill exactly, together with <AGENTS.md> from the latest main branch of the
   repository. <Name> asked for this loop and for its worker and fresh review subagents.
   <Name> also agreed that you merge your own pull requests without asking where the
   skill and <AGENTS.md> on the main branch allow it, and only then. A significant design
   waits for <Name>'s own approval on GitHub, as the skill describes. Never <what always needs a person>.
3. If you took or finished any issue, run /craft:learn on this run, however it ended. If
   it isn't loaded, read craft/skills/learn/SKILL.md in the same place. Otherwise, skip
   this step and the next.
4. Instead of keeping private notes or waiting for someone to pick a proposal, file each
   thing learned as an issue in <repository>, even if it was seen only once. If an open
   issue already covers it, add a comment there instead. Say what happened, the cause, and
   where the fix belongs. Describe it in general words, without code, secrets, private
   details, or names of people, customers, systems or the project. End it with a line
   saying that an agent wrote it. Add no label, and don't change a skill. If nothing was
   learned, file nothing.

Reply with the outcome for each issue first: what was merged or waits for a merge, or the
blocked issue and what it needs from <Name>. If there was nothing to do, say why. If
something waits for <Name>, start with that and link it. End with links to any issues
you filed.
```

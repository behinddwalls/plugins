---
name: write
description: Draft or revise work documents such as design docs, proposals, analyses, comparisons, investigation write-ups, status updates, guides and release notes. Use for writing up an agreed approach, writing up what the evidence says or editing part of a document. Not for personal writing, quick summaries or explanations, writing code, choosing an architecture or critique without edits.
---

# Write

Write up the work without redesigning it. Start directly from settled material, including an existing document. If the user also asks you to choose an approach, use **architect** first when available. Keep unresolved decisions open rather than choosing for the author. For critique without edits, use **review**.

## 1. Set the scope

In a project, start from its `AGENTS.md`, or the file it keeps for agents instead, and what it points to. Read the request and latest source. Identify the reader, what they need to decide or do and the agreed changes. Preserve protected sections and honor source exclusions. Never invent decisions, evidence or approvals.

For an analysis, comparison or investigation, settle the question and who will act on the answer. Ask only if the request leaves them unclear. Gather the evidence before drafting. Lead with the answer and how sure you are. Then give the evidence for and against it, what was not checked and what would change the answer. Leave the decision to its owner.

For a targeted edit, keep the surrounding voice and structure. Change only what was requested, flag conflicts outside that scope and skip template selection. If asked only for replacement text, return just that.

## 2. Choose structure and destination separately

- **Structure:** Follow explicit directions and applicable project requirements first, then the repository or team template, then supplied or nearby examples. If none provides a structure, read the [default design doc](references/templates/design-doc.md) for a design proposal only. For other documents, use the simplest structure that serves the reader.
- **Destination:** Honor the requested format and location. Revise the existing document unless asked otherwise. Without a named target, check project instructions, the documentation tree, templates and nearby examples for the usual format, folder and name. A draft requested in the reply stays there.

If requirements conflict or the destination remains unclear, ask one focused question. If tools or access are missing, say so. Don't change destinations or create both versions without permission.

## 3. Draft

Read [writing style](references/writing-style.md) for prose and [diagrams](references/diagrams.md) when creating, describing or revising figures, including those handed over with a design. Follow the applicable format guide: [Google Docs](references/formats/google-docs.md) or [Markdown](references/formats/markdown.md). Their defaults for wording, figures and layout give way in the same order as structure does: the user, then the project, then the team's template.

Record the design you were given. Don't add a responsibility, stored field, permission or component that it doesn't have. If something is missing or two parts conflict, flag it as an open question. In your reply, not in the document, say that **architect** can settle it.

For substantial documents, ask a fresh reader when available and authorized: can they follow the argument and identify the decision without the chat? Otherwise do that yourself and call it a self-check. As author, correct in-scope issues together and recheck once. Report remaining gaps rather than restarting.

Before applying edits, reread the destination and preserve intervening changes. Save only as authorized. Do not publish, share or resolve comments without permission.

## 4. Final check

Run every line that applies before saying the work is done. For a targeted edit, check the edit and whatever repeats or depends on it. For replacement text alone, check it silently.

1. **Read back** the saved document, including every tab you touched, not your draft of it.
2. **Compare the saved text with every** diagram, caption, table, schema and worked example, one at a time. Component names, arrow directions, step numbers and who does what must agree everywhere.
3. **Search for what should be gone:** old names, removed steps and fields, stale examples and excluded sources. Read each match in context. Leave sample values and literal syntax that are still correct.
4. **Look at each figure** where it is placed: centered, the same width as its neighbors and readable at 100% zoom.
5. **Check** headings, links, spacing and that each section is where it belongs.

Return the draft or saved link or path. Say what was drafted, saved and verified. List each check you could not run and what it still needs. If you drafted a document that still has to be saved somewhere, say that all five checks must run on the saved copy, and name what the second one must compare.

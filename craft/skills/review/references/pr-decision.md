# Pull request decision

Fill this in for someone else's pull request whose review may be posted. The reader ticks what to post.

**Choose the decision:**

- **Request changes** when a proven finding is Blocking, or Major without a stated reason.
- **Approve** when nothing is Blocking or Major and no open question decides whether it can merge. Minor and Nit comments can still go with it.
- **Comment** when an open question decides whether it can merge, or you can't tell yet. Say what would settle it.

Keep the order of [what to hand back](../SKILL.md#what-to-hand-back): findings by impact, then questions, then hygiene. A host usually takes a comment on a line only inside the diff. Put one about another line in the summary, with its file and line.

```markdown
**<pull request and title>**, reviewed at <head commit>

Decision, recommended one ticked:
- [ ] Approve
- [x] Request changes
- [ ] Comment

Summary to post with the decision:
- [ ] Post
  > <What is Blocking or Major and what isn't, in a few plain and respectful sentences.>

Comments:
- [ ] Post · <file>:<line> · <severity>
  > <The exact text to post.>

  *Why, not posted:* <the evidence and consequence, for the reader>

Before posting:
- [ ] Each comment on a line still matches the latest diff. If the head is no longer <head commit>, check that each line still shows the code the comment is about. Move or drop the ones that don't.

Reviewed: <what you read and ran>. Not checked: <what you couldn't>.
```

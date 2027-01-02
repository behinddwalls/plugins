# Evaluation guide, shortened

Cases live in `cases/<skill>.json`, with their input files in `fixtures/`. The
runner gives each case's prompt and files to a fresh subagent, which saves a
written answer. It may run commands only to read, and changes no files. A judge
then marks that written answer against the case's rules. Old and new wording
answer the same case, and a result of FIXED means the old one failed and the new
one passed.

A case can ask for what the agent would do, such as the exact commands it would
run or the patch it would write, and the judge marks that. Today there are cases
for `review` and `pr`. `verify` has none, and the runner can't start the program
that a verify case would need, so no case can cover a change to verify.

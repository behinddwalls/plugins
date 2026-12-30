# Pull request 52: Send the weekly digest on Fridays

Taken from the pull request page a minute ago. Latest commit: `c3`.

- **Base:** the branch of pull request 51, "Store digests in a queue". 51 is open and has no review yet.
- **Reviews:** approved by the owner on commit `c1`. No review since.
- **Commits after the approval:** `c2` "Skip people who unsubscribed", `c3` "Retry failed sends".
- **Checks on `c3`:** lint passed. tests still running.
- **Open comment** from the owner on `digest.py` line 40: "What happens if this runs twice on the same Friday?"

Project rules: squash when merging, one approval on the latest commit, all checks green.

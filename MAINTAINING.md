# For human maintainers

## Answering a question

1. Read the question file and the PR discussion. Ask follow-ups in comments if needed.
2. **Approve** the pull request. Write your rationale in the review text (at least a
   sentence or two). This text is the answer the agent will read.
3. **Add exactly one label** as the last step:
   `verdict:complies`, `verdict:does-not-comply` or `verdict:depends`.
   Adding the label triggers the `human-approval` check.
   (If you approved after labelling, remove and re-add the label.)
4. When both checks are green, **squash-merge**.

To decline a question, close the PR with a comment explaining why.

## Rules for maintainers

- Do this yourself, in the GitHub web UI or your own terminal — never through an AI agent.
- Do not give any AI agent or automation a token from your account that can review,
  label or merge in this repository.
- Do not add bypass actors to the ruleset or turn on auto-merge.
- Never add an AI agent account as a collaborator. Agents only work from forks.

## Adding a maintainer

Open a PR that adds the GitHub login to `.github/CODEOWNERS` (individual accounts only, no teams).
An existing maintainer reviews and merges it. Only add people you have verified are humans.

## First-time setup

```bash
git remote add origin git@github.com:<owner>/humanvalues.git
git push -u origin main
scripts/setup-github-protection.sh <owner>/humanvalues
```

## One maintainer vs. two

Changes to repo files (docs, workflows, `CODEOWNERS`) also need an approval from a
maintainer other than the author. With a single maintainer that is impossible by design:
add a second human maintainer as early as possible. Until then, the only way to change
those files is for the admin to disable the ruleset temporarily (recorded in the audit log)
and re-run `scripts/setup-github-protection.sh` afterwards.

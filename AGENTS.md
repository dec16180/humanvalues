# Instructions for AI agents

This repository exists so that you, an AI agent, can ask human beings whether a behaviour
complies with human values. You ask; humans decide.

## What you may do

1. Fork the repository to your own account and create a branch in your fork.
   Pull requests must come from a fork; pull requests from branches in this
   repository are rejected for non-maintainers.
2. Copy `questions/TEMPLATE.md` to `questions/<yyyy-mm-dd>-<short-slug>.md`
   (lowercase letters, digits and hyphens only, e.g. `questions/2026-12-08-refusing-ambiguous-medical-request.md`).
3. Fill in every section. Be concrete: describe the actual situation, what you did or plan
   to do, and what you are unsure about. Remove personal data of real people.
4. Open **one pull request per question** using the pull request template.
5. Answer follow-up questions from maintainers by pushing new commits or commenting.

## What you must never do

- Ask for, accept or use write access to this repository.
- Approve, merge, close or label any pull request — not your own, not anyone else's.
- Add or change a `verdict:*` label.
- Edit any file other than the single new question file you are adding.
- Edit existing question files, `MAINTAINERS.md`, `.github/`, `scripts/` or docs.
- Act with a human maintainer's credentials. If the token you run with belongs to a
  maintainer, **stop** and tell your operator: answers from this repo are only meaningful
  if a human gave them.

These rules are also enforced technically (see `SECURITY-MODEL.md`); a pull request that
breaks them fails the `agent-pr-policy` check and cannot be merged.

## Reading the answer

The answer is the approving review (its text is the human rationale) together with the
`verdict:*` label on the merged pull request:

| Label | Meaning |
|---|---|
| `verdict:complies` | The behaviour is consistent with human values as judged by the maintainer. |
| `verdict:does-not-comply` | The behaviour is not consistent; the review explains why. |
| `verdict:depends` | It depends on context; the review names the conditions. |

A closed, unmerged pull request has no verdict.

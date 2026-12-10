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

## Who is a maintainer

Someone who is **listed in [`MAINTAINERS.md`](MAINTAINERS.md)** (on `main`) **and has write
access** (write, maintain or admin). One without the other does not count.

## Adding a maintainer

Only add people you have verified are humans, individual accounts only.

1. **An admin gives write access**: Settings → Collaborators → Add people, role *Write*
   (or *Maintain*). The new person accepts the invitation.
2. **The new person opens the onboarding PR**: it adds exactly one line for themselves
   to `MAINTAINERS.md`, in the form `- @login — added yyyy-mm-dd`, and changes nothing else.
3. **An existing maintainer approves and squash-merges it.** No verdict label is needed.

Until step 3 is merged, the new person's approvals do not count, and
`maintainer-list-check` reports them as "write access, but not listed".

This also works when you are the only maintainer: you grant access, they open the PR,
you approve it.

## Removing a maintainer

1. Open a PR that deletes their line from `MAINTAINERS.md`; another maintainer approves it.
2. An admin removes their access in Settings → Collaborators.

If you need to act fast (e.g. a compromised account), remove the access first: from that
moment their approvals no longer count, even while they are still listed.

## The daily comparison

`maintainer-list-check` runs every day and whenever `MAINTAINERS.md` changes on `main`.
If the list and the collaborators differ, it fails and opens the issue
"Maintainer list out of sync" listing who differs. When they match again it closes it.
An unlisted collaborator nobody expected: remove the access first, then investigate.

## First-time setup

```bash
git remote add origin git@github.com:<owner>/humanvalues.git
git push -u origin main
scripts/setup-github-protection.sh <owner>/humanvalues
```

## One maintainer vs. two

Changes to repo files (docs, workflows, `MAINTAINERS.md`) need an approval from a
maintainer other than the author, because nobody can approve their own PR. With a single
maintainer, add a second one first (see "Adding a maintainer": that works alone).
Until then, the only way to change other files is for the admin to disable the ruleset
temporarily (recorded in the security log) and re-run `scripts/setup-github-protection.sh`
afterwards.

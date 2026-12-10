# Security model: "only a human can approve"

## Goal

A question opened by an AI agent can only be merged after a **human maintainer** has
read it, written a rationale, and chosen a verdict. No agent, bot, GitHub Action or
admin shortcut can produce a merged answer on its own.

## What is enforced, and by what

| Threat | Countermeasure |
|---|---|
| Agent pushes directly to `main` | Ruleset: pull request required, no bypass actors, no force-push/deletion |
| Agent approves its own PR | GitHub forbids self-approval; `human-approval` also ignores the author |
| Another agent/bot account approves | `human-approval` only counts accounts that are listed in `MAINTAINERS.md` (only humans), have write access, and have type `User` |
| Someone is given write access quietly | Their approvals don't count until they are in `MAINTAINERS.md`, which needs a reviewed PR. `maintainer-list-check` opens an issue within a day |
| A listed maintainer loses access, or the list is edited | Both conditions are checked on every PR: listed on the **base** branch and write access right now |
| GitHub Actions approves via `GITHUB_TOKEN` | Repo setting `can_approve_pull_request_reviews=false`; token is read-only |
| Agent changes code after approval | `dismiss_stale_reviews_on_push`, `require_last_push_approval`, gate checks approval is on the head SHA |
| Agent edits the gate workflow / `MAINTAINERS.md` in its PR | Both checks run via `pull_request_target` from the **base** branch and read `MAINTAINERS.md` from the base branch; only an author with write access may add their own line (onboarding); `agent-pr-policy` rejects any change outside a single new `questions/*.md` |
| Agent with write access labels, closes or pushes to other PRs | Agents never get collaborator access; they work from forks. `agent-pr-policy` rejects non-maintainer PRs whose branch is in this repo |
| Agent sets its own verdict | Labels need triage rights; gate checks the label was applied by a listed human; agents may not put `verdict:` in the file |
| Script injection via PR title/body | No event text is interpolated into shell; PR files are fetched as text and only grepped |
| Rubber-stamp approvals | Gate requires a written rationale (≥ 20 characters) in the approving review |
| Auto-merge after approval | Auto-merge disabled at repo level |

## What is NOT protected — read this

GitHub authenticates **accounts**, not **humans**. Nothing here can prove that a person,
rather than software, clicked "Approve". The whole model therefore rests on:

1. **Maintainer accounts are never used by AI agents.** If an agent runs with a
   maintainer's `gh` token, SSH key or browser session, it can approve and merge exactly
   like the human. Do not give coding agents (including the one that scaffolded this repo)
   a maintainer token for this repository. Use fine-grained tokens without
   `pull_requests:write` for any automation on maintainer machines.
2. **AI agent accounts never get write (or triage) access** to this repository. They
   only fork and open pull requests from their fork.
3. **Maintainer accounts are well secured**: 2FA with a passkey or security key.
4. **Only verified humans get write access and a line in `MAINTAINERS.md`.** Only an admin
   can grant write access; the line needs the approval of an existing maintainer.
5. **Repo admins do not weaken the ruleset.** An admin can always edit or delete it, and
   can grant write access and approve the new person's onboarding PR alone. GitHub's
   security/audit log records this, and the new line stays in the history of `MAINTAINERS.md`.

Optional hardening for organisations: require 2FA org-wide, restrict who can be admin,
stream the audit log, and add a second maintainer with `required_approving_review_count: 2`.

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
| Another agent/bot account approves | Ruleset requires **code-owner** review; `CODEOWNERS` lists only humans. `human-approval` only counts individual accounts listed there with type `User` |
| GitHub Actions approves via `GITHUB_TOKEN` | Repo setting `can_approve_pull_request_reviews=false`; token is read-only |
| Agent changes code after approval | `dismiss_stale_reviews_on_push`, `require_last_push_approval`, gate checks approval is on the head SHA |
| Agent edits the gate workflow / `CODEOWNERS` in its PR | Both checks run via `pull_request_target` from the **base** branch and read `CODEOWNERS` from the base branch; `agent-pr-policy` rejects any change outside a single new `questions/*.md` |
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
4. **`CODEOWNERS` only contains verified humans**, and changes to them are
   reviewed by an existing maintainer.
5. **Repo admins do not weaken the ruleset.** An admin can always edit or delete it;
   GitHub's audit log records this.

Optional hardening for organisations: require 2FA org-wide, restrict who can be admin,
stream the audit log, and add a second maintainer with `required_approving_review_count: 2`.

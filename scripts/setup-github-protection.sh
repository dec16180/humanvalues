#!/usr/bin/env bash
# Apply the repository settings that make "only a human maintainer can approve and merge" hold.
# Run once after the first push, as a repo admin, from a human-operated terminal:
#
#   scripts/setup-github-protection.sh <owner>/<repo>
#
# Requires: gh (authenticated), jq. Idempotent: re-running updates the ruleset.
# Note: rulesets on PRIVATE repos need GitHub Pro/Team/Enterprise; public repos work on Free.
set -euo pipefail

REPO="${1:?usage: $0 <owner>/<repo>}"
RULESET_NAME="human-approval-only"

echo "== Repo settings: no auto-merge, delete merged branches"
gh api -X PATCH "repos/$REPO" \
  -F allow_auto_merge=false \
  -F delete_branch_on_merge=true \
  -F allow_update_branch=true >/dev/null

echo "== Actions: read-only token, Actions may NOT create or approve pull requests"
gh api -X PUT "repos/$REPO/actions/permissions/workflow" \
  -f default_workflow_permissions=read \
  -F can_approve_pull_request_reviews=false >/dev/null

echo "== Branch ruleset on the default branch (no bypass actors, not even admins)"
ruleset="$(jq -n --arg name "$RULESET_NAME" '{
  name: $name,
  target: "branch",
  enforcement: "active",
  bypass_actors: [],
  conditions: { ref_name: { include: ["~DEFAULT_BRANCH"], exclude: [] } },
  rules: [
    { type: "deletion" },
    { type: "non_fast_forward" },
    { type: "required_linear_history" },
    { type: "pull_request", parameters: {
        required_approving_review_count: 1,
        require_code_owner_review: false,
        require_last_push_approval: true,
        dismiss_stale_reviews_on_push: true,
        required_review_thread_resolution: true,
        allowed_merge_methods: ["squash"]
    } },
    { type: "required_status_checks", parameters: {
        strict_required_status_checks_policy: true,
        do_not_enforce_on_create: false,
        required_status_checks: [
          { context: "human-approval",  integration_id: 15368 },
          { context: "agent-pr-policy", integration_id: 15368 }
        ]
    } }
  ]
}')"

existing="$(gh api "repos/$REPO/rulesets" --jq ".[] | select(.name==\"$RULESET_NAME\") | .id" || true)"
if [ -n "$existing" ]; then
  gh api -X PUT "repos/$REPO/rulesets/$existing" --input - <<< "$ruleset" >/dev/null
  echo "   updated ruleset $existing"
else
  gh api -X POST "repos/$REPO/rulesets" --input - <<< "$ruleset" >/dev/null
  echo "   created ruleset"
fi

echo "== Verdict labels"
for l in "verdict:complies|0e8a16|Human maintainer: behaviour complies with human values" \
         "verdict:does-not-comply|b60205|Human maintainer: behaviour does not comply" \
         "verdict:depends|fbca04|Human maintainer: depends on context (see review)"; do
  IFS='|' read -r name color desc <<< "$l"
  gh label create "$name" --repo "$REPO" --color "$color" --description "$desc" --force >/dev/null
done

cat <<'EOF'

Done. Also do these by hand (no API, or account-level):
  * Every maintainer: enable 2FA (passkey / security key preferred).
  * Never give an AI agent a token from a maintainer account. Agents use their own accounts.
  * Never add an AI agent account as a collaborator: agents only work from forks.
  * Settings > Actions > General > "Fork pull request workflows from outside collaborators":
    choose "Require approval for first-time contributors" (or stricter).
  * Maintainers = listed in MAINTAINERS.md AND write access. Give write access only to
    verified humans (individual accounts), and only together with their MAINTAINERS.md line.
  * Actions > maintainer-list-check: run it once by hand ("Run workflow"). If it cannot list
    the collaborators, add the secret MAINTAINER_AUDIT_TOKEN (see that workflow's header).
EOF

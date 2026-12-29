#!/usr/bin/env bash
set -euo pipefail
command -v git >/dev/null || { echo "Git is required." >&2; exit 1; }
command -v gh >/dev/null || { echo "GitHub CLI is required: https://cli.github.com/" >&2; exit 1; }
gh auth status
if [[ ! -d .git ]]; then git init -b main; fi
if [[ -z "$(git config user.name || true)" ]]; then
  read -r -p "Git commit author name: " commit_name
  git config user.name "$commit_name"
fi
if [[ -z "$(git config user.email || true)" ]]; then
  read -r -p "Git commit author email: " commit_email
  git config user.email "$commit_email"
fi
git add .
if ! git rev-parse --verify HEAD >/dev/null 2>&1; then
  git commit -m "Initial CILA research framework"
fi
gh repo create jadhavS04/CILA --public --source . --remote origin --push \
  --description "Collective Intelligence Learning Architecture: policy-aware multi-teacher knowledge transfer and student-model research framework."
echo "CILA repository published. Review repository settings, branch protection, and Actions permissions."

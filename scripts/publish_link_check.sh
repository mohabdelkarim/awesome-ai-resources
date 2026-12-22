#!/usr/bin/env bash
# Commit the weekly report to main. Put suggested README repairs on a branch for
# review and open one issue about them, so AI suggestions never land unreviewed.
set -euo pipefail

report="link-health-report.md"
branch="link-check/repairs"
base="$(git rev-parse HEAD)"
default_branch="$(git branch --show-current)"

if ! git diff --quiet -- README.md; then
  git stash push --quiet -- "$report"
  git switch --quiet -C "$branch"
  git add README.md
  git commit --quiet -m "fix: suggested link repairs"
  # This branch belongs to the bot and is rebuilt from main on every run.
  git push --force origin "$branch"
  git switch --quiet "$default_branch"
  git stash pop --quiet

  title="Review suggested link repairs"
  open_issues="$(gh issue list --state open --search "\"$title\" in:title" --json number --jq length)"
  if [ "$open_issues" = "0" ]; then
    gh issue create --title "$title" --body "The weekly check found dead links and suggested replacements. Review them and open a pull request: ${GITHUB_SERVER_URL}/${GITHUB_REPOSITORY}/compare/${default_branch}...${branch}?expand=1"
  fi
fi

# A new date alone is not worth a commit, except once every 4 weeks: GitHub
# disables cron in public repos after 60 days without activity.
last="$(git log -1 --format=%ct "$base" -- "$report")"
age_days=$(( ($(date +%s) - ${last:-0}) / 86400 ))
if git diff --quiet -I '^# Link report:' -- "$report" && [ "$age_days" -lt 28 ]; then
  echo "Results unchanged; skipping date-only commit."
  exit 0
fi

git add "$report"
git commit --quiet -m "chore: update link check report"
git push origin "$default_branch"

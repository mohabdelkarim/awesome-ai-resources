#!/usr/bin/env bash
# Commit the weekly report to main. Put suggested README repairs on a branch for
# review and open one pull request, so AI suggestions never land unreviewed.
set -euo pipefail

report="link-health-report.md"
branch="link-check/repairs"
base="$(git rev-parse HEAD)"

if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
  cat "$report" >> "$GITHUB_STEP_SUMMARY"
fi
if [ -z "${GH_TOKEN:-}" ]; then
  echo "OWNER_TOKEN is not set; report is in the job summary, nothing pushed."
  exit 0
fi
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
  body="The weekly check found dead links and suggested replacements. Open every new link before merging."
  compare="${GITHUB_SERVER_URL}/${GITHUB_REPOSITORY}/compare/${default_branch}...${branch}?expand=1"
  open_prs="$(gh pr list --state open --head "$branch" --json number --jq length)"
  if [ "$open_prs" = "0" ]; then
    # The default bot token may not open pull requests; fall back to an issue.
    if ! gh pr create --base "$default_branch" --head "$branch" --title "$title" --body "$body"; then
      open_issues="$(gh issue list --state open --search "\"$title\" in:title" --json number --jq length)"
      if [ "$open_issues" = "0" ]; then
        gh issue create --title "$title" --body "$body Open a pull request: $compare"
      fi
    fi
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

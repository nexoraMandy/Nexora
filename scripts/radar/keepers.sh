#!/usr/bin/env bash
# Each robot that keeps the lists of the site alive looks at the others when its run ends (28/12/2026: radar-ink stopped at 07:42 UTC and nobody
# noticed; its schedule never fires on GitHub). One with no run waiting or going, whose last run ended more than 10 minutes ago, is started
# again. A run cancelled by hand in the Actions tab stays stopped, and .github/keeper-off stops them all (the caller asks for it first).
#   scripts/radar/keepers.sh NAME_OF_THE_CALLER          (DRY=1 only says what it would start)
set -uo pipefail
for robot in radar-top10 radar-base radar-ink radar-wallets radar-stories; do
  [ "$robot" != "${1:-}" ] || continue
  last=$(gh api "repos/$GITHUB_REPOSITORY/actions/workflows/$robot.yml/runs?branch=main&per_page=1" --jq '.workflow_runs[0] | [.status, (.conclusion // "-"), .updated_at] | join(" ")') || { echo "$robot: not read"; continue; }
  read -r status conclusion at <<< "$last"
  age=$(( $(date +%s) - $(date -d "${at:-now}" +%s) ))
  echo "$robot: $status $conclusion, ${age}s ago"
  [ "$status" = completed ] && [ "$conclusion" != cancelled ] && [ "$age" -gt 600 ] || continue
  echo "$robot had stopped: starting it again"
  [ -n "${DRY:-}" ] || gh workflow run "$robot.yml" --repo "$GITHUB_REPOSITORY" --ref main || echo "$robot: could not be started"
done
exit 0

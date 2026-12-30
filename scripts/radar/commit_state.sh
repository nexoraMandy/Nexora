#!/usr/bin/env bash
# Runs a radar step against the state branch and pushes it, retrying on a concurrent
# push. Each attempt starts again from the remote branch; the steps are idempotent.
#   scripts/radar/commit_state.sh BRANCH "commit message" 'node scripts/radar/run.cjs collect "$STATE"'
set -euo pipefail
BRANCH="$1"; MSG="$2"; CMD="$3"
export STATE="$PWD/.radar-state"
# Recorded: the page shows it from now on, and a token that has just entered goes to the owner's Telegram. Nothing here can spoil the round.
recorded() { [ -z "${TELEGRAM_TOKEN:-}" ] || timeout 60 python3 "$(dirname "$0")/notify.py" "$STATE" || true; exit "$FAILED"; }
git config user.name "nexora-radar-bot"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
for attempt in 1 2 3 4 5; do
  git worktree remove --force "$STATE" 2>/dev/null || rm -rf "$STATE"
  git worktree prune
  if git fetch -q --depth 5 origin "$BRANCH" 2>/dev/null; then
    git worktree add -q --detach "$STATE" FETCH_HEAD
  else
    # First run of a new state branch: seed it from the production checkpoint.
    git fetch -q --depth 1 origin nexora-radar-state
    git worktree add -q --detach "$STATE" FETCH_HEAD
  fi
  FAILED=0; bash -c "$CMD" || FAILED=1   # a failed review still records its failure flag
  git -C "$STATE" add radar
  if git -C "$STATE" diff --cached --quiet; then echo "nothing to commit"; exit $FAILED; fi
  git -C "$STATE" commit -q -m "$MSG"
  if git -C "$STATE" push -q origin "HEAD:refs/heads/$BRANCH"; then recorded; fi
  # Another robot wrote first, in other files: this one commit goes on top of what is there now. A cherry-pick, never a rebase: the fetch is
  # shallow, and when the others pushed more than 5 times in the meantime a rebase found no common past, replayed old commits, hit a conflict
  # and threw the whole round away (28/12/2026: the wallets, and the neurons with them, stood still from 08:34 to 09:14 UTC).
  MINE=$(git -C "$STATE" rev-parse HEAD)
  for replay in 1 2 3 4 5 6; do
    sleep $((replay * 2))
    git -C "$STATE" fetch -q --depth 5 origin "$BRANCH" || continue
    git -C "$STATE" checkout -q --detach FETCH_HEAD || break
    git -C "$STATE" cherry-pick "$MINE" >/dev/null || { git -C "$STATE" cherry-pick --abort || true; break; }
    if git -C "$STATE" push -q origin "HEAD:refs/heads/$BRANCH"; then recorded; fi
  done
  echo "push conflict, full retry $attempt"; sleep $((attempt * 7))
done
exit 1

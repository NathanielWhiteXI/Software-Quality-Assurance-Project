#!/bin/bash
# Phase 6 weekly integration script.
# Runs the daily workflow seven times using a different session set each day
# and carries the previous day's current accounts output into the next day.

set -euo pipefail
PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CURRENT_FILE="${1:-$PROJECT_ROOT/tests/current_accounts/currentaccounts.txt}"
MASTER_FILE="${2:-$PROJECT_ROOT/tests/current_accounts/masteraccounts.txt}"
SESSIONS_ROOT="${3:-$PROJECT_ROOT/phase6_sessions}"
OUTPUT_ROOT="${4:-$PROJECT_ROOT/phase6_output/weekly_run}"
mkdir -p "$OUTPUT_ROOT"
PREV_CURRENT="$CURRENT_FILE"; PREV_MASTER="$MASTER_FILE"
for day in 1 2 3 4 5 6 7; do
  DAY_DIR="$OUTPUT_ROOT/day$day"
  "$PROJECT_ROOT/scripts/daily.sh" "$PREV_CURRENT" "$PREV_MASTER" "$SESSIONS_ROOT/day$day" "$DAY_DIR"
  PREV_CURRENT="$DAY_DIR/currentaccounts.txt"; PREV_MASTER="$DAY_DIR/masteraccounts.txt"
done
echo "Weekly run complete: $OUTPUT_ROOT"

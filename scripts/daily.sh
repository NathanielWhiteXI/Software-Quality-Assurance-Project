#!/bin/bash
# Phase 6 daily integration script.
# Runs multiple front-end sessions, stores one transaction file per session,
# merges those files, and invokes the back end on the merged file.

set -euo pipefail
PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-python3}"
CURRENT_IN="${1:-$PROJECT_ROOT/tests/current_accounts/currentaccounts.txt}"
MASTER_IN="${2:-$PROJECT_ROOT/tests/current_accounts/masteraccounts.txt}"
SESSIONS_DIR="${3:-$PROJECT_ROOT/phase6_sessions/day1}"
WORK_DIR="${4:-$PROJECT_ROOT/phase6_output/day1}"
mkdir -p "$WORK_DIR/session_outputs"
MERGED_FILE="$WORK_DIR/merged_daily_transactions.txt"
: > "$MERGED_FILE"
while IFS= read -r -d '' session_file; do
  name="$(basename "$session_file" .txt)"
  output_file="$WORK_DIR/session_outputs/${name}_transactions.txt"
  CURRENT_ACCOUNTS_FILE="$CURRENT_IN" TRANSACTION_OUTPUT_FILE="$output_file" "$PYTHON_BIN" "$PROJECT_ROOT/src/main.py" t < "$session_file" > /dev/null
  cat "$output_file" >> "$MERGED_FILE"
done < <(find "$SESSIONS_DIR" -maxdepth 1 -type f -name '*.txt' -print0 | sort -z)
"$PYTHON_BIN" "$PROJECT_ROOT/src/backend_main.py" --transactions "$MERGED_FILE" --current-in "$CURRENT_IN" --master-in "$MASTER_IN" --current-out "$WORK_DIR/currentaccounts.txt" --master-out "$WORK_DIR/masteraccounts.txt"
echo "Daily run complete: $WORK_DIR"

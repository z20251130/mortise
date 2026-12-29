#!/usr/bin/env bash
# Bisection helper: find the test file that leaves state behind.
# Usage: bash find-polluter.sh <test_cmd> <test_file_glob>
# Example: bash find-polluter.sh 'python3 -m pytest' 'tests/test_*.py'
#
# For every test file matching <test_file_glob> (run in sorted order) the
# script snapshots the working tree, runs `<test_cmd> <test_file>`, and
# snapshots again. The first test after whose run new paths appear is the
# polluter: it leaked shared state into the tree. Tests that only read
# existing state are never flagged, no matter whether they pass or fail.
#
# Exit codes: 0 clean, 1 polluter found, 2 usage error / no test matched.
# Dependencies: bash and standard tools only (find, sort, comm, wc).
# The script creates no temp files of its own; run it from a clean tree
# because it detects paths that appear DURING the runs.

set -u

if [ $# -ne 2 ]; then
  echo "Usage: bash $0 <test_cmd> <test_file_glob>" >&2
  echo "Example: bash $0 'python3 -m pytest' 'tests/test_*.py'" >&2
  exit 2
fi

TEST_CMD="$1"
TEST_PATTERN="$2"

# Accept the glob written with or without a leading ./ ; find -path cannot
# match '**/' against zero directory levels, so also try the pattern with
# '**/' collapsed to cover files directly under the base directory.
TEST_PATTERN="${TEST_PATTERN#./}"
TEST_FILES=$(find . \( -path "./$TEST_PATTERN" -o -path "./${TEST_PATTERN//\*\*\//}" \) | sort -u)
if [ -z "$TEST_FILES" ]; then
  echo "No test files match pattern: $TEST_PATTERN" >&2
  exit 2
fi
TOTAL=$(printf '%s\n' "$TEST_FILES" | wc -l | tr -d ' ')

echo "Test command: $TEST_CMD"
echo "Test files matched: $TOTAL"
echo ""

snapshot() {
  find . -mindepth 1 | sort
}

COUNT=0
for TEST_FILE in $TEST_FILES; do
  COUNT=$((COUNT + 1))
  BEFORE=$(snapshot)
  # shellcheck disable=SC2086  # TEST_CMD is intentionally word-split
  $TEST_CMD "$TEST_FILE" > /dev/null 2>&1 || true
  AFTER=$(snapshot)
  NEW_PATHS=$(comm -13 <(printf '%s\n' "$BEFORE") <(printf '%s\n' "$AFTER"))
  if [ -n "$NEW_PATHS" ]; then
    echo ""
    echo "FOUND POLLUTER: $TEST_FILE"
    echo "State left behind:"
    printf '%s\n' "$NEW_PATHS"
    echo ""
    echo "To investigate:"
    echo "  bash $0 '$TEST_CMD' '$TEST_PATTERN'   # Re-run the bisection"
    echo "  $TEST_CMD $TEST_FILE    # Run just this test"
    echo "  cat $TEST_FILE          # Review test code"
    exit 1
  fi
  echo "[$COUNT/$TOTAL] clean: $TEST_FILE"
done

echo ""
echo "No polluter found - all tests leave the tree as they found it."
exit 0

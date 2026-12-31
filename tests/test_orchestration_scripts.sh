#!/usr/bin/env bash
# Tests for the Mortise plan-orchestration scripts: plan-repo, plan-workspace,
# task-brief, task-tick, review-package live in the shared skill directory;
# worktree-open, worktree-close live in the standalone scenario directory
# (src/scenarios/standalone/skills/orchestrating-plans/scripts).
#
# Each scenario runs against its own temporary Git repository (mktemp -d,
# removed on exit) and pins exit codes and edge behavior from the spec,
# with extra depth on the two review focuses:
#   #1  --uncommitted snapshots must leave the real .git/index, HEAD and
#       worktree byte-identical, with no temp-index or snapshots/ residue,
#       and must exclude the .mortise/workspace/ drafts from the snapshot.
#   #2  task-boundary lexing: exact task-ID matching (Task 1 vs Task 12 /
#       Task 1a), fenced-code state machine, translated headings.
#
# All script invocations go through `bash <script>` so nothing depends on
# exec bits (packaging extractors strip them).
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
MORTISE_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SCRIPTS="$MORTISE_ROOT/src/skills/orchestrating-plans/scripts"
WT_SCRIPTS="$MORTISE_ROOT/src/scenarios/standalone/skills/orchestrating-plans/scripts"

FAILURES=0
TEST_ROOT=""
RC=0
OUT=""

pass() { echo "  [PASS] $1"; }
fail() {
    echo "  [FAIL] $1"
    FAILURES=$((FAILURES + 1))
    if [ $# -gt 1 ]; then echo "    $2"; fi
}

cleanup() {
    if [ -n "$TEST_ROOT" ] && [ -d "$TEST_ROOT" ]; then
        rm -rf "$TEST_ROOT"
    fi
}
trap cleanup EXIT

# Run a script from a working directory, capturing stdout+stderr into OUT
# and the exit status into RC. Never relies on the exec bit.
run() {
    local dir=$1 script=$2
    shift 2
    RC=0
    OUT=$(cd "$dir" && bash "$script" "$@" 2>&1) || RC=$?
}

# Same spelling of physical paths the scripts themselves print, so string
# comparisons line up (git resolves symlinks; mktemp parents may be links).
physical_path() {
    (cd "$1" && if command -v cygpath >/dev/null 2>&1; then cygpath -m "$PWD"; else pwd; fi)
}

grep_ok() { # PATTERN FILE LABEL
    if grep -q -- "$1" "$2"; then pass "$3"; else fail "$3" "pattern not found: $1"; fi
}
grep_no() { # PATTERN FILE LABEL
    if grep -q -- "$1" "$2"; then fail "$3" "unexpected pattern present: $1"; else pass "$3"; fi
}

idx_path() { # absolute path of the repo's real index file
    local p
    p=$(cd "$REPO" && git rev-parse --git-path index)
    case $p in
        /*) ;;
        *) p="$REPO/$p" ;;
    esac
    printf '%s\n' "$p"
}
sha_of() { sha256sum "$1" | cut -d' ' -f1; }
line_of() { # REGEX  -> first matching line of OUT
    printf '%s\n' "$OUT" | sed -n "s/$1/\\1/p" | head -n 1
}

field_of() { # KEY -> value of the first KEY<TAB>value line in OUT
    printf '%s\n' "$OUT" | awk -F '\t' -v k="$1" '$1 == k { print $2; exit }'
}

# Fresh one-commit repository for a worktree-open scenario group.
mk_wtrepo() {
    mkdir -p "$1"
    git init -q -b main "$1"
    printf 'base\n' > "$1/base.txt"
    git -C "$1" add -A
    git -C "$1" -c user.name=t -c user.email=t@example.com -c commit.gpgsign=false commit -qm init
}

main() {
    echo "=== Mortise orchestration scripts ==="

    # RED guard: every script must exist (shared + standalone scenario area).
    for s in plan-repo plan-workspace task-brief task-tick review-package; do
        if [ -f "$SCRIPTS/$s" ]; then
            pass "script exists: $s"
        else
            fail "script exists: $s" "missing file: $SCRIPTS/$s"
        fi
    done
    for s in worktree-open worktree-close; do
        if [ -f "$WT_SCRIPTS/$s" ]; then
            pass "script exists: $s"
        else
            fail "script exists: $s" "missing file: $WT_SCRIPTS/$s"
        fi
    done
    if [ "$FAILURES" -ne 0 ]; then
        echo "FAILED: $FAILURES assertion(s) — scripts missing."
        exit 1
    fi

    TEST_ROOT="$(mktemp -d)"
    # Hard stop BEFORE any mkdir: with TEST_ROOT empty, mkdir -p /repo would
    # try to create directories at the filesystem root. Every git command
    # below must run inside the temp repo, never in whatever directory the
    # suite was started from.
    if [ -z "$TEST_ROOT" ]; then
        echo "FAILED: temp setup broken (TEST_ROOT empty)"
        exit 1
    fi
    mkdir -p "$TEST_ROOT/repo" "$TEST_ROOT/fixtures" "$TEST_ROOT/plain"
    REPO="$(physical_path "$TEST_ROOT/repo")"
    FIX="$TEST_ROOT/fixtures"
    if [ ! -d "$REPO" ] || [ ! -d "$FIX" ]; then
        echo "FAILED: temp setup broken (TEST_ROOT=$TEST_ROOT REPO=$REPO FIX=$FIX)"
        exit 1
    fi

    # ------------------------------------------------------------------
    # Scenario 1a: plan-repo — repository resolution and its two stop paths.
    # ------------------------------------------------------------------
    run "$TEST_ROOT/plain" "$SCRIPTS/plan-repo"
    [ "$RC" -eq 2 ] && pass "plan-repo outside any repository exits 2" \
        || fail "plan-repo outside any repository exits 2" "exit: $RC, out: $OUT"

    run "$TEST_ROOT/plain" "$SCRIPTS/plan-repo" --with-commit
    [ "$RC" -eq 2 ] && pass "plan-repo --with-commit outside any repository exits 2" \
        || fail "plan-repo --with-commit outside any repository exits 2" "exit: $RC, out: $OUT"

    git init -q -b main "$REPO"
    run "$REPO" "$SCRIPTS/plan-repo"
    if [ "$RC" -eq 0 ] && [ "$OUT" = "$REPO" ]; then
        pass "plan-repo prints the repo root before the first commit"
    else
        fail "plan-repo prints the repo root before the first commit" "exit: $RC, out: $OUT"
    fi

    run "$REPO" "$SCRIPTS/plan-repo" --with-commit
    [ "$RC" -eq 2 ] && pass "plan-repo --with-commit in a repo with no commit exits 2" \
        || fail "plan-repo --with-commit in a repo with no commit exits 2" "exit: $RC, out: $OUT"

    run "$REPO" "$SCRIPTS/plan-repo" bogus-arg
    [ "$RC" -eq 2 ] && pass "plan-repo rejects extra arguments with exit 2" \
        || fail "plan-repo rejects extra arguments with exit 2" "exit: $RC, out: $OUT"

    # ------------------------------------------------------------------
    # Fixture files. Business files live in the repo; every plan the S4
    # snapshot math must not see lives OUTSIDE the repo.
    # ------------------------------------------------------------------
    cat > "$REPO/plan.md" <<'PLAN'
# Mortise demo plan

### Task 1: Scaffold

Create app.py, lib.py and service.py.

- [ ] files created

### Task 2: Wire up

Wire the modules together.
PLAN

    cat > "$FIX/main-plan.md" <<'PLAN'
# Demo plan

## Context

Shared context, not a task.

### Task 1: First task

FIRST BODY

#### Task 1a: First sub-task

SUB-A1 BODY

### Task 12: Decoy task

DECOY BODY

### Task 2: Second task

SECOND BODY

#### Task 2.1: Dotted sub-task

DOT BODY
PLAN

    cat > "$FIX/plan-unclosed.md" <<'PLAN'
# Example plan

### Task 1: First task

```sh
echo one
```

```sh
echo two

### Task 2: Second task

TASK2-MARKER

### Task 3: Third task

TASK3-MARKER
PLAN

    cat > "$FIX/plan-translated.md" <<'PLAN'
# Plan: 示例

### 任务 1: 第一个任务

内容一

### 任务 2: 第二个任务

内容二
PLAN

    cat > "$FIX/plan-tick.md" <<'PLAN'
# Tick plan

Intro checkbox below must stay unchecked:

- [ ] intro item

### Task 1: First task

- [ ] step one
- [ ] step two

```sh
echo demo
- [ ] fence item
```

  - [ ] indented sub-item

#### Task 1a: Sub-task

- [ ] sub step

### Task 12: Decoy

- [ ] decoy step

### Task 2: Second

- [ ] second step

## Tail

- [ ] tail item
PLAN

    cat > "$FIX/plan-tick-expected.md" <<'PLAN'
# Tick plan

Intro checkbox below must stay unchecked:

- [ ] intro item

### Task 1: First task

- [x] step one
- [x] step two

```sh
echo demo
- [ ] fence item
```

  - [ ] indented sub-item

#### Task 1a: Sub-task

- [x] sub step

### Task 12: Decoy

- [ ] decoy step

### Task 2: Second

- [ ] second step

## Tail

- [ ] tail item
PLAN

    mkdir -p "$FIX/alpha" "$FIX/beta"
    printf '# Alpha plan\n\n### Task 1: Alpha work\n\nAlpha-only text.\n' > "$FIX/alpha/plan.md"
    printf '# Beta plan\n\n### Task 1: Beta work\n\nBeta-only text.\n' > "$FIX/beta/plan.md"

    # Business files the committed-range and snapshot scenarios diff against.
    printf 'base app\n' > "$REPO/app.py"
    printf 'base lib\n' > "$REPO/lib.py"
    printf 'base service\n' > "$REPO/service.py"

    # Initial commit: everything tracked from here on.
    git -C "$REPO" add -A
    git -C "$REPO" -c user.name=t -c user.email=t@example.com -c commit.gpgsign=false commit -qm init
    C0=$(git -C "$REPO" rev-parse HEAD)

    # ------------------------------------------------------------------
    # Scenario 1b: plan-workspace — per-plan workspace under .mortise/workspace.
    # ------------------------------------------------------------------
    run "$REPO" "$SCRIPTS/plan-workspace"
    [ "$RC" -eq 2 ] && pass "plan-workspace without a plan exits 2" \
        || fail "plan-workspace without a plan exits 2" "exit: $RC, out: $OUT"

    run "$REPO" "$SCRIPTS/plan-workspace" no-such-plan.md
    [ "$RC" -eq 2 ] && pass "plan-workspace with a missing plan file exits 2" \
        || fail "plan-workspace with a missing plan file exits 2" "exit: $RC, out: $OUT"

    run "$REPO" "$SCRIPTS/plan-workspace" "https://docs.example.com/plan.md"
    [ "$RC" -eq 2 ] && pass "plan-workspace rejects a URL with exit 2" \
        || fail "plan-workspace rejects a URL with exit 2" "exit: $RC, out: $OUT"

    run "$REPO" "$SCRIPTS/plan-workspace" -C "$TEST_ROOT/no-such-dir" plan.md
    [ "$RC" -eq 2 ] && pass "plan-workspace -C with a missing directory exits 2" \
        || fail "plan-workspace -C with a missing directory exits 2" "exit: $RC, out: $OUT"

    run "$REPO" "$SCRIPTS/plan-workspace" plan.md
    WS_REPO="$REPO/.mortise/workspace/plan"
    if [ "$RC" -eq 0 ] && [ "$OUT" = "$WS_REPO" ] && [ -d "$WS_REPO" ]; then
        pass "plan-workspace prints and creates <repo>/.mortise/workspace/<slug>"
    else
        fail "plan-workspace prints and creates <repo>/.mortise/workspace/<slug>" "exit: $RC, out: $OUT"
    fi
    if [ -f "$WS_REPO/plan-path" ] && [ "$(cat "$WS_REPO/plan-path")" = "plan.md" ]; then
        pass "workspace records its owning plan in plan-path (repo-relative)"
    else
        fail "workspace records its owning plan in plan-path (repo-relative)" \
            "marker: $(cat "$WS_REPO/plan-path" 2>/dev/null)"
    fi
    if [ -f "$REPO/.mortise/workspace/.gitignore" ] && [ "$(cat "$REPO/.mortise/workspace/.gitignore")" = "*" ]; then
        pass "first run creates .mortise/workspace/.gitignore containing *"
    else
        fail "first run creates .mortise/workspace/.gitignore containing *"
    fi

    printf 'artifact\n' > "$WS_REPO/artifact.md"
    status="$(git -C "$REPO" status --porcelain)"
    case "$status" in
        *.mortise*) fail "workspace invisible to git status" "status: $status" ;;
        *) pass "workspace invisible to git status" ;;
    esac
    git -C "$REPO" add -A
    staged="$(git -C "$REPO" diff --cached --name-only)"
    case "$staged" in
        *.mortise*) fail "git add -A does not stage the workspace" "staged: $staged" ;;
        *) pass "git add -A does not stage the workspace" ;;
    esac
    git -C "$REPO" reset -q

    run "$REPO" "$SCRIPTS/plan-workspace" "$FIX/alpha/plan.md"
    WS_A="$OUT"
    run "$REPO" "$SCRIPTS/plan-workspace" "$FIX/beta/plan.md"
    WS_B="$OUT"
    if [ -n "$WS_A" ] && [ -n "$WS_B" ] && [ "$WS_A" != "$WS_B" ] \
        && [ -d "$WS_A" ] && [ -d "$WS_B" ]; then
        pass "same-basename plans in different directories get distinct workspaces"
    else
        fail "same-basename plans in different directories get distinct workspaces" "a: $WS_A, b: $WS_B"
    fi
    if [ "$(cat "$WS_A/plan-path" 2>/dev/null)" = "$FIX/alpha/plan.md" ] \
        && [ "$(cat "$WS_B/plan-path" 2>/dev/null)" = "$FIX/beta/plan.md" ]; then
        pass "each out-of-repo workspace marks its owning plan with an absolute path"
    else
        fail "each out-of-repo workspace marks its owning plan with an absolute path" \
            "a: $(cat "$WS_A/plan-path" 2>/dev/null), b: $(cat "$WS_B/plan-path" 2>/dev/null)"
    fi

    run "$TEST_ROOT" "$SCRIPTS/plan-workspace" -C "$REPO" plan.md
    [ "$RC" -eq 0 ] && [ "$OUT" = "$WS_REPO" ] \
        && pass "plan-workspace -C DIR resolves DIR's workspace" \
        || fail "plan-workspace -C DIR resolves DIR's workspace" "exit: $RC, out: $OUT"

    # ------------------------------------------------------------------
    # Scenario 2: task-brief — exact slicing, fences, translated headings.
    # ------------------------------------------------------------------
    run "$REPO" "$SCRIPTS/task-brief"
    [ "$RC" -eq 2 ] && pass "task-brief without arguments exits 2" \
        || fail "task-brief without arguments exits 2" "exit: $RC, out: $OUT"

    run "$REPO" "$SCRIPTS/task-brief" no-such-plan.md 1
    [ "$RC" -eq 2 ] && pass "task-brief with a missing plan file exits 2" \
        || fail "task-brief with a missing plan file exits 2" "exit: $RC, out: $OUT"

    run "$REPO" "$SCRIPTS/task-brief" "https://docs.example.com/plan.md" 1
    [ "$RC" -eq 2 ] && pass "task-brief rejects a URL with exit 2" \
        || fail "task-brief rejects a URL with exit 2" "exit: $RC, out: $OUT"

    brief1="$TEST_ROOT/brief-1.md"
    run "$REPO" "$SCRIPTS/task-brief" "$FIX/main-plan.md" 1 "$brief1"
    if [ "$RC" -eq 0 ] && grep -q "FIRST BODY" "$brief1" \
        && grep -q "#### Task 1a: First sub-task" "$brief1" \
        && grep -q "SUB-A1 BODY" "$brief1" \
        && ! grep -q "DECOY BODY" "$brief1" \
        && ! grep -q "SECOND BODY" "$brief1"; then
        pass "task-brief 1 keeps Task 1 plus sub-task 1a, excluding Task 12 and Task 2"
    else
        fail "task-brief 1 keeps Task 1 plus sub-task 1a, excluding Task 12 and Task 2" "exit: $RC"
    fi

    brief12="$TEST_ROOT/brief-12.md"
    run "$REPO" "$SCRIPTS/task-brief" "$FIX/main-plan.md" 12 "$brief12"
    if [ "$RC" -eq 0 ] && grep -q "DECOY BODY" "$brief12" \
        && ! grep -q "FIRST BODY" "$brief12" \
        && ! grep -q "SECOND BODY" "$brief12"; then
        pass "task-brief 12 extracts exactly Task 12 (no prefix collision)"
    else
        fail "task-brief 12 extracts exactly Task 12 (no prefix collision)" "exit: $RC"
    fi

    unclosed="$TEST_ROOT/unclosed-brief.md"
    run "$REPO" "$SCRIPTS/task-brief" "$FIX/plan-unclosed.md" 1 "$unclosed"
    if [ "$RC" -eq 4 ] && [ ! -e "$unclosed" ] && printf '%s' "$OUT" | grep -q "never closes"; then
        pass "unclosed fence swallowing the next task exits 4 and cleans up the brief file"
    else
        fail "unclosed fence swallowing the next task exits 4 and cleans up the brief file" \
            "exit: $RC, out: $OUT"
    fi

    run "$REPO" "$SCRIPTS/task-brief" "$FIX/plan-unclosed.md" 2 "$unclosed"
    if [ "$RC" -eq 3 ] && printf '%s' "$OUT" | grep -q "never closes"; then
        pass "a fence hiding the requested heading reports the fence with exit 3"
    else
        fail "a fence hiding the requested heading reports the fence with exit 3" "exit: $RC, out: $OUT"
    fi

    run "$REPO" "$SCRIPTS/task-brief" "$FIX/plan-translated.md" 1 "$TEST_ROOT/translated-brief.md"
    if [ "$RC" -eq 3 ] && printf '%s' "$OUT" | grep -q 'English word "Task"' \
        && printf '%s' "$OUT" | grep -q "任务 1"; then
        pass "translated task headings exit 3 with the English-Task hint"
    else
        fail "translated task headings exit 3 with the English-Task hint" "exit: $RC, out: $OUT"
    fi

    brief21="$TEST_ROOT/brief-21.md"
    run "$REPO" "$SCRIPTS/task-brief" "$FIX/main-plan.md" 2.1 "$brief21"
    if [ "$RC" -eq 0 ] && grep -q "DOT BODY" "$brief21" && ! grep -q "SECOND BODY" "$brief21"; then
        pass "task-brief matches dotted ID 2.1 exactly"
    else
        fail "task-brief matches dotted ID 2.1 exactly" "exit: $RC"
    fi

    brief2="$TEST_ROOT/brief-2.md"
    run "$REPO" "$SCRIPTS/task-brief" "$FIX/main-plan.md" 2 "$brief2"
    if [ "$RC" -eq 0 ] && grep -q "SECOND BODY" "$brief2" && grep -q "DOT BODY" "$brief2" \
        && ! grep -q "DECOY BODY" "$brief2"; then
        pass "task-brief 2 keeps its dotted sub-task 2.1"
    else
        fail "task-brief 2 keeps its dotted sub-task 2.1" "exit: $RC"
    fi

    run "$REPO" "$SCRIPTS/task-brief" "$FIX/main-plan.md" 99 "$TEST_ROOT/none.md"
    [ "$RC" -eq 3 ] && pass "task-brief with an unknown task ID exits 3" \
        || fail "task-brief with an unknown task ID exits 3" "exit: $RC, out: $OUT"

    run "$REPO" "$SCRIPTS/task-brief" "$FIX/main-plan.md" 1
    default_brief=$(printf '%s\n' "$OUT" | sed -n 's/^wrote \(.*\): [0-9][0-9]* lines$/\1/p' | head -n 1)
    ws_fix="$REPO/.mortise/workspace/main-plan"
    if [ "$RC" -eq 0 ] && [ "$default_brief" = "$ws_fix/task-1-brief.md" ] && [ -s "$default_brief" ]; then
        pass "task-brief default outfile lands in the plan's workspace"
    else
        fail "task-brief default outfile lands in the plan's workspace" "exit: $RC, got: $default_brief"
    fi

    run "$TEST_ROOT" "$SCRIPTS/task-brief" -C "$REPO" plan.md 1 "$TEST_ROOT/c-brief.md"
    [ "$RC" -eq 0 ] && grep -q "Create app.py" "$TEST_ROOT/c-brief.md" \
        && pass "task-brief -C DIR reads DIR's plan" \
        || fail "task-brief -C DIR reads DIR's plan" "exit: $RC, out: $OUT"

    # ------------------------------------------------------------------
    # Scenario 3: task-tick — byte-exact section flip matrix.
    # ------------------------------------------------------------------
    run "$REPO" "$SCRIPTS/task-tick"
    [ "$RC" -eq 2 ] && pass "task-tick without arguments exits 2" \
        || fail "task-tick without arguments exits 2" "exit: $RC, out: $OUT"

    run "$REPO" "$SCRIPTS/task-tick" no-such-plan.md 1
    [ "$RC" -eq 2 ] && pass "task-tick with a missing plan file exits 2" \
        || fail "task-tick with a missing plan file exits 2" "exit: $RC, out: $OUT"

    cp "$FIX/plan-tick.md" "$FIX/tick-run.md"
    run "$REPO" "$SCRIPTS/task-tick" "$FIX/tick-run.md" 1
    if [ "$RC" -eq 0 ] && cmp -s "$FIX/tick-run.md" "$FIX/plan-tick-expected.md"; then
        pass "task-tick flips only Task 1's line-start boxes (fence/indent/others untouched)"
    else
        fail "task-tick flips only Task 1's line-start boxes (fence/indent/others untouched)" "exit: $RC"
        diff "$FIX/plan-tick-expected.md" "$FIX/tick-run.md" 2>/dev/null | sed 's/^/    /' | head -n 10
    fi

    run "$REPO" "$SCRIPTS/task-tick" "$FIX/tick-run.md" 1
    if [ "$RC" -eq 0 ] && cmp -s "$FIX/tick-run.md" "$FIX/plan-tick-expected.md"; then
        pass "task-tick re-run is idempotent (exit 0, file unchanged)"
    else
        fail "task-tick re-run is idempotent (exit 0, file unchanged)" "exit: $RC"
    fi

    tick_before=$(sha_of "$FIX/tick-run.md")
    run "$REPO" "$SCRIPTS/task-tick" "$FIX/tick-run.md" 99
    if [ "$RC" -eq 3 ] && [ "$(sha_of "$FIX/tick-run.md")" = "$tick_before" ] \
        && [ -z "$(find "$FIX" -name '*.tmp.*' 2>/dev/null)" ]; then
        pass "task-tick with an unknown task exits 3, leaves the file byte-identical, no temp residue"
    else
        fail "task-tick with an unknown task exits 3, leaves the file byte-identical, no temp residue" \
            "exit: $RC"
    fi

    run "$REPO" "$SCRIPTS/task-tick" "$FIX/plan-translated.md" 1
    [ "$RC" -eq 3 ] && pass "task-tick on a plan without Task headings exits 3" \
        || fail "task-tick on a plan without Task headings exits 3" "exit: $RC, out: $OUT"

    run "$REPO" "$SCRIPTS/task-tick" "$FIX/plan-unclosed.md" 2
    [ "$RC" -eq 3 ] && pass "task-tick refuses a task hidden behind an unclosed fence (exit 3)" \
        || fail "task-tick refuses a task hidden behind an unclosed fence (exit 3)" "exit: $RC, out: $OUT"

    cp "$FIX/plan-tick.md" "$FIX/tick-c.md"
    run "$TEST_ROOT" "$SCRIPTS/task-tick" -C "$FIX" tick-c.md 1
    if [ "$RC" -eq 0 ] && cmp -s "$FIX/tick-c.md" "$FIX/plan-tick-expected.md"; then
        pass "task-tick -C DIR ticks DIR's plan"
    else
        fail "task-tick -C DIR ticks DIR's plan" "exit: $RC"
    fi

    # Nested 4-backtick / tilde fences and 2-space list-indented fences must NOT
    # prematurely close on inner 3-backtick fences or flip fenced checkboxes.
    cat > "$FIX/plan-nested-fences.md" <<'PLAN'
# Nested Fence Plan

### Task 1: Markdown tool

- [ ] real step before nested fence

````markdown
Example task snippet:
- [ ] decoy checkbox before inner fence
```python
def demo():
    return True
```
### Task 2: Decoy heading after inner 3-backtick fence
- [ ] decoy checkbox after inner 3-backtick fence
````

- [ ] real step with indented fence
  ```sh
- [ ] decoy checkbox inside 2-space indented fence
  ```

~~~markdown
```
- [ ] decoy checkbox inside tilde fence
```
~~~

- [ ] final real step in Task 1

### Task 2: Real second task

- [ ] real task 2 step
PLAN

    nested_brief="$TEST_ROOT/nested-brief-1.md"
    run "$REPO" "$SCRIPTS/task-brief" "$FIX/plan-nested-fences.md" 1 "$nested_brief"
    if [ "$RC" -eq 0 ] && grep -q "final real step in Task 1" "$nested_brief" \
        && ! grep -q "real task 2 step" "$nested_brief"; then
        pass "task-brief keeps 4-backtick/tilde/indented nested fences intact without splitting early"
    else
        fail "task-brief keeps 4-backtick/tilde/indented nested fences intact without splitting early" \
            "exit: $RC"
    fi

    cp "$FIX/plan-nested-fences.md" "$FIX/nested-tick.md"
    run "$REPO" "$SCRIPTS/task-tick" "$FIX/nested-tick.md" 1
    if [ "$RC" -eq 0 ] \
        && [ "$(grep -c '^- \[x\] real step\|^- \[x\] final real step' "$FIX/nested-tick.md")" -eq 3 ] \
        && [ "$(grep -c '^- \[ \] decoy checkbox' "$FIX/nested-tick.md")" -eq 4 ] \
        && grep -q '^- \[ \] real task 2 step$' "$FIX/nested-tick.md"; then
        pass "task-tick flips only real boxes across 4-backtick, tilde, and indented fences"
    else
        fail "task-tick flips only real boxes across 4-backtick, tilde, and indented fences" \
            "exit: $RC"
    fi

    # ------------------------------------------------------------------
    # Scenario 5a: review-package committed-range mode.
    # ------------------------------------------------------------------
    printf 'c1 change\n' >> "$REPO/app.py"
    git -C "$REPO" add -A
    git -C "$REPO" -c user.name=t -c user.email=t@example.com -c commit.gpgsign=false commit -qm c1
    printf 'c2 change\n' >> "$REPO/service.py"
    git -C "$REPO" add -A
    git -C "$REPO" -c user.name=t -c user.email=t@example.com -c commit.gpgsign=false commit -qm c2
    HEAD_SHA=$(git -C "$REPO" rev-parse HEAD)

    run "$REPO" "$SCRIPTS/review-package"
    [ "$RC" -eq 2 ] && pass "review-package without arguments exits 2" \
        || fail "review-package without arguments exits 2" "exit: $RC, out: $OUT"

    run "$REPO" "$SCRIPTS/review-package" "$FIX/no-such-plan.md" "$C0" HEAD
    [ "$RC" -eq 2 ] && pass "review-package with a missing plan file exits 2" \
        || fail "review-package with a missing plan file exits 2" "exit: $RC, out: $OUT"

    run "$REPO" "$SCRIPTS/review-package" "$FIX/main-plan.md" "$C0" HEAD
    range_pkg=$(printf '%s' "$OUT" | sed -n 's/^wrote \(.*\): [0-9][0-9]* commit(s), [0-9][0-9]* bytes$/\1/p')
    if [ "$RC" -eq 0 ] && [ -s "$range_pkg" ]; then
        pass "committed-range review package is written"
    else
        fail "committed-range review package is written" "exit: $RC, out: $OUT"
    fi
    grep_ok "^## Commits$" "$range_pkg" "committed package lists commits"
    grep_ok "^+c1 change$" "$range_pkg" "committed package diff holds c1 content"
    grep_ok "^+c2 change$" "$range_pkg" "committed package diff holds c2 content"
    grep_ok "^## Files changed$" "$range_pkg" "committed package has a stat summary"
    grep_ok "^diff --git" "$range_pkg" "committed package carries the -U10 diff"

    case "$range_pkg" in
        "$ws_fix/"review-*.diff) pass "committed package defaults into the plan's workspace" ;;
        *) fail "committed package defaults into the plan's workspace" "got: $range_pkg" ;;
    esac

    run "$REPO" "$SCRIPTS/review-package" "$FIX/main-plan.md" HEAD HEAD
    [ "$RC" -eq 3 ] && pass "empty commit range exits 3" \
        || fail "empty commit range exits 3" "exit: $RC, out: $OUT"

    divergent=$(git -C "$REPO" commit-tree 'HEAD^{tree}' -p "$C0" -m divergent)
    run "$REPO" "$SCRIPTS/review-package" "$FIX/main-plan.md" "$divergent" HEAD
    [ "$RC" -eq 3 ] && pass "non-ancestor BASE exits 3" \
        || fail "non-ancestor BASE exits 3" "exit: $RC, out: $OUT"

    run "$REPO" "$SCRIPTS/review-package" "$FIX/main-plan.md" no-such-ref HEAD
    [ "$RC" -eq 2 ] && pass "bad BASE SHA exits 2" \
        || fail "bad BASE SHA exits 2" "exit: $RC, out: $OUT"

    run "$TEST_ROOT" "$SCRIPTS/review-package" -C "$REPO" "$FIX/main-plan.md" "$C0" HEAD \
        "$TEST_ROOT/c-range.diff"
    [ "$RC" -eq 0 ] && grep -q "^## Commits$" "$TEST_ROOT/c-range.diff" \
        && pass "committed-range mode honors -C DIR and an explicit OUTFILE" \
        || fail "committed-range mode honors -C DIR and an explicit OUTFILE" "exit: $RC, out: $OUT"

    # ------------------------------------------------------------------
    # Scenario 4 (Review Focus #1): --uncommitted snapshot hygiene.
    # ------------------------------------------------------------------
    printf 'round1 fix\n' >> "$REPO/app.py"
    printf 'staged line\n' >> "$REPO/lib.py"
    git -C "$REPO" add lib.py
    printf 'new business file\n' > "$REPO/newfile.txt"

    IDX=$(idx_path)
    idx_before=$(sha_of "$IDX")
    head_before=$(git -C "$REPO" rev-parse HEAD)

    run "$REPO" "$SCRIPTS/review-package" --uncommitted "$FIX/main-plan.md" "$head_before"
    SNAP1=$(line_of '^snapshot: \(.*\)$')
    if [ "$RC" -eq 0 ] && printf '%s' "$SNAP1" | grep -qE '^[0-9a-f]{40}$'; then
        pass "first --uncommitted run exits 0 and prints a 40-hex snapshot tree"
    else
        fail "first --uncommitted run exits 0 and prints a 40-hex snapshot tree" "exit: $RC, out: $OUT"
    fi

    pkg1=$(line_of '^wrote \(.*\): [0-9][0-9]* bytes$')
    if [ -n "$pkg1" ] && [ -s "$pkg1" ]; then
        pass "first run writes its review package file"
    else
        fail "first run writes its review package file" "parsed path: $pkg1, out: $OUT"
    fi
    s1_short=$(git -C "$REPO" rev-parse --short "$SNAP1")
    case "$pkg1" in
        "$ws_fix/review-uncommitted-"*"..$s1_short.diff")
            pass "package filename is review-uncommitted-<base7>..<tree7>.diff in the workspace" ;;
        *) fail "package filename is review-uncommitted-<base7>..<tree7>.diff in the workspace" "got: $pkg1" ;;
    esac
    grep_ok "^snapshot: $SNAP1$" "$pkg1" "package header records the snapshot tree"
    grep_ok "^## Worktree status (vs HEAD)$" "$pkg1" "package clarifies worktree status is vs HEAD"
    grep_ok "round1 fix" "$pkg1" "package diff captures the unstaged modification"
    grep_ok "staged line" "$pkg1" "package diff captures the staged modification"
    grep_ok "new business file" "$pkg1" "package diff captures the untracked file in full"
    grep_ok "^?? newfile.txt$" "$pkg1" "package status lists the untracked file"
    grep_no "\.mortise" "$pkg1" "package excludes .mortise/workspace/ from the snapshot"

    # --uncommitted combined with -C DIR: acts on DIR's repo from outside.
    run "$TEST_ROOT" "$SCRIPTS/review-package" -C "$REPO" --uncommitted \
        "$FIX/main-plan.md" "$(git -C "$REPO" rev-parse HEAD)"
    snap_c=$(line_of '^snapshot: \(.*\)$')
    if [ "$RC" -eq 0 ] && printf '%s' "$snap_c" | grep -qE '^[0-9a-f]{40}$'; then
        pass "--uncommitted honors -C DIR"
    else
        fail "--uncommitted honors -C DIR" "exit: $RC, out: $OUT"
    fi

    if [ "$(sha_of "$IDX")" = "$idx_before" ]; then
        pass "real .git/index is byte-identical after the snapshot run"
    else
        fail "real .git/index is byte-identical after the snapshot run"
    fi
    if [ "$(git -C "$REPO" rev-parse HEAD)" = "$head_before" ]; then
        pass "HEAD is unchanged after the snapshot run"
    else
        fail "HEAD is unchanged after the snapshot run"
    fi

    residue=$(find "$REPO" \( -name '.tmp-git-index*' -o -name 'snapshots' \) 2>/dev/null)
    if [ -z "$residue" ]; then
        pass "no .tmp-git-index file or snapshots/ directory is left behind"
    else
        fail "no .tmp-git-index file or snapshots/ directory is left behind" "residue: $residue"
    fi

    # Empty rerun against the same snapshot: nothing new -> exit 3, no file.
    run "$REPO" "$SCRIPTS/review-package" --uncommitted "$FIX/main-plan.md" "$SNAP1"
    s1_dup="$ws_fix/review-uncommitted-$s1_short..$s1_short.diff"
    if [ "$RC" -eq 3 ] && [ ! -e "$s1_dup" ] \
        && [ -z "$(find "$REPO" -name '.tmp-git-index*' 2>/dev/null)" ]; then
        pass "empty rerun against SNAP1 exits 3 without writing a package or temp file"
    else
        fail "empty rerun against SNAP1 exits 3 without writing a package or temp file" "exit: $RC"
    fi

    # Round 2: pure increment against SNAP1.
    printf 'round2 fix\n' >> "$REPO/service.py"
    run "$REPO" "$SCRIPTS/review-package" --uncommitted "$FIX/main-plan.md" "$SNAP1" \
        "$ws_fix/incremental.diff"
    SNAP2=$(line_of '^snapshot: \(.*\)$')
    if [ "$RC" -eq 0 ] && [ -s "$ws_fix/incremental.diff" ]; then
        pass "incremental run against SNAP1 exits 0"
    else
        fail "incremental run against SNAP1 exits 0" "exit: $RC, out: $OUT"
    fi
    grep_ok "round2 fix" "$ws_fix/incremental.diff" "incremental diff holds the round-2 change"
    grep_no "round1 fix" "$ws_fix/incremental.diff" "incremental diff excludes round-1 changes"
    n_hunks=$(grep -c '^diff --git' "$ws_fix/incremental.diff" || true)
    if [ "$n_hunks" -eq 1 ]; then
        pass "incremental diff covers exactly one file (service.py)"
    else
        fail "incremental diff covers exactly one file (service.py)" "diff --git count: $n_hunks"
    fi
    if [ "$(sha_of "$IDX")" = "$idx_before" ]; then
        pass "real .git/index still byte-identical after the incremental run"
    else
        fail "real .git/index still byte-identical after the incremental run"
    fi

    # Empty rerun after round 2: the round-2 snapshot is the new base.
    run "$REPO" "$SCRIPTS/review-package" --uncommitted "$FIX/main-plan.md" "$SNAP2"
    [ "$RC" -eq 3 ] && pass "rerun with the current snapshot as BASE exits 3 (zero new changes)" \
        || fail "rerun with the current snapshot as BASE exits 3 (zero new changes)" "exit: $RC, out: $OUT"

    # Lazy index: no real .git/index at all must still produce a snapshot.
    rm -f "$IDX"
    printf 'round3 fix\n' >> "$REPO/app.py"
    run "$REPO" "$SCRIPTS/review-package" --uncommitted "$FIX/main-plan.md" "$SNAP2"
    SNAP3=$(line_of '^snapshot: \(.*\)$')
    if [ "$RC" -eq 0 ] && printf '%s' "$SNAP3" | grep -qE '^[0-9a-f]{40}$'; then
        pass "snapshot works with the real index deleted (lazy read-tree init)"
    else
        fail "snapshot works with the real index deleted (lazy read-tree init)" "exit: $RC, out: $OUT"
    fi
    if [ ! -f "$IDX" ]; then
        pass "lazy run does not resurrect the real .git/index"
    else
        fail "lazy run does not resurrect the real .git/index"
    fi
    if [ -n "$SNAP3" ] && [ "$SNAP3" != "$SNAP2" ]; then
        pass "lazy snapshot differs from the pre-round-3 snapshot"
    else
        fail "lazy snapshot differs from the pre-round-3 snapshot" "snap2: $SNAP2, snap3: $SNAP3"
    fi

    run "$REPO" "$SCRIPTS/review-package" --uncommitted "$FIX/main-plan.md" bad-ref
    [ "$RC" -eq 2 ] && pass "--uncommitted with a bad BASE_REF exits 2" \
        || fail "--uncommitted with a bad BASE_REF exits 2" "exit: $RC, out: $OUT"

    # ------------------------------------------------------------------
    # Scenario 5b: exec bits stripped — every flow still works via bash.
    # ------------------------------------------------------------------
    NOEXEC="$TEST_ROOT/noexec-scripts"
    mkdir -p "$NOEXEC"
    cp "$SCRIPTS/plan-repo" "$SCRIPTS/plan-workspace" "$SCRIPTS/task-brief" \
        "$SCRIPTS/task-tick" "$SCRIPTS/review-package" "$NOEXEC/"
    chmod a-x "$NOEXEC"/*

    run "$REPO" "$NOEXEC/plan-repo" --with-commit
    [ "$RC" -eq 0 ] && pass "noexec: plan-repo works via bash" \
        || fail "noexec: plan-repo works via bash" "exit: $RC, out: $OUT"

    run "$REPO" "$NOEXEC/plan-workspace" "$FIX/main-plan.md"
    [ "$RC" -eq 0 ] && pass "noexec: plan-workspace works via bash" \
        || fail "noexec: plan-workspace works via bash" "exit: $RC, out: $OUT"

    run "$REPO" "$NOEXEC/task-brief" "$FIX/main-plan.md" 2
    [ "$RC" -eq 0 ] && pass "noexec: task-brief works incl. internal plan-workspace call" \
        || fail "noexec: task-brief works incl. internal plan-workspace call" "exit: $RC, out: $OUT"

    noexec_head=$(git -C "$REPO" rev-parse HEAD)
    run "$REPO" "$NOEXEC/review-package" --uncommitted "$FIX/main-plan.md" "$noexec_head"
    [ "$RC" -eq 0 ] && pass "noexec: review-package --uncommitted works incl. internal calls" \
        || fail "noexec: review-package --uncommitted works incl. internal calls" "exit: $RC, out: $OUT"

    run "$REPO" "$NOEXEC/review-package" "$FIX/main-plan.md" "$C0" HEAD
    [ "$RC" -eq 0 ] && pass "noexec: committed-range mode works" \
        || fail "noexec: committed-range mode works" "exit: $RC, out: $OUT"

    run "$REPO" "$NOEXEC/task-tick" "$FIX/tick-run.md" 2
    if [ "$RC" -eq 0 ] && grep -q '^- \[x\] second step$' "$FIX/tick-run.md"; then
        pass "noexec: task-tick flips its checkbox"
    else
        fail "noexec: task-tick flips its checkbox" "exit: $RC"
    fi

    # ------------------------------------------------------------------
    # Scenario 6: worktree-open — create/attach/collision-suffix/dry-run.
    # Each group gets its own temporary repository so the default location
    # (<parent of the main tree>/<repo-name>-worktrees/<folder>) stays
    # inside TEST_ROOT and cleanup removes everything.
    # ------------------------------------------------------------------

    # ① dry-run resolves and prints the contract without creating anything.
    WTA="$TEST_ROOT/wta/repo"
    mk_wtrepo "$WTA"
    WTA_WTROOT="$(dirname "$(physical_path "$WTA")")/repo-worktrees"
    WTA_BASE=$(git -C "$WTA" rev-parse HEAD)

    run "$WTA" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo --dry-run
    exp="$(printf 'worktree\t%s\nbranch\treq/2026-12-31_demo\nbase\t%s\ndry-run\t1' \
        "$WTA_WTROOT/2026-12-31_demo" "$WTA_BASE")"
    if [ "$RC" -eq 0 ] && [ "$OUT" = "$exp" ] && [ ! -e "$WTA_WTROOT" ]; then
        pass "worktree-open --dry-run prints worktree/branch/base/dry-run and creates nothing"
    else
        fail "worktree-open --dry-run prints worktree/branch/base/dry-run and creates nothing" "exit: $RC, out: $OUT"
    fi

    # ② without --dry-run the worktree really lands at the default location.
    run "$WTA" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo
    exp="$(printf 'worktree\t%s\nbranch\treq/2026-12-31_demo\nbase\t%s' \
        "$WTA_WTROOT/2026-12-31_demo" "$WTA_BASE")"
    if [ "$RC" -eq 0 ] && [ "$OUT" = "$exp" ] \
        && [ -d "$WTA_WTROOT/2026-12-31_demo" ] \
        && git -C "$WTA" worktree list | grep -q "repo-worktrees/2026-12-31_demo" \
        && git -C "$WTA" show-ref --verify -q refs/heads/req/2026-12-31_demo \
        && [ "$(git -C "$WTA_WTROOT/2026-12-31_demo" rev-parse HEAD)" = "$WTA_BASE" ]; then
        pass "worktree-open creates <parent>/<repo>-worktrees/<folder> on req/<folder> at BASE"
    else
        fail "worktree-open creates <parent>/<repo>-worktrees/<folder> on req/<folder> at BASE" "exit: $RC, out: $OUT"
    fi

    # ③ collision suffixes (independent repo): a taken default branch or a
    # taken default directory pushes both defaults to -2, then -3; the old
    # branch and the old directory stay untouched.
    WTB="$TEST_ROOT/wtb/repo"
    mk_wtrepo "$WTB"
    WTB_WTROOT="$(dirname "$(physical_path "$WTB")")/repo-worktrees"
    WTB_BASE=$(git -C "$WTB" rev-parse HEAD)
    git -C "$WTB" branch req/2026-12-31_demo
    run "$WTB" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo
    if [ "$RC" -eq 0 ] && [ -d "$WTB_WTROOT/2026-12-31_demo-2" ] \
        && [ "$(field_of branch)" = "req/2026-12-31_demo-2" ] \
        && git -C "$WTB" show-ref --verify -q refs/heads/req/2026-12-31_demo \
        && [ "$(git -C "$WTB" rev-parse refs/heads/req/2026-12-31_demo)" = "$WTB_BASE" ] \
        && [ ! -e "$WTB_WTROOT/2026-12-31_demo" ]; then
        pass "taken default branch suffixes both defaults to -2, old branch untouched"
    else
        fail "taken default branch suffixes both defaults to -2, old branch untouched" "exit: $RC, out: $OUT"
    fi

    mkdir -p "$WTB_WTROOT/2026-12-31_demo"
    run "$WTB" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo
    if [ "$RC" -eq 0 ] && [ -d "$WTB_WTROOT/2026-12-31_demo-3" ] \
        && [ "$(field_of branch)" = "req/2026-12-31_demo-3" ] \
        && [ ! -e "$WTB_WTROOT/2026-12-31_demo/.git" ]; then
        pass "taken default directory also suffixes (-3); the plain directory stays untouched"
    else
        fail "taken default directory also suffixes (-3); the plain directory stays untouched" "exit: $RC, out: $OUT"
    fi

    # ④ explicit --path/--branch attach exactly to an existing branch and
    # print ahead/behind (rev-list --left-right --count base...branch:
    # first column -> behind, second -> ahead).
    WTC="$TEST_ROOT/wtc/repo"
    mk_wtrepo "$WTC"
    WTC_BASE=$(git -C "$WTC" rev-parse HEAD)
    git -C "$WTC" branch req/2026-12-31_attach
    WTC_TIP=$(git -C "$WTC" commit-tree 'HEAD^{tree}' -p "$WTC_BASE" -m on-branch)
    git -C "$WTC" update-ref refs/heads/req/2026-12-31_attach "$WTC_TIP"
    WTC_WT="$TEST_ROOT/wtc/explicit-wt"
    run "$WTC" "$WT_SCRIPTS/worktree-open" 2026-12-31_attach \
        --path "$WTC_WT" --branch req/2026-12-31_attach
    if [ "$RC" -eq 0 ] && [ -d "$WTC_WT" ] \
        && [ "$(field_of worktree)" = "$(physical_path "$WTC_WT")" ] \
        && [ "$(field_of branch)" = "req/2026-12-31_attach" ] \
        && [ "$(field_of base)" = "$WTC_BASE" ] \
        && [ "$(field_of ahead)" = "1" ] && [ "$(field_of behind)" = "0" ] \
        && [ "$(git -C "$WTC_WT" rev-parse HEAD)" = "$WTC_TIP" ]; then
        pass "explicit --path/--branch attaches the existing branch and prints ahead=1 behind=0"
    else
        fail "explicit --path/--branch attaches the existing branch and prints ahead=1 behind=0" "exit: $RC, out: $OUT"
    fi

    # ⑤ explicit path inside the repository, or naming the main working
    # tree itself, cannot form a valid request (exit 2; nothing created).
    WTD="$TEST_ROOT/wtd/repo"
    mk_wtrepo "$WTD"
    run "$WTD" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo --path "$WTD/sub/inner"
    if [ "$RC" -eq 2 ] && [ ! -e "$WTD/sub" ]; then
        pass "--path inside the repository exits 2 and creates nothing"
    else
        fail "--path inside the repository exits 2 and creates nothing" "exit: $RC, out: $OUT"
    fi

    run "$WTD" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo --path "$WTD"
    if [ "$RC" -eq 2 ] && printf '%s' "$OUT" | grep -q '等同选 1'; then
        pass "--path naming the main working tree exits 2 with the 等同选 1 hint"
    else
        fail "--path naming the main working tree exits 2 with the 等同选 1 hint" "exit: $RC, out: $OUT"
    fi

    # Regression (fix round 1/5): a symlinked invocation path must not
    # bypass the inside-repository guard. cd through a symlink to the repo,
    # then ask for a missing subdirectory spelled via that link: the raw
    # logical path must never reach the guard's string comparison.
    WTL_REAL="$TEST_ROOT/wtl/real-repo"
    mk_wtrepo "$WTL_REAL"
    ln -s "$WTL_REAL" "$TEST_ROOT/wtl/link"
    run "$TEST_ROOT/wtl/link" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo --path sub/inner
    if [ "$RC" -eq 2 ] && [ ! -e "$WTL_REAL/sub" ]; then
        pass "symlinked invocation path cannot bypass the inside-repository --path guard"
    else
        fail "symlinked invocation path cannot bypass the inside-repository --path guard" "exit: $RC, out: $OUT"
    fi

    # ⑥ existing explicit path that is not a worktree of this repository
    # (plain directory, foreign repo) is a git-fact rejection (exit 3).
    WTE="$TEST_ROOT/wte/repo"
    mk_wtrepo "$WTE"
    mkdir -p "$TEST_ROOT/wte/plain"
    printf 'keep\n' > "$TEST_ROOT/wte/plain/marker.txt"
    run "$WTE" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo --path "$TEST_ROOT/wte/plain"
    if [ "$RC" -eq 3 ] && [ "$(cat "$TEST_ROOT/wte/plain/marker.txt")" = "keep" ] \
        && [ ! -e "$TEST_ROOT/wte/plain/.git" ]; then
        pass "existing plain directory as --path exits 3 and stays untouched"
    else
        fail "existing plain directory as --path exits 3 and stays untouched" "exit: $RC, out: $OUT"
    fi

    WTE_OTHER="$TEST_ROOT/wte/other"
    mk_wtrepo "$WTE_OTHER"
    WTE_OTHER_HEAD=$(git -C "$WTE_OTHER" rev-parse HEAD)
    run "$WTE" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo --path "$WTE_OTHER"
    if [ "$RC" -eq 3 ] && [ "$(git -C "$WTE_OTHER" rev-parse HEAD)" = "$WTE_OTHER_HEAD" ]; then
        pass "existing foreign repository as --path exits 3 and stays untouched"
    else
        fail "existing foreign repository as --path exits 3 and stays untouched" "exit: $RC, out: $OUT"
    fi

    # ⑦ reuse must agree with an explicit --branch; reuse without --branch
    # re-attaches and reports the checked-out branch with ahead/behind.
    WTF="$TEST_ROOT/wtf/repo"
    mk_wtrepo "$WTF"
    run "$WTF" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo
    WTF_WT="$TEST_ROOT/wtf/repo-worktrees/2026-12-31_demo"
    WTF_BASE=$(git -C "$WTF" rev-parse HEAD)
    n_wt_before=$(git -C "$WTF" worktree list | wc -l)

    run "$WTF" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo --path "$WTF_WT" --branch req/other
    if [ "$RC" -eq 3 ] \
        && [ "$(git -C "$WTF_WT" rev-parse HEAD)" = "$WTF_BASE" ] \
        && [ "$(git -C "$WTF" worktree list | wc -l)" = "$n_wt_before" ]; then
        pass "reuse with a conflicting --branch exits 3 and leaves the worktree untouched"
    else
        fail "reuse with a conflicting --branch exits 3 and leaves the worktree untouched" "exit: $RC, out: $OUT"
    fi

    run "$WTF" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo --path "$WTF_WT"
    if [ "$RC" -eq 0 ] \
        && [ "$(field_of worktree)" = "$(physical_path "$WTF_WT")" ] \
        && [ "$(field_of branch)" = "req/2026-12-31_demo" ] \
        && [ "$(field_of ahead)" = "0" ] && [ "$(field_of behind)" = "0" ] \
        && [ "$(git -C "$WTF" worktree list | wc -l)" = "$n_wt_before" ]; then
        pass "reuse without --branch reports the checked-out branch with ahead/behind 0/0"
    else
        fail "reuse without --branch reports the checked-out branch with ahead/behind 0/0" "exit: $RC, out: $OUT"
    fi

    # ⑧ malformed requests exit 2 before touching anything.
    WTG="$TEST_ROOT/wtg/repo"
    mk_wtrepo "$WTG"
    WTG_WTROOT="$TEST_ROOT/wtg/repo-worktrees"

    run "$WTG" "$WT_SCRIPTS/worktree-open" nodate
    [ "$RC" -eq 2 ] && pass "folder name without a date segment exits 2" \
        || fail "folder name without a date segment exits 2" "exit: $RC, out: $OUT"

    run "$WTG" "$WT_SCRIPTS/worktree-open" "2026-12-31_a b"
    [ "$RC" -eq 2 ] && pass "folder name with whitespace exits 2" \
        || fail "folder name with whitespace exits 2" "exit: $RC, out: $OUT"

    run "$WTG" "$WT_SCRIPTS/worktree-open" "2026-12-31_a/b"
    [ "$RC" -eq 2 ] && pass "folder name with a slash exits 2" \
        || fail "folder name with a slash exits 2" "exit: $RC, out: $OUT"

    run "$WTG" "$WT_SCRIPTS/worktree-open" "2026-13-40_bad"
    [ "$RC" -eq 2 ] && pass "folder name with a non-calendar date exits 2" \
        || fail "folder name with a non-calendar date exits 2" "exit: $RC, out: $OUT"

    run "$WTG" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo --branch 'bad..name'
    [ "$RC" -eq 2 ] && pass "invalid --branch name exits 2" \
        || fail "invalid --branch name exits 2" "exit: $RC, out: $OUT"

    run "$WTG" "$WT_SCRIPTS/worktree-open"
    [ "$RC" -eq 2 ] && pass "missing folder name exits 2" \
        || fail "missing folder name exits 2" "exit: $RC, out: $OUT"

    run "$WTG" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo --nope
    [ "$RC" -eq 2 ] && pass "unknown option exits 2" \
        || fail "unknown option exits 2" "exit: $RC, out: $OUT"

    run "$TEST_ROOT" "$WT_SCRIPTS/worktree-open" -C "$TEST_ROOT/no-such-dir" 2026-12-31_demo
    [ "$RC" -eq 2 ] && pass "-C with a missing directory exits 2" \
        || fail "-C with a missing directory exits 2" "exit: $RC, out: $OUT"

    run "$TEST_ROOT/plain" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo
    [ "$RC" -eq 2 ] && pass "run outside any git repository exits 2" \
        || fail "run outside any git repository exits 2" "exit: $RC, out: $OUT"

    # Git facts reject with exit 3 and git's raw output on stderr.
    # LC_ALL=C pins git's message language so the raw-output assertion is
    # deterministic across machines.
    LC_ALL=C run "$WTG" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo --base no-such-ref
    if [ "$RC" -eq 3 ] && [ ! -e "$WTG_WTROOT" ] \
        && printf '%s' "$OUT" | grep -q 'fatal'; then
        pass "unresolvable --base exits 3 with git's raw output and creates nothing"
    else
        fail "unresolvable --base exits 3 with git's raw output and creates nothing" "exit: $RC, out: $OUT"
    fi

    WTG_EMPTY="$TEST_ROOT/wtg/empty"
    git init -q -b main "$WTG_EMPTY"
    run "$WTG_EMPTY" "$WT_SCRIPTS/worktree-open" 2026-12-31_demo
    [ "$RC" -eq 3 ] && pass "empty repository (no commit) exits 3" \
        || fail "empty repository (no commit) exits 3" "exit: $RC, out: $OUT"

    git -C "$WTG" checkout -q -b req/2026-12-31_live
    LC_ALL=C run "$WTG" "$WT_SCRIPTS/worktree-open" 2026-12-31_live \
        --path "$TEST_ROOT/wtg/elsewhere" --branch req/2026-12-31_live
    if [ "$RC" -eq 3 ] && [ ! -e "$TEST_ROOT/wtg/elsewhere" ] \
        && printf '%s' "$OUT" | grep -q 'fatal'; then
        pass "branch already checked out elsewhere exits 3 with git's raw output, creates nothing"
    else
        fail "branch already checked out elsewhere exits 3 with git's raw output, creates nothing" "exit: $RC, out: $OUT"
    fi

    # ------------------------------------------------------------------
    # Scenario 7: worktree-close — close/delete-branch/--force/kept/detached.
    # Every worktree under test is built with worktree-open, the same way
    # the script's real callers do; each group gets its own temporary
    # repository so cleanup removes everything.
    # ------------------------------------------------------------------

    # ① normal close: the branch is committed and merged back into main,
    # so --delete-branch removes both the worktree directory and the
    # branch; stdout is exactly the fixed two contract lines.
    WTC_A="$TEST_ROOT/wtclose-a/repo"
    mk_wtrepo "$WTC_A"
    run "$WTC_A" "$WT_SCRIPTS/worktree-open" 2026-12-31_close
    WTC_A_WT="$(physical_path "$TEST_ROOT/wtclose-a/repo-worktrees/2026-12-31_close")"
    git -C "$WTC_A_WT" -c user.name=t -c user.email=t@example.com -c commit.gpgsign=false commit --allow-empty -qm wt-commit
    git -C "$WTC_A" merge -q --ff-only req/2026-12-31_close
    run "$WTC_A" "$WT_SCRIPTS/worktree-close" -C "$WTC_A" "$WTC_A_WT" --delete-branch
    exp="$(printf 'closed\t%s\nbranch-deleted\treq/2026-12-31_close' "$WTC_A_WT")"
    if [ "$RC" -eq 0 ] && [ "$OUT" = "$exp" ] \
        && [ ! -e "$WTC_A_WT" ] \
        && ! git -C "$WTC_A" show-ref --verify -q refs/heads/req/2026-12-31_close; then
        pass "worktree-close --delete-branch removes the merged worktree and branch, prints the two contract lines"
    else
        fail "worktree-close --delete-branch removes the merged worktree and branch, prints the two contract lines" "exit: $RC, out: $OUT"
    fi

    # ② a dirty worktree without --force is a git-fact rejection (exit 3);
    # the directory and its registration stay in place, nothing removed.
    WTC_B="$TEST_ROOT/wtclose-b/repo"
    mk_wtrepo "$WTC_B"
    run "$WTC_B" "$WT_SCRIPTS/worktree-open" 2026-12-31_dirty
    WTC_B_WT="$(physical_path "$TEST_ROOT/wtclose-b/repo-worktrees/2026-12-31_dirty")"
    printf 'dirty change\n' > "$WTC_B_WT/dirty.txt"
    run "$WTC_B" "$WT_SCRIPTS/worktree-close" -C "$WTC_B" "$WTC_B_WT"
    if [ "$RC" -eq 3 ] && [ -d "$WTC_B_WT" ] \
        && git -C "$WTC_B" worktree list | grep -q "2026-12-31_dirty" \
        && ! printf '%s' "$OUT" | grep -q '^closed'; then
        pass "dirty worktree without --force exits 3 and stays in place"
    else
        fail "dirty worktree without --force exits 3 and stays in place" "exit: $RC, out: $OUT"
    fi

    # ③ --force removes the dirty worktree; without --delete-branch the
    # branch survives and is reported as branch-kept.
    run "$WTC_B" "$WT_SCRIPTS/worktree-close" -C "$WTC_B" "$WTC_B_WT" --force
    if [ "$RC" -eq 0 ] && [ ! -e "$WTC_B_WT" ] \
        && ! git -C "$WTC_B" worktree list | grep -q "2026-12-31_dirty" \
        && git -C "$WTC_B" show-ref --verify -q refs/heads/req/2026-12-31_dirty \
        && [ "$(field_of branch-kept)" = "req/2026-12-31_dirty" ]; then
        pass "--force removes the dirty worktree, keeps the branch, reports branch-kept"
    else
        fail "--force removes the dirty worktree, keeps the branch, reports branch-kept" "exit: $RC, out: $OUT"
    fi

    # ④ --delete-branch against a branch with commits main does not have:
    # the worktree is still removed, the branch is kept (exit 3) and git's
    # own refusal is pasted (LC_ALL=C pins the message language).
    WTC_C="$TEST_ROOT/wtclose-c/repo"
    mk_wtrepo "$WTC_C"
    run "$WTC_C" "$WT_SCRIPTS/worktree-open" 2026-12-31_unmerged
    WTC_C_WT="$(physical_path "$TEST_ROOT/wtclose-c/repo-worktrees/2026-12-31_unmerged")"
    git -C "$WTC_C_WT" -c user.name=t -c user.email=t@example.com -c commit.gpgsign=false commit --allow-empty -qm ahead-of-main
    LC_ALL=C run "$WTC_C" "$WT_SCRIPTS/worktree-close" -C "$WTC_C" "$WTC_C_WT" --delete-branch
    if [ "$RC" -eq 3 ] && [ ! -e "$WTC_C_WT" ] \
        && git -C "$WTC_C" show-ref --verify -q refs/heads/req/2026-12-31_unmerged \
        && [ "$(field_of branch-kept)" = "req/2026-12-31_unmerged" ] \
        && printf '%s' "$OUT" | grep -q 'not fully merged'; then
        pass "unmerged branch with --delete-branch exits 3, keeps the branch, pastes git's raw output"
    else
        fail "unmerged branch with --delete-branch exits 3, keeps the branch, pastes git's raw output" "exit: $RC, out: $OUT"
    fi

    # ⑤ --delete-branch --force discards the unmerged branch via -D; the
    # commit ahead of main is what makes plain -d refuse, so a successful
    # deletion here proves the forced deletion path ran.
    WTC_D="$TEST_ROOT/wtclose-d/repo"
    mk_wtrepo "$WTC_D"
    run "$WTC_D" "$WT_SCRIPTS/worktree-open" 2026-12-31_force
    WTC_D_WT="$(physical_path "$TEST_ROOT/wtclose-d/repo-worktrees/2026-12-31_force")"
    git -C "$WTC_D_WT" -c user.name=t -c user.email=t@example.com -c commit.gpgsign=false commit --allow-empty -qm unmerged-work
    run "$WTC_D" "$WT_SCRIPTS/worktree-close" -C "$WTC_D" "$WTC_D_WT" --delete-branch --force
    if [ "$RC" -eq 0 ] && [ ! -e "$WTC_D_WT" ] \
        && ! git -C "$WTC_D" show-ref --verify -q refs/heads/req/2026-12-31_force \
        && [ "$(field_of branch-deleted)" = "req/2026-12-31_force" ]; then
        pass "--force --delete-branch discards an unmerged branch (git branch -D)"
    else
        fail "--force --delete-branch discards an unmerged branch (git branch -D)" "exit: $RC, out: $OUT"
    fi

    # ⑥ a detached-HEAD worktree closes cleanly: branch-none, exit 0, and
    # the branch the worktree was opened on survives untouched.
    WTC_E="$TEST_ROOT/wtclose-e/repo"
    mk_wtrepo "$WTC_E"
    run "$WTC_E" "$WT_SCRIPTS/worktree-open" 2026-12-31_detach
    WTC_E_WT="$(physical_path "$TEST_ROOT/wtclose-e/repo-worktrees/2026-12-31_detach")"
    git -C "$WTC_E_WT" checkout -q --detach
    run "$WTC_E" "$WT_SCRIPTS/worktree-close" -C "$WTC_E" "$WTC_E_WT"
    exp="$(printf 'closed\t%s\nbranch-none\t-' "$WTC_E_WT")"
    if [ "$RC" -eq 0 ] && [ "$OUT" = "$exp" ] && [ ! -e "$WTC_E_WT" ] \
        && git -C "$WTC_E" show-ref --verify -q refs/heads/req/2026-12-31_detach; then
        pass "detached-HEAD worktree closes with branch-none, exit 0, branch untouched"
    else
        fail "detached-HEAD worktree closes with branch-none, exit 0, branch untouched" "exit: $RC, out: $OUT"
    fi

    # ⑦ targets that cannot form a valid request (exit 2): a plain
    # directory, the main working tree itself, a foreign repository —
    # none of them may be touched. Malformed requests exit 2 as well.
    WTC_F="$TEST_ROOT/wtclose-f/repo"
    mk_wtrepo "$WTC_F"
    mkdir -p "$TEST_ROOT/wtclose-f/plain"
    printf 'keep\n' > "$TEST_ROOT/wtclose-f/plain/marker.txt"
    WTC_F_OTHER="$TEST_ROOT/wtclose-f/other"
    mk_wtrepo "$WTC_F_OTHER"

    run "$WTC_F" "$WT_SCRIPTS/worktree-close" -C "$WTC_F" "$TEST_ROOT/wtclose-f/plain"
    if [ "$RC" -eq 2 ] && [ "$(cat "$TEST_ROOT/wtclose-f/plain/marker.txt")" = "keep" ] \
        && [ ! -e "$TEST_ROOT/wtclose-f/plain/.git" ]; then
        pass "a plain directory is not a worktree of this repository: exit 2, untouched"
    else
        fail "a plain directory is not a worktree of this repository: exit 2, untouched" "exit: $RC, out: $OUT"
    fi

    run "$WTC_F" "$WT_SCRIPTS/worktree-close" -C "$WTC_F" "$WTC_F"
    [ "$RC" -eq 2 ] && pass "closing the main working tree exits 2" \
        || fail "closing the main working tree exits 2" "exit: $RC, out: $OUT"

    run "$WTC_F" "$WT_SCRIPTS/worktree-close" -C "$WTC_F" "$WTC_F_OTHER"
    if [ "$RC" -eq 2 ] && [ -d "$WTC_F_OTHER" ] \
        && [ "$(git -C "$WTC_F_OTHER" worktree list | wc -l)" -eq 1 ]; then
        pass "a foreign repository path exits 2 and stays untouched"
    else
        fail "a foreign repository path exits 2 and stays untouched" "exit: $RC, out: $OUT"
    fi

    run "$WTC_F" "$WT_SCRIPTS/worktree-close"
    [ "$RC" -eq 2 ] && pass "missing WORKTREE argument exits 2" \
        || fail "missing WORKTREE argument exits 2" "exit: $RC, out: $OUT"

    run "$WTC_F" "$WT_SCRIPTS/worktree-close" "$WTC_F" --nope
    [ "$RC" -eq 2 ] && pass "unknown option exits 2" \
        || fail "unknown option exits 2" "exit: $RC, out: $OUT"

    run "$TEST_ROOT" "$WT_SCRIPTS/worktree-close" -C "$TEST_ROOT/no-such-dir" "$WTC_F"
    [ "$RC" -eq 2 ] && pass "worktree-close -C with a missing directory exits 2" \
        || fail "worktree-close -C with a missing directory exits 2" "exit: $RC, out: $OUT"

    run "$TEST_ROOT/plain" "$WT_SCRIPTS/worktree-close" "$WTC_F"
    [ "$RC" -eq 2 ] && pass "worktree-close run outside any git repository exits 2" \
        || fail "worktree-close run outside any git repository exits 2" "exit: $RC, out: $OUT"

    echo ""
    if [ "$FAILURES" -ne 0 ]; then
        echo "FAILED: $FAILURES assertion(s)."
        exit 1
    fi
    echo "PASS"
}

main "$@"

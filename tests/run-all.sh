#!/usr/bin/env bash
# Mortise 一键验证入口：
#   [1/3] scripts/build.py --check   声明式构建零漂移校验
#   [2/3] Python 测试套件            单测 + 集成测试（unittest discover）
#   [3/3] 编排脚本 Bash 套件         test_orchestration_scripts.sh
# 任何一步失败立即以非零退出码终止；全绿打印汇总并以 0 退出。
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# 测试卫生：绝不把 __pycache__/*.pyc 留在 mortise/ 树里。
export PYTHONDONTWRITEBYTECODE=1

echo "=== [1/3] 声明式构建零漂移校验：scripts/build.py --check ==="
python3 "$ROOT/scripts/build.py" --check

echo ""
echo "=== [2/3] Python 测试套件（单测 + 集成测试） ==="
python3 -m unittest discover -s "$ROOT/tests" -p "test_*.py" -v

echo ""
echo "=== [3/3] 编排脚本 Bash 套件：test_orchestration_scripts.sh ==="
bash "$ROOT/tests/test_orchestration_scripts.sh"

echo ""
echo "ALL GREEN: build --check 零漂移，Python 与 Bash 全部套件通过，退出码 0。"

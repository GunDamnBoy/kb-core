#!/bin/bash
# launchd 在每月 28–31 日 08:30 觸發；只有月底那天（明天是 1 號）才跑。手動測試加 --force。
if [ "$1" != "--force" ] && [ "$(date -v+1d +%d)" != "01" ]; then exit 0; fi
PY="$HOME/.venvs/kb/bin/python"
cd "$HOME/kb-core/ai-credit" || exit 1
echo "== $(date '+%F %T') 資料管線開始"
./run_all.sh; R=$?
if [ "$R" -eq 1 ]; then echo "run_all.sh 失敗"; exit 1; fi
"$PY" charts.py || { echo "charts.py 失敗"; exit 1; }
"$PY" status.py > /dev/null || { echo "status.py 失敗"; exit 1; }
echo "== $(date '+%F %T') 完成（run_all 退出碼 ${R}）"

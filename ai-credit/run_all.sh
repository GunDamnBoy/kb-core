#!/bin/bash
# AI 融資排擠追蹤：抓資料 → 算指標 → 合併燈號。
# 退出碼：0 全部成功；2 有來源下載失敗但用舊檔算完；1 中途失敗。
PY="$HOME/.venvs/kb/bin/python"
LOG="$HOME/ai-credit-data/logs"
mkdir -p "$LOG"
cd "$HOME/kb-core/ai-credit" || exit 1

"$PY" fetch.py; F=$?
if [ "$F" -eq 1 ]; then echo "有來源下載失敗且沒有舊檔，停止"; exit 1; fi

for s in jcic.py signals_jcic.py cbc.py five_banks.py; do
  if ! "$PY" "$s" > "$LOG/${s%.py}.log" 2>&1; then
    echo "$s 失敗，詳見 $LOG/${s%.py}.log"; exit 1
  fi
done
"$PY" combine.py > "$LOG/combine.log" 2>&1 || { echo "combine.py 失敗，詳見 $LOG/combine.log"; exit 1; }
tail -n 8 "$LOG/combine.log"
exit "$F"

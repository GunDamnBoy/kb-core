#!/bin/bash
# launchd 監看 out/narrative；有新判讀稿就用它產出 PDF。
F=$(ls -t "$HOME"/ai-credit-data/out/narrative/*.md 2>/dev/null | head -1)
[ -z "$F" ] && exit 0
DAY=$(basename "$F" .md)
echo "== $(date '+%F %T') 判讀稿 $DAY"
cd "$HOME/kb-core/ai-credit" && "$HOME/.venvs/kb/bin/python" report.py "$DAY"

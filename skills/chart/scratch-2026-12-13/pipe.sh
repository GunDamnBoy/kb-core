set -e
cd ~/kb-core/skills/chart/scratch-2026-12-13
for i in 1 2 3 4 5; do python3 c$i.py >/dev/null; done
python3 asm.py
W=~/outbox/chart/_work/2026-12-13.json
CHART_REPO=~/chart-of-the-day python3 ~/kb-core/scripts/chart/build_series.py 2026-12-13 --doc $W | tail -2
CHART_REPO=~/chart-of-the-day python3 ~/kb-core/scripts/chart/render_day.py 2026-12-13 --doc $W | tail -6
python3 ~/kb-core/tools/chart_verify.py ~/chart-of-the-day 2026-12-13 --doc $W

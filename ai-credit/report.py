"""月報 PDF：status.json＋判讀稿＋圖表 → HTML → Chrome 無頭模式轉 PDF。

讀 out/status.json、out/charts/<燈號月>/*.png、out/narrative/<產出日>.md（排程撰寫的判讀稿）
寫 out/reports/AI融資排擠月報_<產出日>.html 與 .pdf
退出碼：0 成功；3 判讀稿不存在（仍產出 PDF，內文標示待撰寫）；1 轉檔失敗。
用法：python report.py [產出日 YYYY-MM-DD]
"""
import html
import json
import subprocess
import sys
from pathlib import Path

import markdown

OUT = Path.home() / "ai-credit-data/out"
st = json.loads((OUT / "status.json").read_text(encoding="utf-8"))
day = sys.argv[1] if len(sys.argv) > 1 else st["產出日"]
lm = st["燈號月"]
LIGHT = {"綠": "#2E9E6B", "黃": "#E8B730", "橙": "#E0782F", "紅": "#C8362F", "深紅": "#7E1F1A", "灰": "#9AA6B2"}
NAME = {"C1": "資金集中", "C2": "其他企業受排擠", "C3": "銀行資金趨緊"}

nar_path = OUT / "narrative" / f"{day}.md"
missing = not nar_path.exists()
nar = "<p class='todo'>本期判讀稿尚未撰寫。</p>" if missing else markdown.markdown(
    nar_path.read_text(encoding="utf-8"), extensions=["tables"])

cards = "".join(
    f"<div class='card {'on' if v['成立'] else ''}'><div class='cid'>{c}</div><div class='cname'>{NAME[c]}</div>"
    f"<div class='cval'>{'成立' if v['成立'] else '未成立'}</div><div class='cn'>{v['亮燈數']} / 3 項亮燈</div></div>"
    for c, v in st["條件"].items())
rows = "".join(
    f"<tr class='{'lit' if x['亮燈'] else ''}'><td>{x['id']}</td><td>{html.escape(x['名稱'])}</td>"
    f"<td class='num'>{x['值']:,} {x['單位']}</td><td>{html.escape(x['門檻'])}</td>"
    f"<td class='dot'>{'●' if x['亮燈'] else '·'}</td><td>{x['資料期別']}{'＊' if x['晚於燈號月'] else ''}</td></tr>"
    for x in st["指標"])
strip = "".join(f"<span style='background:{LIGHT[v]}' title='{k} {v}'>{k[5:]}</span>" for k, v in st["燈號近 12 月"].items())
charts = sorted((OUT / "charts" / lm).glob("*.png"))
figs = "".join(f"<figure><img src='{p.as_uri()}'></figure>" for p in charts)
light = st["正式燈號"]

doc = f"""<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 14mm 14mm 14mm 14mm; }}
body {{ font-family: "PingFang TC", "Noto Sans CJK TC", sans-serif; color: #172F45; font-size: 10pt; line-height: 1.6; }}
header {{ display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2.5px solid #126CB3; padding-bottom: 6px; }}
h1 {{ font-size: 18pt; margin: 0; letter-spacing: .5px; }}
.meta {{ font-size: 8.5pt; color: #4A5D70; text-align: right; }}
.top {{ display: flex; gap: 10px; margin: 12px 0 10px; }}
.badge {{ flex: 0 0 150px; border-radius: 10px; color: #fff; padding: 10px 12px; background: {LIGHT[light]}; }}
.badge .l {{ font-size: 24pt; font-weight: 700; line-height: 1.1; }}
.badge .s {{ font-size: 8.5pt; opacity: .95; }}
.card {{ flex: 1; border: 1px solid #D6DEE6; border-radius: 10px; padding: 8px 10px; }}
.card.on {{ border-color: #172F45; background: #F2F5F8; }}
.cid {{ font-size: 8pt; color: #8696A4; }} .cname {{ font-weight: 700; }}
.cval {{ font-size: 13pt; font-weight: 700; }} .card.on .cval {{ color: #C8362F; }} .cn {{ font-size: 8pt; color: #4A5D70; }}
.strip {{ display: flex; gap: 2px; margin: 2px 0 10px; }}
.strip span {{ flex: 1; color: #fff; font-size: 7pt; text-align: center; border-radius: 3px; padding: 1px 0; }}
.nar h2 {{ font-size: 11.5pt; margin: 10px 0 2px; border-left: 4px solid #126CB3; padding-left: 6px; }}
.nar p, .nar li {{ margin: 2px 0; }} .todo {{ color: #C8362F; font-weight: 700; }}
table {{ width: 100%; border-collapse: collapse; font-size: 8.5pt; margin-top: 8px; }}
th {{ background: #172F45; color: #fff; font-weight: 600; padding: 4px 5px; text-align: left; }}
td {{ border-bottom: 1px solid #E7EDF2; padding: 3px 5px; }} td.num {{ text-align: right; white-space: nowrap; }}
td.dot {{ text-align: center; font-size: 11pt; }} tr.lit td {{ background: #FFF4E0; }} tr.lit td.dot {{ color: #C8362F; }}
.note {{ font-size: 7.5pt; color: #8696A4; margin-top: 6px; }}
figure {{ margin: 0 0 8px; page-break-inside: avoid; text-align: center; }} figure img {{ max-width: 100%; max-height: 128mm; }}
.charts {{ page-break-before: always; }}
</style></head><body>
<header><h1>AI 融資排擠追蹤　月報</h1><div class="meta">燈號資料截至 {lm}<br>產出日 {day}</div></header>
<div class="top"><div class="badge"><div class="s">正式燈號</div><div class="l">{light}燈</div>
<div class="s">連續 {st['連續月數']} 個月{'｜原始燈號 ' + st['原始燈號'] + '，待確認' if st['待確認'] else ''}</div></div>{cards}</div>
<div class="strip">{strip}</div>
<div class="nar">{nar}</div>
<table><tr><th>代號</th><th>指標</th><th>最新值</th><th>亮燈門檻</th><th>亮燈</th><th>資料期別</th></tr>{rows}</table>
<div class="note">＊ 資料期別晚於燈號月，屬先行讀數，不計入本期燈號。門檻以各指標自身歷史計算，只用當月以前的資料。
燈號規則：C1 單獨成立為黃；C1＋C3 為橙；C1＋C2 為紅；三者皆成立為深紅；C2 成立而 C1 未成立為灰。原始燈號連續 2 個月相同才換燈。
電子業僅為 AI 相關活動的代理，不等於純 AI。資料來源：聯徵中心、中央銀行。</div>
<div class="charts">{figs}</div>
</body></html>"""

rep = OUT / "reports"
rep.mkdir(parents=True, exist_ok=True)
h = rep / f"AI融資排擠月報_{day}.html"
pdf = h.with_suffix(".pdf")
h.write_text(doc, encoding="utf-8")
chrome = next((c for c in ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome"]
               if Path(c).exists()), None)
if chrome is None:
    print("找不到 Chrome，只產出 HTML：", h); sys.exit(1)
r = subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    f"--user-data-dir={OUT / '.chrome-pdf'}",  # 獨立設定檔，不干擾正在用的 Chrome
                    f"--print-to-pdf={pdf}", h.as_uri()], capture_output=True, text=True, timeout=120)
if r.returncode != 0 or not pdf.exists():
    print("轉 PDF 失敗：", r.stderr[-500:]); sys.exit(1)
print("寫入", pdf, f"（{pdf.stat().st_size // 1024} KB）", "；判讀稿：", "缺" if missing else nar_path.name)
sys.exit(3 if missing else 0)

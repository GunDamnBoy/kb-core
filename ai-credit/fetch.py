"""下載全部原始資料到 ~/ai-credit-data/raw/。

先下載到暫存檔，大小合理才覆蓋舊檔；失敗就保留舊檔，並記在 raw/fetch_log.json。
退出碼：0 全部成功；2 有來源失敗但舊檔還在；1 有來源失敗且沒有舊檔。
"""
import json
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

RAW = Path.home() / "ai-credit-data/raw"
CBC = "https://www.cbc.gov.tw"
OPEN = CBC + "/public/data/OpenData/%E7%B6%93%E7%A0%94%E8%99%95"  # 經研處
JCIC_API = "https://www.jcic.org.tw/openapi/api"
JCIC_CSV = "https://www.jcic.org.tw/main_ch/fileRename/fileRename.aspx?"

SOURCES = [  # (存檔路徑, 網址, 最小位元組)
    ("jcic/New_Corporate_Loan.json", f"{JCIC_API}/New_Corporate_Loan", 10_000),
    ("jcic/New_Corporate_Loan_Industry.json", f"{JCIC_API}/New_Corporate_Loan_Industry", 100_000),
    ("jcic/New_Corporate_Loan_Scale.json", f"{JCIC_API}/New_Corporate_Loan_Scale", 50_000),
    ("jcic/csv_1-49.csv", JCIC_CSV + "dWlkPTIxMyZmaWQ9OTU3JmtpZD00", 30_000),
    ("jcic/csv_1-50.csv", JCIC_CSV + "dWlkPTIxMyZmaWQ9OTU5JmtpZD00", 10_000),
    ("jcic/csv_1-51.csv", JCIC_CSV + "dWlkPTIxMyZmaWQ9OTYxJmtpZD00", 2_000),
    ("cbc/EG41M01.csv", f"{OPEN}/EG41M01.csv", 30_000),
    ("cbc/EG28D01.csv", f"{OPEN}/EG28D01.csv", 1_000),
    ("cbc/EF72M01.csv", f"{OPEN}/EF72M01.csv", 30_000),
]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=60).read()


def five_banks_url():
    """在央行新聞稿列表（每頁 20 則）往後找，取最新一則五大銀行新聞稿的 xlsx 附件。"""
    for page in range(1, 6):
        html = get(f"{CBC}/tw/lp-302-1-{page}-20.html").decode("utf-8", "ignore")
        hits = re.findall(r'href="([^"]*cp-302-\d+-[0-9a-f]+-1\.html)"[^>]*>([^<]*五大銀行[^<]*)', html)
        if hits:
            page_url, title = hits[0]
            page_url = page_url if page_url.startswith("http") else CBC + page_url
            html = get(page_url).decode("utf-8", "ignore")
            dl = re.findall(r'href="([^"]*dl-\d+-[0-9a-f]+\.html)"[^>]*>([^<]*)', html)
            xs = [u for u, t in dl if "xls" in t.lower() or "附表" in t]
            if xs:
                u = xs[0]
                return (u if u.startswith("http") else CBC + u), title.strip()
            raise RuntimeError(f"找到新聞稿但沒有 xlsx 附件：{page_url}")
    raise RuntimeError("新聞稿列表前 5 頁沒有五大銀行新聞稿")


log, worst = {"run_at": datetime.now().isoformat(timespec="seconds"), "sources": {}}, 0
try:
    u, title = five_banks_url()
    SOURCES.append(("cbc/five_banks.xlsx", u, 20_000))
    log["five_banks_release"] = title
except Exception as e:  # 找不到附件：保留舊檔
    log["sources"]["cbc/five_banks.xlsx"] = {"ok": False, "error": f"找附件失敗：{e}"}
    worst = max(worst, 2 if (RAW / "cbc/five_banks.xlsx").exists() else 1)

for rel, url, min_bytes in SOURCES:
    dst = RAW / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        data = get(url)
        if len(data) < min_bytes:
            raise RuntimeError(f"只有 {len(data)} bytes，低於 {min_bytes}")
        tmp = dst.with_suffix(dst.suffix + ".tmp")
        tmp.write_bytes(data)
        tmp.replace(dst)
        log["sources"][rel] = {"ok": True, "bytes": len(data)}
    except Exception as e:
        log["sources"][rel] = {"ok": False, "error": str(e), "kept_old": dst.exists()}
        worst = max(worst, 2 if dst.exists() else 1)

(RAW / "fetch_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
ok = sum(v["ok"] for v in log["sources"].values())
print(f"下載 {ok}/{len(log['sources'])} 成功；五大行附表：{log.get('five_banks_release', '未找到')}")
for k, v in log["sources"].items():
    if not v["ok"]:
        print("  失敗", k, v["error"], "（保留舊檔）" if v.get("kept_old") else "（沒有舊檔）")
sys.exit(worst)

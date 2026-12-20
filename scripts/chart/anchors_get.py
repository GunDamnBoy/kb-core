"""取 anchors.json 的指定幾格，去掉說明文字（*_source、*_note 等），精簡輸出。

用法：
  python3 anchors_get.py --list            列出所有頂層鍵與大小
  python3 anchors_get.py lengths kinds     只印這兩格
  python3 anchors_get.py freshness --full  連說明文字一起印（真的需要時才用）
"""
import json, os, re, sys
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "chart", "anchors.json")
PROSE = re.compile(r"(source|note|why|_doc|comment|reason|history|lesson)$")

def lean(o):
    if isinstance(o, dict):
        return {k: lean(v) for k, v in o.items() if not PROSE.search(k)}
    if isinstance(o, list):
        return [lean(x) for x in o]
    return o

a = json.load(open(A))
args = sys.argv[1:]
full = "--full" in args
keys = [x for x in args if not x.startswith("--")]
if "--list" in args or not keys:
    for k, v in a.items():
        print(f"{k:28} {len(json.dumps(lean(v), ensure_ascii=False, separators=(',',':'))):>6} 字元")
    sys.exit(0)
for k in keys:
    if k not in a:
        print(f"# {k}：沒有這一格"); continue
    v = a[k] if full else lean(a[k])
    print(f"# {k}")
    print(json.dumps(v, ensure_ascii=False, separators=(",", ":")))

"""把圖縮成預覽再看，省下看圖的 token。

用法：python3 preview.py --out <輸出資料夾> <png> [<png> …] [--width 1000]
輸出資料夾必填，要放在資料 repo 外面（例如 outbox 的 _work/_preview），免得預覽圖跟著發布。用 Read 讀預覽檔，不要讀原圖。
原圖 1720×980 約 2,200 token；1000 寬約 750 token。要查標籤重疊這類細節時，才讀原圖。
"""
import os, sys
from PIL import Image
args = sys.argv[1:]
w = 1000
if "--width" in args:
    i = args.index("--width"); w = int(args[i + 1]); del args[i:i + 2]
if "--out" not in args:
    sys.exit("要給 --out <輸出資料夾>（放在資料 repo 外面）")
i = args.index("--out"); d = args[i + 1]; del args[i:i + 2]
os.makedirs(d, exist_ok=True)
for p in args:
    im = Image.open(p)
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    out = os.path.join(d, os.path.basename(p))
    im.convert("RGB").save(out)
    print(out, im.size)

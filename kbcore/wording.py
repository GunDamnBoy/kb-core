"""讀者看得到的文字裡，有沒有混進我們自己的代號。

2026-12-31 全站檢核：顯影內文寫「（卡 28）」、星圖快照寫「chgPct 對 12-30 收盤計」、
合流內文寫「score 100」。讀者沒有卡號表，也沒有欄位說明，這些字等於沒寫。

只找代號，不管文筆。三套系統共用一份樣式，避免各寫各的然後各漏各的。
"""
import re

PATTERNS = (
    # 「（卡 28）」和「卡 58 記美光…」都算；顯示卡 7 倍、輝達卡 7.86 倍、信用卡 3 張不算
    ("卡號", re.compile(r"(?<![示用達圖片聲金網提成關顯])卡\s?\d{1,3}(?![.\d]|\s?(?:倍|張|%|款|元|萬|億))")),
    ("檔名", re.compile(r"(?<![\w./-])[\w/-]+\.(?:json|py|md|csv)\b")),
    ("欄位名", re.compile(r"(?<![\w/@.-])(?:chgPct|asof|zone|score|state|[a-z]+_[a-z_]+[a-z])(?![\w/@-])")),
)


def reader_words(pairs):
    """pairs 是 (位置, 文字)。回傳「位置：代號」的清單；<code> 包住的與網址不算。"""
    out = []
    for where, text in pairs:
        t = re.sub(r"<code>.*?</code>|https?://\S+", "", str(text or ""))
        for kind, rx in PATTERNS:
            out += [f"{where} 有{kind}「{m.group(0).strip('（(，、；）) ')}」" for m in rx.finditer(t)]
    return out


def brief(hits, n=8):
    return "；".join(hits[:n]) + (f"；另有 {len(hits) - n} 處" if len(hits) > n else "")

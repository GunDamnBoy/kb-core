"""看門狗的檢查——跑在 Mac 上，看的是「哨兵還活著嗎」。

## 為什麼這一組非得在 GitHub 外面跑

GitHub 官方文件：public repo「no repository activity has occurred in 60 days」
時排程 workflow 會被自動停用，而且**沒有官方 opt-out**。

於是有一個共模失效：管線停了 → repo 沒有新 commit → 60 天後 GitHub 把哨兵也
關掉 → 從此連叫都不會叫。**看守者跟被看守的東西綁在同一個開關上，而且正好在
事情已經出問題的時候一起死。**

再開第二個 workflow 互看沒用——同一個開關會把兩個一起關掉。Mac 有效，是因為它
**不在 GitHub 那個開關的管轄範圍內**，而且 launchd 每天都會醒。

於是互看：**Actions 看資料新不新，Mac 看 Actions 還活著沒有。**

## 剩下的洞（明文，不假裝沒有）

Mac 關機 ＋ Actions 停掉 —— 沒有任何東西會發現。不接外部服務就解不掉。
接 healthchecks.io 那類 dead man's switch 可以補，代價是多一個帳號跟一個 secret。

payload 形狀：{"now": ISO8601, "heartbeat": {...}|None}
"""
import datetime as dt
from pathlib import Path

from kbcore.check import Check, fail, ok, register, skipped, warn
from kbcore.env import OPTIONAL_BY_LABEL, REQUIRED_BINARIES

# **上限是節奏的函數，不是一個數字（2026-08-31 訂正）。**
# 原本寫死 30 小時。那是日頻那三套的尺：哨兵每天跑，30 = 24 × 1.25，
# 跟 `sentinel.updated_fresh` 用的是同一個倍數。
#
# 但 broker-research 是**週頻**的，它的哨兵 cron 是「每週二」——
# 正常運作時 heartbeat 的年齡就會走到 168 小時以上，於是這條**每一輪都 FAIL**。
# 一條永遠紅的檢查，跟沒有這條檢查是同一件事，而且更糟：
# 2026-08-25 到 08-31 之間它一直喊「看守者自己死了」，
# 而那八天站台真的停在舊的一期 —— **該被看見的那件事，被一條固定響的警報蓋掉了。**
#
# 倍數沿用 1.25，讓日頻的行為完全不變（24 × 1.25 = 30，fixture 照樣觸發）。
HEARTBEAT_AGE_MULT = 1.25
FALLBACK_CADENCE_H = 24


def _max_heartbeat_age(p):
    return (p.get("cadence_hours") or FALLBACK_CADENCE_H) * HEARTBEAT_AGE_MULT


def _sentinel_alive(p):
    hb = p.get("heartbeat")
    if hb is None:
        return fail("讀不到哨兵的 heartbeat —— 它可能從沒跑過、被 GitHub 停用了、"
                    "或 repo 沒同步。**「沒有壞消息」不等於「沒事」**")
    age = (dt.datetime.fromisoformat(p["now"])
           - dt.datetime.fromisoformat(hb["at"])).total_seconds() / 3600
    cap = _max_heartbeat_age(p)
    if age > cap:
        return fail(f"哨兵最後一次執行是 {hb['at']}，已經 {age:.0f} 小時 "
                    f"（上限 {cap:.0f}）—— 看守者自己死了")
    return ok()


register(Check(
    id="watch.sentinel_alive",
    covers="哨兵在 cadence_hours × 1.25 小時內執行過（日頻 30、週頻 210）",
    blind_to=[
        "哨兵有跑但每次都在同一個地方壞掉、只是壞得很準時",
        "heartbeat 是舊的但被別的東西重新 commit 了一次（時間戳來自 commit 而非執行）",
        "Mac 自己關機時，這條檢查連跑都沒跑——它看不見自己的缺席",
        "**payload 沒帶 `cadence_hours` 時退回日頻的 24**，於是週頻那一套"
        "會被日頻的尺量 —— 這條看不出上限是算出來的還是退回來的",
    ],
    run=_sentinel_alive,
    fixture={"now": "2026-08-19T01:00:00+00:00",
             "heartbeat": {"at": "2026-08-17T18:00:00+00:00"}},
    near_miss={"now": "2026-08-19T01:00:00+00:00",
               "heartbeat": {"at": "2026-08-17T20:00:00+00:00"}},
    suite="watch",
))


def _sentinel_verdict(p):
    """哨兵活著但一直在叫，也是一種要被看見的狀態。

    主要通報管道是 GitHub issue；這條是本機的第二個出口，用在 issue 沒被看到
    的時候。它刻意只回 WARN——重複通報同一件事應該比原本那件事更小聲。
    """
    hb = p.get("heartbeat")
    if hb is None:
        return ok()
    code = hb.get("exit")
    if code:
        return warn(f"哨兵上一次執行回 exit {code}：{hb.get('summary', '（無摘要）')}")
    return ok()


register(Check(
    id="watch.sentinel_verdict",
    covers="哨兵上一次執行的判定是綠的",
    blind_to=[
        "哨兵判綠，但它自己的檢查有盲區（盲區是遞迴的）",
    ],
    run=_sentinel_verdict,
    fixture={"now": "2026-08-19T01:00:00+00:00",
             "heartbeat": {"at": "2026-08-19T00:00:00+00:00", "exit": 10,
                           "summary": "資料停在三天前"}},
    no_boundary="退出碼是 0 或非 0，離散的；門檻的部分在 sentinel_alive 那條",
    suite="watch",
))


def _no_code_drift(p):
    """線上跑的程式，跟版控裡的程式，是不是同一份。

    2026-08-19 實測撞到：第 4 片的 `publish.py` 是直接 cp 到 Mac 上跑的，驗完就去
    裝 launchd，**從沒 commit 進 kb-core**。線上版本與版控版本不同將近一小時，
    而且沒有任何東西會發現——git 不會主動說話，程式也跑得好好的。

    **為什麼非得由 Mac 這一側看**：Actions 的哨兵跑在全新的 checkout 上，它看到的
    永遠是 HEAD，**結構上看不見本機的漂移**。看守者要在被看守的東西外面，但也得
    看得到它。

    這條檢查的對象是**它自己所在的 repo**——程式問「我是不是版控裡的那個我」。
    """
    drift = p.get("drift")
    if drift is None:
        return skipped("拿不到 git 狀態（不在 repo 裡，或 git 不可用）")
    if drift:
        return fail(f"{len(drift)} 個檔案跟 HEAD 不一致：" + "、".join(drift[:5]) +
                    " —— 線上跑的不是版控裡的那一份")
    return ok()


register(Check(
    id="watch.no_code_drift",
    covers="本機的程式檔案與 git HEAD 一致",
    blind_to=[
        "本機是乾淨的但 HEAD 落後 origin（沒推或沒拉，這條看不到）",
        "程式一致但跑它的 venv 裡套件版本變了",
        "plist 指向的是另一份 checkout，這條驗的是自己所在的那份",
    ],
    run=_no_code_drift,
    fixture={"drift": ["tools/publish.py"]},
    no_boundary="一致或不一致，沒有中間狀態",
    suite="watch",
))


def _external_binaries(p):
    """排程跑得到的外部指令 —— 對**每一支 plist 實際宣告的 PATH** 解析。

    「在終端機測得到」與「排程跑得到」是兩件事，而它們的差別只有在半夜才會顯現。
    更細一層：「我以為排程看得到什麼」與「plist 實際寫了什麼」也是兩件事，
    所以這裡讀 plist，不讀常數。
    """
    env = p.get("env")
    if env is None:
        return skipped("payload 沒有 env 區塊")
    plists = env.get("plists") or {}
    if not plists:
        return skipped("找不到任何 com.kenny.* 的 plist —— 無法判定，"
                       "這不是「沒問題」")

    # **只對 kb-core 自己管的排程下判決（2026-12-21）。** 這條原本掃 `~/Library/LaunchAgents`
    # 裡所有 `com.kenny.*`，於是 morningbriefpush／reviewpilot／socialsaver／ws.*／aicredit.*
    # 這些**不在 kb-core 版控裡**的排程，讓每一套的哨兵每 12 小時紅一次 ——
    # 跟 `sentinel_alive` 修掉的是同一種固定響的警報。判準：`kb-core/launchd/` 底下有那支 plist。
    # 讀不到那個目錄就退回全部都查（舊行為），不要因為看不到就放行。
    managed = p.get("managed_labels")
    if managed is None:
        ld = Path(__file__).resolve().parent.parent / "launchd"
        managed = {f.stem for f in ld.glob("com.kenny.*.plist")} if ld.is_dir() else None
    others = []
    if managed is not None:
        others = sorted(l for l in plists if l not in managed)
        plists = {l: v for l, v in plists.items() if l in managed}

    bad = []
    for label, info in sorted(plists.items()):
        if info.get("error"):
            bad.append(f"{label} 讀不開（{info['error']}）")
        elif not info.get("declared"):
            bad.append(f"{label} 的 EnvironmentVariables 沒有宣告 PATH "
                       f"—— 它會拿到 launchd 的預設值")
        elif info.get("requires") is None:
            bad.append(f"{label} 不在 REQUIRED_BY_LABEL 裡 —— "
                       "不知道它需要什麼就不算檢查過")
        else:
            miss = [n for n, v in (info["found"] or {}).items() if v is None]
            if miss:
                bad.append(f"{label} 的 PATH（{info['path']}）找不到 "
                           + "、".join(miss))
    if bad:
        return fail("；".join(bad))

    # 選配缺席是**降級**，要看得見但不擋。
    degraded = [f"{label} 缺 {n}（{OPTIONAL_BY_LABEL[label][n].split('。')[0]}）"
                for label, info in sorted(plists.items())
                for n, v in (info.get("optional") or {}).items() if v is None]
    if degraded:
        return warn("；".join(degraded))
    tail = f"（另有 {len(others)} 支不在 kb-core/launchd/ 的 plist 不檢查）" if others else ""
    return ok(f"{len(plists)} 支 plist 各自需要的指令都解析得到" + tail)


register(Check(
    id="watch.external_binaries",
    covers="REQUIRED_BINARIES 全部能在 launchd 的 PATH 裡解析到",
    blind_to=[
        "指令存在但版本不對或壞掉",
        "plist 的 EnvironmentVariables 實際寫的 PATH 與這裡宣告的不一致",
        "程式用的是別的外部指令而沒有登記進 REQUIRED_BY_LABEL",
        "plist 存在但沒被 launchctl 載入 —— 這條看檔案不看 launchctl",
        "**不在 `kb-core/launchd/` 的 `com.kenny.*` 排程**（2026-12-21 起只數不查）—— "
        "那些排程缺 PATH 或缺指令，這條不會出聲",
    ],
    run=_external_binaries,
    fixture={"managed_labels": {"com.kenny.x"},
             "env": {"plists": {"com.kenny.x": {
        "path": "/nowhere", "declared": True, "found": {"ffmpeg": None}}}}},
    no_boundary="找得到或找不到，沒有中間狀態",
    suite="watch",
))

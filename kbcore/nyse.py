"""美股休市日 —— **規則推算，不靠外部套件、不連外。**（2026-12-26 加）

起因：Tiingo 在 2026-12-25（聖誕節休市）替美股個股與 ETF 補了一列，收盤與 12-24 相同。
取數層照單全收，`scan_moves` 於是把它當成一個交易日。用法在 `scripts/chart/fetch.py`。

**不能用「收盤沒變」當判準**：平常交易日也會剛好平盤（XBI 2026-12-24 與前一日同價）。

**推不出來的**：臨時休市（2018-12-05、2025-01-09 兩次國葬日、颶風、恐攻）。
那種日子 `is_closed()` 回 False —— 來源若替它補列，這裡擋不到。
半日盤（感恩節隔天、聖誕夜）有真的收盤，不算休市。
規則涵蓋 2015 年以後；更早的年份沒有對過資料。
"""
from __future__ import annotations

import datetime as dt
from functools import lru_cache


def _easter(y: int) -> dt.date:
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    g = (b - (b + 8) // 25 + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    q = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * q) // 451
    n = h + q - 7 * m + 114
    return dt.date(y, n // 31, n % 31 + 1)


def _nth(y: int, m: int, weekday: int, n: int) -> dt.date:
    first = dt.date(y, m, 1)
    return first + dt.timedelta((weekday - first.weekday()) % 7 + 7 * (n - 1))


def _observed(d: dt.date) -> dt.date:
    """週六提前到週五、週日延後到週一。"""
    return d + dt.timedelta({5: -1, 6: 1}.get(d.weekday(), 0))


@lru_cache(maxsize=None)
def holidays(y: int) -> frozenset:
    may31 = dt.date(y, 5, 31)
    out = {
        _nth(y, 1, 0, 3),                               # 馬丁路德金恩日
        _nth(y, 2, 0, 3),                               # 總統日
        _easter(y) - dt.timedelta(2),                   # 耶穌受難日
        may31 - dt.timedelta(may31.weekday()),          # 陣亡將士紀念日
        _observed(dt.date(y, 7, 4)),                    # 獨立紀念日
        _nth(y, 9, 0, 1),                               # 勞動節
        _nth(y, 11, 3, 4),                              # 感恩節
        _observed(dt.date(y, 12, 25)),                  # 聖誕節
    }
    new_year = dt.date(y, 1, 1)
    if new_year.weekday() != 5:                         # 元旦落在週六時，前一個週五照常開市
        out.add(_observed(new_year))
    if y >= 2022:                                       # 六月節 2022 年起休市
        out.add(_observed(dt.date(y, 6, 19)))
    return frozenset(out)


def is_closed(day: str) -> bool:
    """`YYYY-MM-DD` 這一天美股是不是整天休市（週末或表定假日）。"""
    d = dt.date.fromisoformat(day[:10])
    return d.weekday() >= 5 or d in holidays(d.year)

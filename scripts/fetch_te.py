#!/usr/bin/env python3
"""Trading Economics pages for items with no other scripted source (commodities, three currencies, policy rates).

Every page carries a one-sentence description such as
  "Aluminum fell to 2,748.75 USD/T on December 11, 2026, down 0.48% from the previous day. Over the past month,
   Aluminum's price has fallen 8.95%, ..."          (commodities and currencies)
  "The benchmark interest rate in Brazil was last recorded at 13.75 percent."   (policy rates; no date on the page)
The parser accepts only text in these shapes and a date within 3 days of the data date; anything else is left
carried from the previous brief and listed under gaps. Weekly changes are not on these pages and are left null.
"""
import datetime as dt
import html
import re

TE = "https://tradingeconomics.com"
CTRY = "Trading Economics (benchmark market, CFD)"
PAGES = {  # symbol: (path, kind, source name); kind c = price page, r = policy rate, y = bond yield
    "BZ=F": ("/commodity/brent-crude-oil", "c", "ICE Futures Europe (via Trading Economics)"),
    "CL=F": ("/commodity/crude-oil", "c", "CME Group, NYMEX (via Trading Economics)"),
    "NG=F": ("/commodity/natural-gas", "c", "CME Group, NYMEX (via Trading Economics)"),
    "TTF=F": ("/commodity/eu-natural-gas", "c", "ICE Endex (via Trading Economics)"),
    "HG=F": ("/commodity/copper", "c", "CME Group, COMEX (via Trading Economics)"),
    "GC=F": ("/commodity/gold", "c", "CME Group, COMEX (via Trading Economics)"),
    "SI=F": ("/commodity/silver", "c", "CME Group, COMEX (via Trading Economics)"),
    "^TNX": ("/united-states/government-bond-yield", "y", "US Department of the Treasury (via Trading Economics)"),
    "ALI=F": ("/commodity/aluminum", "c", CTRY), "NICKEL": ("/commodity/nickel", "c", CTRY),
    "IRONORE": ("/commodity/iron-ore", "c", CTRY), "LITHIUM": ("/commodity/lithium", "c", CTRY),
    "COBALT": ("/commodity/cobalt", "c", CTRY), "RICE": ("/commodity/rice", "c", CTRY),
    "PALM": ("/commodity/palm-oil", "c", CTRY), "UREA": ("/commodity/urea", "c", CTRY),
    "ZW=F": ("/commodity/wheat", "c", CTRY), "MTF=F": ("/commodity/coal", "c", CTRY),
    "U3O8": ("/commodity/uranium", "c", CTRY), "BDI": ("/commodity/baltic", "c", CTRY),
    "EUA": ("/commodity/carbon", "c", CTRY),
    "USDCLP": ("/chile/currency", "c", "Trading Economics (currency quote)"),
    "USDNGN": ("/nigeria/currency", "c", "Trading Economics (currency quote)"),
    "USDSAR": ("/saudi-arabia/currency", "c", "Trading Economics (currency quote)"),
    "FED": ("/united-states/interest-rate", "r", "Federal Reserve (via Trading Economics)"),
    "SELIC": ("/brazil/interest-rate", "r", "Banco Central do Brasil (via Trading Economics)"),
    "BANXICO": ("/mexico/interest-rate", "r", "Banco de Mexico (via Trading Economics)"),
    "ECB": ("/euro-area/interest-rate", "r", "European Central Bank (via Trading Economics)"),
    "CBRT": ("/turkey/interest-rate", "r", "Central Bank of the Republic of Turkey (via Trading Economics)"),
    "SARB": ("/south-africa/interest-rate", "r", "South African Reserve Bank (via Trading Economics)"),
    "RBI": ("/india/interest-rate", "r", "Reserve Bank of India (via Trading Economics)"),
    "BOJ": ("/japan/interest-rate", "r", "Bank of Japan (via Trading Economics)"),
    "BOK": ("/south-korea/interest-rate", "r", "Bank of Korea (via Trading Economics)"),
    "LPR": ("/china/interest-rate", "r", "People's Bank of China (via Trading Economics)"),
    "BI": ("/indonesia/interest-rate", "r", "Bank Indonesia (via Trading Economics)"),
    "BSP": ("/philippines/interest-rate", "r", "Bangko Sentral ng Pilipinas (via Trading Economics)"),
    "BOT": ("/thailand/interest-rate", "r", "Bank of Thailand (via Trading Economics)"),
    "RBA": ("/australia/interest-rate", "r", "Reserve Bank of Australia (via Trading Economics)"),
}

PRICE = re.compile(r"\b(?:rose|fell|traded|gained|dropped|climbed|declined|increased|decreased|edged \w+)\b[^.]{0,40}?"
                   r"\b(?:to|at)\s+([\d,]+(?:\.\d+)?)\s*([A-Za-z/.]*(?: Points)?)\s+on\s+([A-Z][a-z]+ \d{1,2}, \d{4})"
                   r"(?:,\s+(up|down)\s+([\d.]+)%)?")
MONTH = re.compile(r"Over the past month,[^%]*?\b(fallen|risen|weakened|strengthened|remained flat|gained|lost|declined|"
                   r"increased|decreased)\b\s*([\d.]+)?")
YIELD = re.compile(r"\b(?:to|at)\s+([\d.]+)%\s+on\s+([A-Z][a-z]+ \d{1,2}, \d{4}),\s+marking a ([\d.]+) percentage points?"
                   r" (increase|decrease)")
YMONTH = re.compile(r"Over the past month, the yield has (fallen|risen) by ([\d.]+) points")
RATE = re.compile(r"last recorded at ([\d.]+) percent")
NEG = {"fallen", "strengthened", "lost", "declined", "decreased"}


def next_bday(d):
    d += dt.timedelta(days=1)
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def prev_bday(d):
    d -= dt.timedelta(days=1)
    while d.weekday() >= 5:
        d -= dt.timedelta(days=1)
    return d


def meta(page):
    m = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', page, re.I) or \
        re.search(r'<meta[^>]+content="([^"]*)"[^>]+name="description"', page, re.I)
    return html.unescape(m.group(1)) if m else ""


def parse_commodity(text, data_date):
    m = PRICE.search(text)
    if not m:
        raise ValueError("description not in the expected shape: " + text[:90])
    last = float(m.group(1).replace(",", ""))
    day = dt.datetime.strptime(m.group(3), "%B %d, %Y").date()
    d1 = 0.0 if not m.group(4) else (1 if m.group(4) == "up" else -1) * float(m.group(5))
    if day == next_bday(data_date):
        # A morning run sees the next session's quote. Its "from the previous day" change gives the earlier close back.
        return {"last": round(last / (1 + d1 / 100), 4), "chg_1d": None, "chg_1w": None, "chg_1m": None,
                "as_of": data_date.isoformat(), "derived": True}
    if not 0 <= (data_date - day).days <= 3:
        raise ValueError(f"page is dated {day}, not within 3 days of {data_date} or the next session")
    mm = MONTH.search(text)
    if not mm:
        d1m = None
    elif mm.group(1) == "remained flat":
        d1m = 0.0
    else:
        d1m = (-1 if mm.group(1) in NEG else 1) * float(mm.group(2))
    return {"last": last, "chg_1d": d1, "chg_1w": None, "chg_1m": d1m, "as_of": day.isoformat()}


def parse_yield(text, data_date):
    m = YIELD.search(text)
    if not m:
        raise ValueError("description not in the expected shape")
    day = dt.datetime.strptime(m.group(2), "%B %d, %Y").date()
    step = (1 if m.group(4) == "increase" else -1) * float(m.group(3))
    if day == next_bday(data_date):
        return {"last": round(float(m.group(1)) - step, 4), "chg_1d": None, "chg_1w": None, "chg_1m": None,
                "as_of": data_date.isoformat(), "derived": True}
    if not 0 <= (data_date - day).days <= 3:
        raise ValueError(f"page is dated {day}, not within 3 days of {data_date} or the next session")
    mm = YMONTH.search(text)
    return {"last": float(m.group(1)), "chg_1d": (1 if m.group(4) == "increase" else -1) * float(m.group(3)),
            "chg_1w": None, "chg_1m": None if not mm else (-1 if mm.group(1) == "fallen" else 1) * float(mm.group(2)),
            "as_of": day.isoformat()}


def collect(symbols, fetch, data_date, prev_items, base_of):
    """Return {symbol: result}. `base_of(sym, target_date)` gives an earlier recorded level (or None)."""
    out = {}
    for sym in symbols:
        path, kind, src = PAGES[sym]
        try:
            text = meta(fetch.get(TE + path).text)
            if kind in ("c", "y"):
                r = (parse_commodity if kind == "c" else parse_yield)(text, data_date)
                prev = (prev_items.get(sym) or {}).get("last")
                if prev and not (1 / 3 < r["last"] / prev < 3):
                    raise ValueError(f"{r['last']} is far from the last recorded {prev}; unit or page changed?")
                if r.pop("derived", False):
                    ch = (lambda a, b: None if not b else round((a / b - 1) * 100, 2)) if kind == "c" else \
                         (lambda a, b: None if b is None else round(a - b, 3))
                    r["chg_1d"] = ch(r["last"], base_of(sym, prev_bday(data_date)))
                    r["chg_1w"] = ch(r["last"], base_of(sym, data_date - dt.timedelta(days=7)))
                    r["note"] = "Close of the data date worked out from the next session's quote and its stated change."
            else:
                m = RATE.search(text)
                if not m:
                    raise ValueError("no 'last recorded at' sentence")
                rate = float(m.group(1))
                old = prev_items.get(sym) or {}
                changed = old.get("last") is not None and abs(rate - old["last"]) > 1e-9
                as_of = data_date.isoformat() if (changed or not old.get("as_of")) else old["as_of"]
                diff = lambda b: None if b is None else round(rate - b, 3)  # noqa: E731
                r = {"last": rate, "as_of": as_of, "changed": changed,
                     "chg_1d": diff(old.get("last")) if changed else 0.0,
                     "chg_1w": diff(base_of(sym, data_date - dt.timedelta(days=7))),
                     "chg_1m": diff(base_of(sym, data_date - dt.timedelta(days=31)))}
            out[sym] = {"status": "ok", "src": src, **r}
        except Exception as e:  # noqa: BLE001  one bad page never stops the run
            out[sym] = {"status": "error", "reason": f"Trading Economics: {str(e)[:90]}"}
    return out

#!/usr/bin/env python3
"""Read-only: show how Trading Economics describes each item that still has no scripted source.
Writes data/shadow/te_formats.json (meta description, headline sentence, dates found) so a parser can be written
against what the pages really say. Changes no live data."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import fetch_prices as fp  # noqa: E402

TE = "https://tradingeconomics.com"
PAGES = {
    "BZ=F": "/commodity/brent-crude-oil", "CL=F": "/commodity/crude-oil", "NG=F": "/commodity/natural-gas",
    "TTF=F": "/commodity/eu-natural-gas", "HG=F": "/commodity/copper", "GC=F": "/commodity/gold",
    "SI=F": "/commodity/silver", "^VIX": "/vix:ind", "^TNX": "/united-states/government-bond-yield",
    "^RUT": "/rut:ind",
}
_OLD = {
    "ALI=F": "/commodity/aluminum", "NICKEL": "/commodity/nickel", "IRONORE": "/commodity/iron-ore",
    "LITHIUM": "/commodity/lithium", "COBALT": "/commodity/cobalt", "RICE": "/commodity/rice",
    "PALM": "/commodity/palm-oil", "UREA": "/commodity/urea", "ZW=F": "/commodity/wheat",
    "MTF=F": "/commodity/coal", "U3O8": "/commodity/uranium", "BDI": "/commodity/baltic",
    "EUA": "/commodity/carbon", "NDPR": "/commodity/neodymium", "JKM": "/commodity/lng",
    "FED": "/united-states/interest-rate", "SELIC": "/brazil/interest-rate", "BANXICO": "/mexico/interest-rate",
    "ECB": "/euro-area/interest-rate", "CBRT": "/turkey/interest-rate", "SARB": "/south-africa/interest-rate",
    "RBI": "/india/interest-rate", "BOJ": "/japan/interest-rate", "BOK": "/south-korea/interest-rate",
    "LPR": "/china/interest-rate", "BI": "/indonesia/interest-rate", "BSP": "/philippines/interest-rate",
    "BOT": "/thailand/interest-rate", "RBA": "/australia/interest-rate",
    "USDCLP": "/chile/currency", "USDNGN": "/nigeria/currency", "USDSAR": "/saudi-arabia/currency",
}


def main():
    fetch = fp.Fetcher()
    out = {}
    for sym, path in PAGES.items():
        try:
            html = fetch.get(TE + path).text
            meta = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', html, re.I) or \
                re.search(r'<meta[^>]+content="([^"]*)"[^>]+name="description"', html, re.I)
            text = re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", html))
            text = re.sub(r"\s+", " ", text)
            sent = re.findall(r"[^.]*\b(?:rose|fell|increased|decreased|traded|trades|was last recorded|held|kept|"
                              r"cut|raised|unchanged|reached)\b[^.]*\.", text)[:4]
            out[sym] = {"url": TE + path, "meta": meta.group(1) if meta else None, "sentences": [s.strip() for s in sent],
                        "len": len(html)}
        except Exception as e:  # noqa: BLE001
            out[sym] = {"url": TE + path, "error": str(e)[:150]}
        print(sym, "ok" if "error" not in out[sym] else out[sym]["error"], flush=True)
    p = Path("data/shadow/te_formats.json")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

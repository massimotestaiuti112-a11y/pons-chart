"""Writes stocks.json with live prices + candles for every stock in positions.json (Yahoo Finance)."""
import json, time, urllib.request

def get(sym, interval, rng):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval={interval}&range={rng}&includePrePost=true"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    r = json.load(urllib.request.urlopen(req, timeout=20))["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    bars = []
    for i, t in enumerate(r.get("timestamp") or []):
        o, h, l, c, v = (q[k][i] for k in ("open", "high", "low", "close", "volume"))
        if None in (o, h, l, c):
            continue
        bars.append([t, round(o, 4), round(h, 4), round(l, 4), round(c, 4), v or 0])
    return r["meta"], bars

def group(bars, size):
    out = {}
    for t, o, h, l, c, v in bars:
        k = t - t % size
        if k not in out:
            out[k] = [k, o, h, l, c, v]
        else:
            b = out[k]; b[2] = max(b[2], h); b[3] = min(b[3], l); b[4] = c; b[5] += v
    return list(out.values())

pos = json.load(open("positions.json"))
syms = sorted({p["symbol"] for k in ("positions", "paper") for p in pos.get(k, []) if p.get("type") == "stock"})
out = {"updated": int(time.time()), "stocks": {}}
for s in syms:
    try:
        meta, m1 = get(s, "1m", "1d")
        _, m15 = get(s, "15m", "5d")
        _, h1 = get(s, "60m", "1mo")
        _, d1 = get(s, "1d", "1y")
        last = m1[-1][4] if m1 else meta.get("regularMarketPrice")
        out["stocks"][s] = {
            "price": last,
            "prevClose": meta.get("chartPreviousClose") or meta.get("previousClose"),
            "time": m1[-1][0] if m1 else meta.get("regularMarketTime"),
            "candles": {"900": m15, "3600": h1, "21600": group(h1, 21600), "86400": d1},
        }
    except Exception as e:
        print("failed", s, e)
json.dump(out, open("stocks.json", "w"), separators=(",", ":"))
print({s: v["price"] for s, v in out["stocks"].items()})

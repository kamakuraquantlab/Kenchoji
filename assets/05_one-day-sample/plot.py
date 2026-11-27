"""Figures for assets/05_one-day-sample/draft.md (GMO:BTC_JPY and BINANCE:BTC_USDT, 2026-06-14 JST).

Komachi resolves every file (komachi.bronze.file); pandas reads it and
matplotlib draws it. Komachi has no plotting, so this script is the only
code outside Komachi.

    python plot.py --root DATA_ROOT [--out output]
"""
import argparse
from pathlib import Path

import komachi.bronze
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

GMO, BINANCE = "GMO:BTC_JPY", "BINANCE:BTC_USDT"
DAY = "2026-06-14"
WINDOW = ("12:40", "12:50")  # JST, used by the zoomed figures
BIN_S = 10                   # trade-volume bar width, seconds
BLUE, ORANGE, GREEN, RED = "#257de0", "#f47230", "#2a9d5c", "#c0392b"
HHMM = mdates.DateFormatter("%H:%M", tz="Asia/Tokyo")


def at(hhmm):  # JST clock on DAY as a UTC epoch second
    return pd.Timestamp(f"{DAY} {hhmm}", tz="Asia/Tokyo").timestamp()


def jst(seconds):
    return pd.DatetimeIndex(pd.to_datetime(np.asarray(seconds), unit="s", utc=True)).tz_convert("Asia/Tokyo")


def book(market, root):
    q = pd.read_parquet(komachi.bronze.file(market, "OrderBook", DAY, root),
                        columns=["ts", "bid0_price", "ask0_price"])
    ok = np.isfinite(q.bid0_price) & np.isfinite(q.ask0_price) & (q.bid0_price > 0) & (q.ask0_price >= q.bid0_price)
    return q[ok].sort_values("ts", kind="stable").rename(columns={"bid0_price": "bid", "ask0_price": "ask"})


def last_quote(q, step):
    """Last valid quote in each `step`-second bucket of the JST day; empty buckets stay NaN."""
    start = at("00:00")
    bucket = (start + (q.ts - start) // step * step).astype(int)
    return q.groupby(bucket).last()[["bid", "ask"]].reindex(range(int(start), int(start) + 86_400, step))


def window(q):
    lo, hi = at(WINDOW[0]), at(WINDOW[1])
    # Keep the last snapshot before the window so the step line starts at lo.
    before = q[q.ts < lo].tail(1)
    return pd.concat([before, q[(q.ts >= lo) & (q.ts < hi)]]), lo, hi


def price_and_volume(root, out, log):
    q, lo, hi = window(book(GMO, root))
    t = pd.read_parquet(komachi.bronze.file(GMO, "Trade", DAY, root), columns=["ts", "side", "price", "size"])
    log.append(f"{GMO} {DAY}: {len(t)} trades in file (side 0=buy, 1=sell), total size {t['size'].sum():.4f} BTC")
    t = t[(t.ts >= lo) & (t.ts < hi)].sort_values("ts", kind="stable")
    edges = np.arange(lo, hi + BIN_S, BIN_S)
    vol = {s: np.histogram(t.ts[t.side == s], bins=edges, weights=t["size"][t.side == s])[0] for s in (0, 1)}

    fig, (top, bot) = plt.subplots(2, 1, figsize=(12, 7), sharex=True, height_ratios=(3, 1.3), layout="constrained")
    top.step(jst(q.ts), q.bid, where="post", color=BLUE, lw=1, label="best bid (order book)")
    top.step(jst(q.ts), q.ask, where="post", color=ORANGE, lw=1, label="best ask (order book)")
    for side, marker, color, name in ((0, "^", GREEN, "buy"), (1, "v", RED, "sell")):
        s = t[t.side == side]
        top.scatter(jst(s.ts), s.price, marker=marker, s=26, color=color, zorder=3, label=f"trade, {name} ({len(s)})")
    top.set(title=f"{GMO} {DAY} {WINDOW[0]}-{WINDOW[1]} JST: best bid/ask and trades", ylabel="price (JPY)")
    top.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    top.legend(loc="upper left", fontsize=9)
    left = jst(edges[:-1])
    width = BIN_S / 86_400 * 0.9
    bot.bar(left, vol[0], width=width, align="edge", color=GREEN, label="buy")
    bot.bar(left, vol[1], width=width, align="edge", bottom=vol[0], color=RED, label="sell")
    bot.set(ylabel=f"BTC per {BIN_S} s", xlabel="time (JST)")
    bot.legend(loc="upper left", fontsize=9)
    bot.set_xlim(jst(pd.Series([lo, hi])))
    bot.xaxis.set_major_formatter(HHMM)
    fig.savefig(out / "gmo-price-volume.png", dpi=120)
    log.append(f"window {WINDOW[0]}-{WINDOW[1]} JST: {len(q)} snapshots (incl. 1 before), {len(t)} trades "
               f"(buy {(t.side == 0).sum()}, sell {(t.side == 1).sum()}), {t['size'].sum():.4f} BTC, "
               f"{len(edges) - 1} bars of {BIN_S} s, max bar {(vol[0] + vol[1]).max():.4f} BTC")


def spread_and_vol(root, out, log):
    m = last_quote(book(GMO, root), 60)
    mid = (m.bid + m.ask) / 2
    spread = 1e4 * (m.ask - m.bid) / mid
    vol = 1e4 * (np.log(mid).diff() ** 2).rolling(30, min_periods=30).sum() ** 0.5
    fig, ax = plt.subplots(figsize=(12, 4.5), layout="constrained")
    ax.plot(jst(m.index), vol, color=ORANGE, lw=1.2, label="30-min realized vol of 1-min mid log returns (bps)")
    ax.plot(jst(m.index), spread, color=BLUE, lw=0.8, label="spread (ask-bid)/mid at minute's last quote (bps)")
    ax.set(title=f"{GMO} {DAY} JST: spread and realized volatility, 1-minute grid", ylabel="bps", xlabel="time (JST)")
    ax.xaxis.set_major_formatter(HHMM)
    ax.legend(loc="upper right", fontsize=9)
    fig.savefig(out / "gmo-spread-vol.png", dpi=120)
    log.append(f"{GMO} {DAY}: quoted minutes {m.bid.notna().sum()}/1440, "
               f"spread median {spread.median():.2f} bps, vol median {vol.median():.1f} bps "
               f"(max {vol.max():.1f}), vol values {vol.notna().sum()}")


def two_markets(root, out, log):
    books = {mk: book(mk, root) for mk in (GMO, BINANCE)}
    fig, ax = plt.subplots(figsize=(12, 5.5), layout="constrained")
    styles = {GMO: (BLUE, ORANGE, "-"), BINANCE: ("#1b3f73", "#9c4a12", "--")}
    for mk, q in books.items():
        w, lo, hi = window(q)
        base = (w.bid.iloc[0] + w.ask.iloc[0]) / 2  # last mid at or before the window start
        cb, ca, ls = styles[mk]
        for col, c in (("bid", cb), ("ask", ca)):
            ax.step(jst(w.ts), 1e4 * np.log(w[col] / base), where="post", color=c, ls=ls, lw=1, label=f"{mk} best {col}")
        log.append(f"{mk} window base mid {base:.4f} at {jst([w.ts.iloc[0]])[0]:%H:%M:%S.%f}, {len(w)} snapshots, "
                   f"median spread {(1e4 * (w.ask - w.bid) / ((w.ask + w.bid) / 2)).median():.3f} bps")
    ax.axhline(0, color="#9c9c9c", lw=0.6)
    ax.set_xlim(jst(pd.Series([lo, hi])))
    ax.set(title=f"{DAY} {WINDOW[0]}-{WINDOW[1]} JST: best bid/ask, each market vs its own mid at {WINDOW[0]}",
           ylabel="bps: 10,000 x ln(price / own base mid)", xlabel="time (JST)")
    ax.xaxis.set_major_formatter(HHMM)
    ax.legend(loc="upper left", fontsize=9, ncol=2)
    fig.savefig(out / "gmo-binance-quotes.png", dpi=120)

    ret = {}
    for mk, q in books.items():
        s = last_quote(q, 1)
        ret[mk] = np.log((s.bid + s.ask) / 2).diff()
        log.append(f"{mk} {DAY}: {len(q)} valid snapshots, quoted seconds {s.bid.notna().sum()}/86400")
    rows = []
    for lag in range(-5, 6):  # positive lag: Binance return `lag` seconds earlier
        pair = pd.concat([ret[BINANCE].shift(lag), ret[GMO]], axis=1).dropna()
        rows.append((DAY, lag, pair.iloc[:, 0].corr(pair.iloc[:, 1]), len(pair)))
    lags = pd.DataFrame(rows, columns=["date", "lag_seconds", "correlation", "pairs"])
    lags.to_csv(out / "lead-lag.csv", index=False)
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    ax.plot(lags.lag_seconds, lags.correlation, color=BLUE, marker="o", ms=6, lw=1.5)
    ax.axvline(0, color="#9c9c9c", lw=0.8)
    ax.set(xlabel="lag (s); positive = Binance return earlier", ylabel="Pearson correlation",
           title=f"{DAY} JST, 1-s mid log returns: BINANCE:BTC_USDT shifted vs GMO:BTC_JPY")
    fig.savefig(out / "lead-lag.png", dpi=120)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", help="data root; default komachi.data_root()")
    p.add_argument("--out", type=Path, default=Path("output"))
    args = p.parse_args()
    args.out.mkdir(exist_ok=True)
    log = []
    price_and_volume(args.root, args.out, log)
    spread_and_vol(args.root, args.out, log)
    two_markets(args.root, args.out, log)
    (args.out / "plot.log").write_text("\n".join(log) + "\n")
    print("\n".join(log))


if __name__ == "__main__":
    main()

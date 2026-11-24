"""Plot market-day quotes, spread, realized volatility and two kinds of bars.

Reproduces: assets/05_one-day-sample/draft.md, using local OrderBook and Trade Parquet files.
"""
import argparse
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

import duckdb
from matplotlib.dates import DateFormatter
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def partition(root, kind, market, day):
    venue, symbol = market.split(":")
    return root / "bronze" / f"dataset={kind}" / f"exchange={venue}" / f"symbol={symbol}" / f"date={day}" / "data.parquet"


def bounds(day):
    jst = timezone(timedelta(hours=9))
    start = datetime.combine(day, time.min, jst).timestamp()
    return start, start + 86_400


def read_quotes(db, root, market, day, bucket):
    return db.execute("""
        SELECT floor(ts / $bucket) * $bucket AS t,
               arg_max(bid0_price, ts ORDER BY file_row_number DESC) AS bid,
               arg_max(ask0_price, ts ORDER BY file_row_number DESC) AS ask
        FROM read_parquet($file, file_row_number = true)
        WHERE ts >= $start AND ts < $stop
          AND isfinite(bid0_price) AND isfinite(ask0_price)
          AND bid0_price > 0 AND ask0_price >= bid0_price
        GROUP BY t ORDER BY t
    """, dict(file=str(partition(root, "OrderBook", market, day)), bucket=bucket,
              start=bounds(day)[0], stop=bounds(day)[1])).df()


def read_bars(db, root, market, day, tick_bars=False):
    grouping = "((event_no - 1) // 100)" if tick_bars else "floor(ts / 60)"
    return db.execute(f"""
        WITH trades AS (
            SELECT ts, price, size, file_row_number,
                   row_number() OVER (ORDER BY ts, file_row_number) AS event_no
            FROM read_parquet($file, file_row_number = true)
            WHERE ts >= $start AND ts < $stop
        )
        SELECT min(ts) AS t, first(price ORDER BY ts, file_row_number) AS open,
               max(price) AS high, min(price) AS low,
               last(price ORDER BY ts, file_row_number) AS close,
               sum(size) AS volume, count(*) AS trades
        FROM trades GROUP BY {grouping} ORDER BY t, min(event_no)
    """, dict(file=str(partition(root, "Trade", market, day)),
              start=bounds(day)[0], stop=bounds(day)[1])).df()


def times(values):
    return pd.to_datetime(values, unit="s", utc=True).dt.tz_convert("Asia/Tokyo")


def draw_candles(axis, bars, title):
    stamps = times(bars.t)
    colors = ["#167b77" if c >= o else "#a34b36" for o, c in zip(bars.open, bars.close)]
    axis.vlines(stamps, bars.low, bars.high, color=colors, linewidth=0.8)
    axis.vlines(stamps, bars.open, bars.close, color=colors, linewidth=2.4)
    axis.set_title(title)
    axis.set_ylabel("Price")


def draw_day(db, root, market, day, out):
    quotes = read_quotes(db, root, market, day, 60)
    quotes = quotes.set_index("t").reindex(range(int(bounds(day)[0]), int(bounds(day)[1]), 60))
    mid = (quotes.bid + quotes.ask) / 2
    spread = 1e4 * (quotes.ask - quotes.bid) / mid
    returns = np.log(mid / mid.shift())
    vol = 1e4 * returns.pow(2).rolling(30, min_periods=30).sum().pow(0.5)
    stamps = times(quotes.index.to_series())
    minutes = read_bars(db, root, market, day)
    ticks = read_bars(db, root, market, day, tick_bars=True)
    fig, axes = plt.subplots(5, 1, figsize=(12, 12), layout="constrained")
    fig.suptitle(f"{market} | {day} JST")
    axes[0].plot(stamps, quotes.bid, label="Bid", linewidth=0.8)
    axes[0].plot(stamps, quotes.ask, label="Ask", linewidth=0.8)
    axes[0].legend()
    axes[0].set_ylabel("Price")
    axes[1].plot(stamps, spread, linewidth=0.8)
    axes[1].set_ylabel("Spread (bps)")
    axes[2].plot(stamps, vol, linewidth=0.8)
    axes[2].set_ylabel("30-min realized vol (bps)")
    start = bounds(day)[0] + 12 * 3600
    stop = start + 3600
    for axis, bars, label in zip(axes[3:], (minutes, ticks), ("1-minute trade bars", "100-trade bars")):
        draw_candles(axis, bars.query("@start <= t < @stop"), f"12:00–13:00 | {label} by open time")
        axis.set_xlim(times(pd.Series([start, stop])))
    for axis in axes:
        axis.xaxis.set_major_formatter(DateFormatter("%H:%M", tz=stamps.dt.tz))
    fig.savefig(out, dpi=135)
    plt.close(fig)
    print(f"{market} {day}: {quotes.bid.count()} quoted minutes, {minutes.trades.sum()} trade rows, "
          f"{len(minutes)} minute bars, {len(ticks)} tick bars")


def draw_lag(db, root, local_market, reference, day, out):
    grid = pd.RangeIndex(int(bounds(day)[0]), int(bounds(day)[1]))
    returns = {}
    for market in (local_market, reference):
        q = read_quotes(db, root, market, day, 1).set_index("t").reindex(grid)
        mid = (q.bid + q.ask) / 2
        returns[market] = np.log(mid / mid.shift())
    rows = []
    for lag in range(-5, 6):
        pair = pd.concat([returns[reference].shift(lag), returns[local_market]], axis=1).dropna()
        rows.append((lag, pair.iloc[:, 0].corr(pair.iloc[:, 1]), len(pair)))
    result = pd.DataFrame(rows, columns=["lag_seconds", "correlation", "pairs"])
    result.to_csv(out.with_suffix(".csv"), index=False)
    fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
    ax.plot(result.lag_seconds, result.correlation, marker="o")
    ax.axvline(0, color="grey", linewidth=0.8)
    ax.set(xlabel=f"Lag (s), positive = {reference} earlier", ylabel="Pearson correlation",
           title=f"{local_market} / {reference} | {day} JST")
    fig.savefig(out, dpi=135)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat, default=date(2026, 6, 14))
    parser.add_argument("--market", default="GMO:BTC_JPY")
    parser.add_argument("--reference", help="Optional second venue for same-day lead/lag")
    parser.add_argument("--out", type=Path, default=Path("one-day-output"))
    args = parser.parse_args()
    from komachi import data_root
    root = data_root()
    args.out.mkdir(parents=True, exist_ok=True)
    with duckdb.connect() as db:
        draw_day(db, root, args.market, args.date, args.out / "market-day.png")
        if args.reference:
            draw_lag(db, root, args.market, args.reference, args.date, args.out / "lead-lag.png")


if __name__ == "__main__":
    main()

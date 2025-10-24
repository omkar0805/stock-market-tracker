


"""
stock_tracker.py
Simple Stock Market Tracker (console + plots)

Dependencies:
    pip install yfinance pandas matplotlib mplfinance

Usage:
    python stock_tracker.py --ticker AAPL --start 2023-01-01 --end 2025-10-18 --ma 20 50
"""

import argparse
import yfinance as yf
import pandas as pd
import mplfinance as mpf
import matplotlib.pyplot as plt
import sys

def fetch_data(ticker, start, end, interval="1d"):
    stock = yf.Ticker(ticker)
    df = stock.history(start=start, end=end, interval=interval, actions=False)
    if df.empty:
        raise ValueError(f"No data returned for {ticker} with given dates.")
    return df

def add_moving_averages(df, windows):
    for w in windows:
        df[f"MA_{w}"] = df['Close'].rolling(window=w, min_periods=1).mean()
    return df

def print_summary(df, ticker):
    last = df.iloc[-1]
    prev = df.iloc[-2] if len(df) >= 2 else last
    print(f"Ticker: {ticker}")
    print(f"Period: {df.index[0].date()} to {df.index[-1].date()}")
    print(f"Last close: {last['Close']:.2f}")
    change = (last['Close'] - prev['Close']) / prev['Close'] * 100 if prev['Close'] else 0
    print(f"Change (vs prev): {change:.2f}%")
    print(f"Volume (last): {int(last['Volume']):,}")

def plot_candles_with_ma(df, ticker, ma_windows=None, savefile=None):
    # Prepare moving averages for mplfinance
    addplot = []
    if ma_windows:
        mav = tuple(ma_windows)
    else:
        mav = None

    # Use mplfinance for candlestick + moving averages
    mpf_style = mpf.make_mpf_style(base_mpf_style='classic', rc={'font.size': 10})
    mpf.plot(df,
             type='candle',
             mav=mav,
             volume=True,
             title=f"{ticker} Price",
             style=mpf_style,
             savefig=savefile)

def main():
    parser = argparse.ArgumentParser(description="Simple Stock Market Tracker")
    parser.add_argument("--ticker", required=True, help="Stock ticker, e.g., AAPL")
    parser.add_argument("--start", required=True, help="Start date 2022-05-16")
    parser.add_argument("--end", required=True, help="End date 2023-05-16 (exclusive)")
    parser.add_argument("--ma", nargs="*", type=int, default=[20,50], help="Moving average windows, e.g., 20 50")
    parser.add_argument("--interval", default="1d", choices=["1d","1wk","1mo"], help="Data interval")
    parser.add_argument("--save", default=None, help="Save chart to file (e.g., aapl.png)")

    args = parser.parse_args()

    try:
        df = fetch_data(args.ticker, args.start, args.end, interval=args.interval)
    except Exception as e:
        print("Error fetching data:", e)
        sys.exit(1)

    df = add_moving_averages(df, args.ma)
    print_summary(df, args.ticker)

    # show head of recent data
    print("\nLast 5 rows:")
    print(df[['Open','High','Low','Close','Volume'] + [f"MA_{w}" for w in args.ma]].tail(5).to_string())

    # Plot and save or display
    plot_candles_with_ma(df, args.ticker, ma_windows=args.ma, savefile=args.save)
    if args.save:
        print(f"Chart saved to {args.save}")
    else:
        print("Chart displayed (mplfinance).")

if __name__ == "__main__":
    main()

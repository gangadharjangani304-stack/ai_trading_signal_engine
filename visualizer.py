import matplotlib.pyplot as plt
import pandas as pd
from backtester import Backtester
from data_fetcher import DataFetcher
from indicators import TechnicalIndicators

def plot_performance(symbol="ETH-USD", period="60d", interval="1h"):
    print(f"📊 Generating performance chart for {symbol}...")
    
    # 1. Run the Backtest Simulation
    tester = Backtester(symbol, initial_capital=10000)
    tester.run(period=period, interval=interval)
    
    # 2. Re-fetch data purely for the background price chart
    # (We re-fetch to ensure the index aligns perfectly for plotting)
    fetcher = DataFetcher(symbol, interval=interval, period=period)
    df = fetcher.fetch_latest_data()
    df = TechnicalIndicators.add_all_indicators(df)
    df = df.dropna()

    # 3. Plotting
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True, gridspec_kw={'height_ratios': [3, 1]})
    
    # --- Top Panel: Price, EMAs, Buy/Sell Signals ---
    ax1.plot(df.index, df['close'], label='Price', color='black', alpha=0.5)
    ax1.plot(df.index, df['ema_fast'], label='EMA 9', color='orange', alpha=0.8)
    ax1.plot(df.index, df['ema_slow'], label='EMA 21', color='blue', alpha=0.8)
    
    # Extract trades from backtester
    buy_times = [t['time'] for t in tester.trades if t['type'] == 'BUY']
    buy_prices = [t['price'] for t in tester.trades if t['type'] == 'BUY']
    sell_times = [t['time'] for t in tester.trades if t['type'] == 'SELL']
    sell_prices = [t['price'] for t in tester.trades if t['type'] == 'SELL']
    
    # Overlay Signals
    ax1.scatter(buy_times, buy_prices, marker='^', color='green', s=100, label='Buy', zorder=5)
    ax1.scatter(sell_times, sell_prices, marker='v', color='red', s=100, label='Sell', zorder=5)
    
    ax1.set_title(f"Trading Strategy: {symbol}")
    ax1.set_ylabel("Price ($)")
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # --- Bottom Panel: Portfolio Equity Curve ---
    # Sync equity curve length to dataframe length
    equity_curve = tester.equity_curve
    if len(equity_curve) > len(df):
        equity_curve = equity_curve[-len(df):]
    elif len(equity_curve) < len(df):
        # Pad with initial capital if df is longer (rare)
        padding = [tester.initial_capital] * (len(df) - len(equity_curve))
        equity_curve = padding + equity_curve

    ax2.plot(df.index, equity_curve, color='green', linewidth=1.5, label='Portfolio Value')
    ax2.axhline(y=tester.initial_capital, color='red', linestyle='--', alpha=0.5, label='Start Capital')
    ax2.set_ylabel("Capital ($)")
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    print("✅ Chart generated. Close the window to exit.")
    plt.show()

if __name__ == "__main__":
    plot_performance()
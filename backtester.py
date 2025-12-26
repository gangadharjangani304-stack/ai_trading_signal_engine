import pandas as pd
from data_fetcher import DataFetcher
from indicators import TechnicalIndicators
from confidence_model import ConfidenceModel

class Backtester:
    def __init__(self, symbol: str, initial_capital: float = 10000.0, fee_pct: float = 0.001):
        self.symbol = symbol
        self.capital = initial_capital
        self.initial_capital = initial_capital
        self.fee_pct = fee_pct
        self.position = 0.0 
        self.trades = []
        self.equity_curve = []
        self.confidence_model = ConfidenceModel()

    def run(self, period="1mo", interval="1h"):
        print(f"--- Starting Backtest for {self.symbol} ---")
        fetcher = DataFetcher(self.symbol, interval=interval, period=period)
        df = fetcher.fetch_latest_data()
        
        if df.empty:
            print("No data found.")
            return

        # 1. Pre-calculate all indicators (Vectorized)
        df = TechnicalIndicators.add_all_indicators(df)
        df = df.dropna()

        # 2. Iterate through time
        for i in range(len(df)):
            row = df.iloc[i]
            self._process_candle(row)
            
            # Track equity
            # Value = Cash + (Assets * Current Price)
            current_equity = self.capital + (self.position * row['close'])
            self.equity_curve.append(current_equity)

        self._generate_report(df)

    def _process_candle(self, row):
        # Extract pre-calculated values
        # This prevents the KeyError because 'rsi' already exists in 'row'
        rsi = row['rsi']
        macd = row['macd']
        macd_signal = row['macd_signal']
        macd_hist = row['macd_hist']
        ema_fast = row['ema_fast']
        ema_slow = row['ema_slow']
        close = row['close']
        
        ema_spread_pct = (ema_fast - ema_slow) / close
        signal = "HOLD"

        # Signal Logic
        if (rsi < 45) and (macd > macd_signal) and (ema_fast > ema_slow):
            signal = "BUY"
        elif (rsi > 55) and (macd < macd_signal) and (ema_fast < ema_slow):
            signal = "SELL"
            
        confidence = self.confidence_model.calculate_confidence(signal, rsi, macd_hist, ema_spread_pct)

        # Execution
        if signal == "BUY" and self.position == 0 and confidence > 40:
            self._buy(close, row.name, confidence)
        elif signal == "SELL" and self.position > 0:
            self._sell(close, row.name, confidence)

    def _buy(self, price, time, confidence):
        size = (self.capital * (1 - self.fee_pct)) / price
        cost = size * price
        self.capital -= (cost + (cost * self.fee_pct))
        self.position = size
        self.trades.append({'type': 'BUY', 'time': time, 'price': price, 'confidence': confidence, 'value': cost})

    def _sell(self, price, time, confidence):
        revenue = self.position * price
        self.capital += (revenue - (revenue * self.fee_pct))
        self.position = 0.0
        self.trades.append({'type': 'SELL', 'time': time, 'price': price, 'confidence': confidence, 'value': revenue})

    def _generate_report(self, df):
        final_equity = self.capital + (self.position * df.iloc[-1]['close'])
        total_return = ((final_equity - self.initial_capital) / self.initial_capital) * 100
        
        wins = 0
        losses = 0
        for i in range(0, len(self.trades) - 1, 2):
            if self.trades[i+1]['value'] > self.trades[i]['value']: wins += 1
            else: losses += 1
            
        win_rate = (wins / (wins + losses) * 100) if (wins + losses) > 0 else 0

        print(f"\nFinal Equity: ${final_equity:,.2f}")
        print(f"Total Return: {total_return:.2f}%")
        print(f"Win Rate:     {win_rate:.1f}%")
# signal_engine.py (updated)
import pandas as pd

class SignalEngine:
    def __init__(self):
        pass

    def analyze(self, df: pd.DataFrame):
        # Take the last row only
        row = df.iloc[-1]

        rsi = row["rsi"]
        macd = row["macd"]
        macd_signal = row["macd_signal"]
        ema_fast = row["ema_fast"]
        ema_slow = row["ema_slow"]

        # Signal logic
        if (rsi < 45) and (macd > macd_signal) and (ema_fast > ema_slow):
            signal = "BUY"
            confidence = 0.9
        elif (rsi > 55) and (macd < macd_signal) and (ema_fast < ema_slow):
            signal = "SELL"
            confidence = 0.9
        else:
            signal = "HOLD"
            confidence = 0.0

        return signal, confidence, None

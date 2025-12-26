import yfinance as yf
import pandas as pd
import time

class DataFetcher:
    def __init__(self, symbol: str, interval: str = "1m", period: str = "1d"):
        self.symbol = symbol
        self.interval = interval
        self.period = period

    def fetch_latest_data(self) -> pd.DataFrame:
        """Fetches OHLC data with retry logic and robust column cleaning."""
        retries = 3
        for attempt in range(retries):
            try:
                # yf.download can return MultiIndex columns depending on version/inputs
                df = yf.download(
                    tickers=self.symbol, 
                    period=self.period, 
                    interval=self.interval, 
                    progress=False
                )
                
                if df.empty:
                    raise ValueError("Received empty DataFrame.")
                
                # --- FIX: Handle MultiIndex Columns ---
                # If columns are like ('Close', 'BTC-USD'), flatten them to 'Close'
                if isinstance(df.columns, pd.MultiIndex):
                    df.columns = df.columns.get_level_values(0)
                
                # Standardize to lowercase
                df.columns = [c.lower().strip() for c in df.columns]
                
                # --- Validation ---
                required = ['open', 'high', 'low', 'close', 'volume']
                missing = [col for col in required if col not in df.columns]
                
                if missing:
                    # Fallback: Sometimes yfinance returns 'adj close' instead of 'close'
                    if 'adj close' in df.columns and 'close' not in missing:
                        pass # We are good
                    else:
                        raise ValueError(f"Missing columns: {missing}. Found: {df.columns}")

                return df
                
            except Exception as e:
                if attempt < retries - 1:
                    time.sleep(1)
                    continue
                else:
                    print(f"Error fetching data: {e}")
                    return pd.DataFrame()
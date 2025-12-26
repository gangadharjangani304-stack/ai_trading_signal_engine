import time
from colorama import Fore, Style, init
from data_fetcher import DataFetcher
from signal_engine import SignalEngine

init(autoreset=True)

SYMBOL = "ETH-USD"
INTERVAL = "5m"
REFRESH_RATE = 60

def main():
    print(f"{Fore.CYAN}🚀 AI Trading Signal Engine Started for {SYMBOL}{Style.RESET_ALL}")
    fetcher = DataFetcher(symbol=SYMBOL, interval=INTERVAL)
    engine = SignalEngine()

    try:
        while True:
            df = fetcher.fetch_latest_data()

            if not df.empty:
                signal, confidence, row = engine.analyze(df)

                # Color mapping
                color = Fore.YELLOW
                if signal == "BUY":
                    color = Fore.GREEN
                elif signal == "SELL":
                    color = Fore.RED

                print(
                    f"{row.name} | "
                    f"Price: {row['close']:.2f} | "
                    f"RSI: {row['rsi']:.1f} | "
                    f"MACD: {row['macd']:.4f} | "
                    f"{color}{signal}{Style.RESET_ALL} "
                    f"Confidence: {confidence}%"
                )

            else:
                print("Waiting for data...")

            time.sleep(REFRESH_RATE)

    except KeyboardInterrupt:
        print(f"{Fore.RED}⛔ Engine stopped.{Style.RESET_ALL}")

if __name__ == "__main__":
    main()

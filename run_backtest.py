from backtester import Backtester

tester = Backtester("ETH-USD")
final_value = tester.run()
print("Final Portfolio Value:", final_value)

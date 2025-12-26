class ConfidenceModel:
    def calculate_confidence(self, signal, rsi, macd_hist, ema_spread):
        if signal == "HOLD":
            return 0.0
        score = 0
        score += max(0, (50 - abs(rsi - 50))) * 0.4
        score += abs(macd_hist) * 500 * 0.3
        score += abs(ema_spread) * 1000 * 0.3
        return round(min(100, score), 2)

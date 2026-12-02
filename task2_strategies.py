"""Task 2: Momentum and Bollinger Band mean-reversion rules.
Signals are shifted by 1 day so there is no lookahead bias."""
import os
import numpy as np
import pandas as pd

# Load the Task 1 data (or download it if the file is missing)
if os.path.exists("daily_prices.csv"):
    prices = pd.read_csv("daily_prices.csv", index_col=0, parse_dates=True)
else:
    import yfinance as yf
    tickers = ["AAPL", "MSFT", "JPM", "XOM", "AMZN"]
    prices = yf.download(tickers, period="10y", interval="1d", auto_adjust=True)["Close"]
    prices = prices.ffill().dropna()
    prices.to_csv("daily_prices.csv")

returns = prices.pct_change()

# Rule 1: Momentum (buy stocks that rose over the past year)
mom = prices.shift(21) / prices.shift(252) - 1
mom_pos = (mom > 0).astype(int).shift(1).fillna(0)

# Rule 2: Bollinger Band mean reversion
ma = prices.rolling(20).mean()
sd = prices.rolling(20).std()
lower = ma - 2 * sd
pos = pd.DataFrame(np.nan, index=prices.index, columns=prices.columns)
pos[prices < lower] = 1    # buy when price falls far below average
pos[prices >= ma] = 0      # exit when price returns to average
mr_pos = pos.ffill().fillna(0).shift(1).fillna(0)

# Strategy returns
mom_ret = (mom_pos * returns).mean(axis=1).dropna()
mr_ret = (mr_pos * returns).mean(axis=1).dropna()

def sharpe(r):
    return np.sqrt(252) * r.mean() / r.std()

print("Momentum Sharpe:", round(sharpe(mom_ret), 2))
print("Mean-reversion Sharpe:", round(sharpe(mr_ret), 2))

pd.DataFrame({"momentum": mom_ret, "mean_reversion": mr_ret}).to_csv("task2_strategy_returns.csv")

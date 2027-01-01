"""
Quant Alpha Engine - Multi-strategy systematic trading framework.
"""

import pandas as pd
import numpy as np
from typing import Dict

class Strategy:
    def generate_signals(self, prices: pd.Series) -> pd.Series:
        raise NotImplementedError

class MomentumStrategy(Strategy):
    def __init__(self, lookback: int = 252):
        self.lookback = lookback

    def generate_signals(self, prices: pd.Series) -> pd.Series:
        returns = prices.pct_change(self.lookback)
        signals = (returns > 0).astype(float) - (returns < 0).astype(float)
        return signals.fillna(0)

class MeanReversionStrategy(Strategy):
    def __init__(self, window: int = 20, z_threshold: float = 1.5):
        self.window = window
        self.z_threshold = z_threshold

    def generate_signals(self, prices: pd.Series) -> pd.Series:
        ma = prices.rolling(self.window).mean()
        std = prices.rolling(self.window).std()
        zscore = (prices - ma) / std
        signals = pd.Series(0.0, index=prices.index)
        signals[zscore < -self.z_threshold] = 1.0
        signals[zscore > self.z_threshold] = -1.0
        return signals.fillna(0)

class TrendFollowingStrategy(Strategy):
    def __init__(self, short_window: int = 50, long_window: int = 200):
        self.short = short_window
        self.long = long_window

    def generate_signals(self, prices: pd.Series) -> pd.Series:
        short_ma = prices.rolling(self.short).mean()
        long_ma = prices.rolling(self.long).mean()
        signals = (short_ma > long_ma).astype(float) * 2 - 1
        return signals.fillna(0)

class QuantEngine:
    def __init__(self, capital: float = 100000):
        self.capital = capital
        self.strategies: Dict[str, Strategy] = {
            'momentum': MomentumStrategy(),
            'mean_reversion': MeanReversionStrategy(),
            'trend': TrendFollowingStrategy()
        }
        self.weights = {'momentum': 0.4, 'mean_reversion': 0.3, 'trend': 0.3}

    def fetch_prices(self, ticker: str = 'SPY', period: str = '5y') -> pd.Series:
        import yfinance as yf
        data = yf.download(ticker, period=period, progress=False, auto_adjust=True)
        if isinstance(data.columns, pd.MultiIndex):
            prices = data['Close'].iloc[:, 0]
        else:
            prices = data['Close']
        return prices.dropna()

    def run_backtest(self, ticker: str = 'SPY') -> pd.DataFrame:
        prices = self.fetch_prices(ticker)
        combined_signals = pd.Series(0.0, index=prices.index)
        
        for name, strategy in self.strategies.items():
            signals = strategy.generate_signals(prices)
            combined_signals += signals * self.weights[name]
        
        positions = combined_signals.clip(-1, 1).shift(1).fillna(0)
        
        returns = prices.pct_change().fillna(0)
        strategy_returns = positions * returns
        
        # Costs ~5 bps on turnover
        costs = positions.diff().abs().fillna(0) * 0.0005
        strategy_returns = strategy_returns - costs
        
        equity = (1 + strategy_returns).cumprod() * self.capital
        
        results = pd.DataFrame({
            'price': prices,
            'position': positions,
            'returns': strategy_returns,
            'equity': equity
        })
        
        return results

    def performance_metrics(self, results: pd.DataFrame) -> Dict:
        returns = results['returns']
        equity = results['equity']
        total_return = equity.iloc[-1] / equity.iloc[0] - 1
        n_years = len(returns) / 252
        annual_return = (1 + total_return) ** (1 / n_years) - 1 if n_years > 0 else 0
        sharpe = np.sqrt(252) * returns.mean() / returns.std() if returns.std() > 0 else 0
        max_dd = (equity / equity.cummax() - 1).min()
        
        return {
            'total_return': float(total_return),
            'annual_return': float(annual_return),
            'sharpe': float(sharpe),
            'max_drawdown': float(max_dd),
            'final_equity': float(equity.iloc[-1])
        }

if __name__ == '__main__':
    engine = QuantEngine(capital=100000)
    results = engine.run_backtest('SPY')
    metrics = engine.performance_metrics(results)
    print("Performance Metrics (SPY, 5y approx):")
    for k, v in metrics.items():
        print(f"{k}: {v:.4f}")

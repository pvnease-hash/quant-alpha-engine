"""
Quant Alpha Engine - Multi-strategy systematic trading framework.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime

class Strategy:
    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        raise NotImplementedError

class MomentumStrategy(Strategy):
    def __init__(self, lookback: int = 252):
        self.lookback = lookback

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        returns = data['Close'].pct_change(self.lookback)
        signals = (returns > 0).astype(int) - (returns < 0).astype(int)
        return signals

class MeanReversionStrategy(Strategy):
    def __init__(self, window: int = 20, z_threshold: float = 1.5):
        self.window = window
        self.z_threshold = z_threshold

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        ma = data['Close'].rolling(self.window).mean()
        std = data['Close'].rolling(self.window).std()
        zscore = (data['Close'] - ma) / std
        signals = pd.Series(0, index=data.index)
        signals[zscore < -self.z_threshold] = 1
        signals[zscore > self.z_threshold] = -1
        return signals

class TrendFollowingStrategy(Strategy):
    def __init__(self, short_window: int = 50, long_window: int = 200):
        self.short = short_window
        self.long = long_window

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        short_ma = data['Close'].rolling(self.short).mean()
        long_ma = data['Close'].rolling(self.long).mean()
        signals = (short_ma > long_ma).astype(int) * 2 - 1
        return signals

class QuantEngine:
    def __init__(self, capital: float = 100000):
        self.capital = capital
        self.strategies: Dict[str, Strategy] = {
            'momentum': MomentumStrategy(),
            'mean_reversion': MeanReversionStrategy(),
            'trend': TrendFollowingStrategy()
        }
        self.weights = {'momentum': 0.4, 'mean_reversion': 0.3, 'trend': 0.3}

    def fetch_data(self, ticker: str = 'SPY', period: str = '5y') -> pd.DataFrame:
        import yfinance as yf
        data = yf.download(ticker, period=period, progress=False)
        return data

    def run_backtest(self, ticker: str = 'SPY') -> pd.DataFrame:
        data = self.fetch_data(ticker)
        combined_signals = pd.Series(0.0, index=data.index)
        
        for name, strategy in self.strategies.items():
            signals = strategy.generate_signals(data)
            combined_signals += signals * self.weights[name]
        
        # Simple position: clip to [-1, 1]
        positions = combined_signals.clip(-1, 1).shift(1).fillna(0)
        
        returns = data['Close'].pct_change()
        strategy_returns = positions * returns
        strategy_returns = strategy_returns.fillna(0)
        
        # Apply costs (approx 5 bps round trip)
        costs = positions.diff().abs() * 0.0005
        strategy_returns -= costs
        
        equity = (1 + strategy_returns).cumprod() * self.capital
        
        results = pd.DataFrame({
            'price': data['Close'],
            'position': positions,
            'returns': strategy_returns,
            'equity': equity
        })
        
        return results

    def performance_metrics(self, results: pd.DataFrame) -> Dict:
        returns = results['returns']
        equity = results['equity']
        total_return = equity.iloc[-1] / equity.iloc[0] - 1
        annual_return = (1 + total_return) ** (252 / len(returns)) - 1
        sharpe = np.sqrt(252) * returns.mean() / returns.std() if returns.std() > 0 else 0
        max_dd = (equity / equity.cummax() - 1).min()
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'sharpe': sharpe,
            'max_drawdown': max_dd,
            'final_equity': equity.iloc[-1]
        }

if __name__ == '__main__':
    engine = QuantEngine(capital=100000)
    results = engine.run_backtest('SPY')
    metrics = engine.performance_metrics(results)
    print("Performance Metrics:")
    for k, v in metrics.items():
        print(f"{k}: {v:.4f}")

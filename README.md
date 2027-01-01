# Quant Alpha Engine

Automated multi-strategy quantitative trading system designed for systematic alpha generation.

## Strategies Included
- **Trend Following / CTA**: Dual moving average and breakout systems across asset classes.
- **Equity Factors**: Momentum, value, quality, low-volatility.
- **Mean Reversion**: Short-term reversal and pairs trading.
- **Volatility / Dispersion**: Implied vs realized vol arbitrage proxies.
- **Portfolio Allocator**: Risk parity / volatility targeting across strategies.

## Features
- Modular strategy interface
- Backtesting engine with realistic costs
- Position sizing and risk management (max drawdown, vol targeting)
- Live-ready architecture (stubs for broker APIs)
- Performance analytics (Sharpe, Sortino, Calmar, drawdowns)

## Requirements
```bash
pip install -r requirements.txt
```

## Quick Start
```python
from engine import QuantEngine
engine = QuantEngine()
engine.run_backtest()
```

**Disclaimer**: This is a research prototype. Past performance is not indicative of future results. Trading involves substantial risk of loss. Not investment advice.

## Path to Scale
1. Paper trade with live data feeds.
2. Deploy on small capital ($10k–$100k) with strict risk rules.
3. Diversify across uncorrelated strategies and markets.
4. Institutional scale requires colocation, capital, and regulatory licenses (not feasible for solo operators).

Top market makers (Jane Street, Citadel Securities) generate tens of billions in trading revenue via electronic market making — that requires massive infrastructure.

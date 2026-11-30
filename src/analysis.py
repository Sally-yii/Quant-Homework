"""简单、可检查的收益率和波动计算；价格不自动填补缺失值。"""

import numpy as np
import pandas as pd


def _validate_prices(prices):
    if len(prices) < 2:
        raise ValueError('至少需要两个交易日的价格')
    if not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError('价格必须使用日期索引')
    if not prices.index.is_unique or not prices.index.is_monotonic_increasing:
        raise ValueError('日期必须唯一且按升序排列')
    values = prices.to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError('价格必须是有限正数，不能有缺失值')


def daily_returns(prices):
    """简单日收益率，首个价格没有前日基准，因此移除首行。"""
    _validate_prices(prices)
    return prices.pct_change(fill_method=None).iloc[1:]


def price_summary(prices):
    """以样本最后交易日为终点，取向前六个日历月内的价格。"""
    _validate_prices(prices)
    cutoff = prices.index[-1] - pd.DateOffset(months=6)
    sample = prices.loc[prices.index >= cutoff]
    _validate_prices(sample)
    return {
        'start_date': sample.index[0].date().isoformat(),
        'end_date': sample.index[-1].date().isoformat(),
        'start_close': float(sample.iloc[0]),
        'latest_close': float(sample.iloc[-1]),
        'period_return': float(sample.iloc[-1] / sample.iloc[0] - 1),
        'observations': len(sample),
    }


def volatility_comparison(prices):
    """输入同一交易日历的复权收盘价，输出收益和日波动降序表。"""
    returns = daily_returns(prices)
    if len(returns) < 2:
        raise ValueError('样本标准差至少需要两条日收益率')
    stats = pd.DataFrame({
        'days': returns.count(),
        'mean_daily_return': returns.mean(),
        'daily_std': returns.std(ddof=1),
        'cumulative_return': (1 + returns).prod() - 1,
        'min_daily_return': returns.min(),
        'max_daily_return': returns.max(),
    }).sort_values('daily_std', ascending=False)
    return returns, stats

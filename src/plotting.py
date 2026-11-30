"""作业图表：金额为美元，日收益率用百分比显示。"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import PercentFormatter

COLORS = {'MSFT': '#176B98', 'TSLA': '#DD7B28', 'NVDA': '#38845D'}
available_fonts = {font.name for font in font_manager.fontManager.ttflist}
for font in ['Microsoft YaHei', 'SimHei', 'Noto Sans CJK SC', 'Arial Unicode MS']:
    if font in available_fonts:
        plt.rcParams['font.sans-serif'] = [font, 'DejaVu Sans']
        break
plt.rcParams['axes.unicode_minus'] = False


def price_volume_chart(data):
    fig, axes = plt.subplots(2, 1, figsize=(12, 6.7), sharex=True,
                             gridspec_kw={'height_ratios': [3, 1]}, layout='constrained')
    axes[0].plot(data.index, data['Close'], color=COLORS['TSLA'], linewidth=1.7)
    axes[0].set(title='第一章挑战 | TSLA 近六个月收盘价与成交量', ylabel='收盘价（USD）')
    axes[0].annotate(f"{data['Close'].iloc[-1]:.2f} USD", xy=(data.index[-1], data['Close'].iloc[-1]),
                     xytext=(-90, 20), textcoords='offset points',
                     arrowprops={'arrowstyle': '->', 'color': '#555555'})
    axes[1].bar(data.index, data['Volume'] / 1e6, color='#8998A5', width=1.0)
    axes[1].set(ylabel='成交量（百万股）', xlabel='交易日（美国交易所当地日期）')
    for ax in axes:
        ax.grid(alpha=0.2)
    fig.suptitle(f"Yahoo Finance | {data.index[0]:%Y-%m-%d} — {data.index[-1]:%Y-%m-%d}", fontsize=10)
    return fig


def returns_volatility_chart(returns, stats):
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), layout='constrained')
    for symbol in returns:
        axes[0].plot(returns.index, returns[symbol], label=symbol, color=COLORS[symbol],
                     linewidth=0.7, alpha=0.7)
    axes[0].axhline(0, color='#555555', linewidth=0.6)
    axes[0].set(title='三只股票日收益率', ylabel='日收益率', xlabel='交易日')
    axes[0].yaxis.set_major_formatter(PercentFormatter(1))
    axes[0].legend()
    axes[1].bar(stats.index, stats['daily_std'], color=[COLORS[s] for s in stats.index])
    for i, value in enumerate(stats['daily_std']):
        axes[1].text(i, value, f'{value:.2%}', ha='center', va='bottom')
    axes[1].set(title='日收益率标准差对比（样本标准差，ddof=1）', ylabel='日波动率')
    axes[1].set_ylim(0, stats['daily_std'].max() * 1.18)
    axes[1].yaxis.set_major_formatter(PercentFormatter(1))
    for ax in axes:
        ax.grid(alpha=0.2, axis='y')
    return fig


def histogram_chart(returns, stats):
    # 相同分箱边界、相同横纵尺度，确保三只股票可比较。
    import numpy as np
    bound = float(abs(returns).max().max()) * 1.03
    bins = np.linspace(-bound, bound, 36)
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5), sharex=True, sharey=True,
                             layout='constrained')
    for ax, symbol in zip(axes, returns):
        ax.hist(returns[symbol], bins=bins, color=COLORS[symbol], edgecolor='white', alpha=0.88)
        ax.axvline(0, color='#333333', linestyle='--', linewidth=0.8)
        ax.axvline(returns[symbol].mean(), color='#963F60', linewidth=1.5, label='平均日收益率')
        ax.set(title=f"{symbol} | σ = {stats.loc[symbol, 'daily_std']:.2%}", xlabel='日收益率')
        ax.xaxis.set_major_formatter(PercentFormatter(1))
        ax.grid(alpha=0.15, axis='y')
        ax.legend(fontsize=8)
    axes[0].set_ylabel('交易日数')
    fig.suptitle(f'第二章挑战 | MSFT / TSLA / NVDA 收益率 Histogram\n'
                 f'{returns.index[0]:%Y-%m-%d} — {returns.index[-1]:%Y-%m-%d} | 每只 {len(returns)} 条日收益率', fontsize=12)
    return fig

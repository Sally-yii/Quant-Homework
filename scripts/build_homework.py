"""离线生成并实际执行两章 Notebook，导出图表、CSV 与答案。"""

import asyncio
import json
import sys
from pathlib import Path

import nbformat as nbf
import pandas as pd
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis import price_summary, volatility_comparison

SETUP = """from pathlib import Path
import sys
import pandas as pd
from IPython.display import Image, display
import matplotlib.pyplot as plt

ROOT = Path.cwd()
if not (ROOT / 'data').is_dir():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))
from src.analysis import price_summary, volatility_comparison
from src.plotting import price_volume_chart, returns_volatility_chart, histogram_chart
print('使用已提交的数据快照，运行分析无需联网。')
"""


def execute_notebook(path, cells):
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata.kernelspec = {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}
    nb.metadata.language_info = {'name': 'python', 'version': sys.version.split()[0]}
    # 文件先落盘，执行失败会直接报错；只有实际执行成功才保存带输出的版本。
    nbf.write(nb, path)
    NotebookClient(nb, timeout=120, kernel_name='python3',
                   resources={'metadata': {'path': str(ROOT)}}).execute()
    nbf.validate(nb)
    nbf.write(nb, path)
    print(f'Executed: {path.relative_to(ROOT)}')


def build():
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    for chapter in ['chapter01', 'chapter02']:
        (ROOT / chapter).mkdir(exist_ok=True)
    tsla = pd.read_csv(ROOT / 'data' / 'TSLA.csv', index_col='Date', parse_dates=True)
    summary = price_summary(tsla['Close'])
    prices = pd.concat({symbol: pd.read_csv(ROOT / 'data' / f'{symbol}.csv',
                       index_col='Date', parse_dates=True)['Adj Close']
                       for symbol in ['MSFT', 'TSLA', 'NVDA']}, axis=1, join='inner')
    returns, stats = volatility_comparison(prices)
    direction = '上涨' if summary['period_return'] > 0 else '下跌' if summary['period_return'] < 0 else '持平'
    answer1 = f"""# 第一章挑战：TSLA 价格与成交量

将课程示例的 AAPL 改为 TSLA，读取真实日线，绘制价格和成交量。

- **最新收盘价**：截至快照最后一个完整交易日 **{summary['end_date']}**，TSLA 收盘 **{summary['latest_close']:.2f} 美元**。
- **近六个月方向**：{summary['start_date']} 至 {summary['end_date']}，从 {summary['start_close']:.2f} 美元变为 {summary['latest_close']:.2f} 美元，区间涨跌幅 **{summary['period_return']:+.2%}**，整体**{direction}**。
- **如何判断**：用期末收盘价 / 期初收盘价 − 1 判断区间方向；这不表示区间内每天都同向变动。

六个月按最后交易日向前推六个日历月，再取边界之后第一个交易日；共 {summary['observations']} 条日线。收盘价使用 Yahoo `Close`，成交量单位为股；此图未用股息复权价。

![TSLA 价格与成交量](price_volume.png)

代码与实际输出见 [solution.ipynb](solution.ipynb)。原始数据及下载时间见 [data/metadata.json](../data/metadata.json)。这里的“最新”指数据快照截至日，后续行情不自动更新。
"""
    rows = '\n'.join(f"| {symbol} | {int(row['days'])} | {row['daily_std']:.3%} | {row['mean_daily_return']:+.3%} | {row['cumulative_return']:+.2%} |"
                     for symbol, row in stats.iterrows())
    ranking = ' > '.join(stats.index)
    answer2 = f"""# 第二章挑战：更换公司并比较收益率波动

把课程三票实验中的 **AAPL 替换为 MSFT（微软）**，保留 TSLA 和 NVDA。MSFT 是本次练习自行选用的公司。三票使用同一日期区间、共同交易日和 Yahoo `Adj Close`（拆股及股息复权价）。

价格样本：{prices.index[0]:%Y-%m-%d} 至 {prices.index[-1]:%Y-%m-%d}；日收益率样本：{returns.index[0]:%Y-%m-%d} 至 {returns.index[-1]:%Y-%m-%d}。首个价格日没有前日价格，因此不计收益率。三票各 {len(returns)} 条日收益率，无缺失值填充。

`r[t] = P[t] / P[t-1] - 1`；波动用日收益率的**样本标准差（ddof=1）**；累计收益用 `(1+r).prod()-1`，不能直接相加。

| 股票 | 收益样本数 | 日波动率 σ | 平均日收益率 | 累计收益率 |
|---|---:|---:|---:|---:|
{rows}

**实验结论**：本样本的波动从大到小为 **{ranking}**，其中 **{stats.index[0]}** 波动最大。这个排序只描述当前历史区间，不能推断未来排序。

![收益率与日波动对比](returns_volatility.png)

## Histogram 打卡图

三张直方图使用相同分箱边界、横轴和纵轴尺度，便于直接比较。横轴为日收益率，纵轴为交易日数。

![可分享的收益率 Histogram](returns_histogram.png)

分享用语：本次用相同时间段比较 MSFT、TSLA、NVDA，发现 {stats.index[0]} 的日收益波动最大；直方图能帮助观察多数日子的涨跌范围和少数极端波动。

已保存 [高清 PNG](returns_histogram.png)，可自行发给好友或学习群；本次未代发消息。

## 思考题：Histogram 尾巴很长，说明什么？

长尾表示样本中出现了离中心很远的单日收益，即少数交易日存在很大的上涨或下跌，可能伴随财报、政策变化或其他突发消息。若尾部很长，下行极端损失也值得关注；均值和标准差不能完整描述这类风险。

长尾不等于“更容易赚钱”，左右尾的意义也不同：左尾对应大跌，右尾对应大涨。一张有限样本的直方图不足以严格证明厚尾或找出波动原因；还需更多数据、分位数或尾部检验。标准差同时计入上涨和下跌，因此不能单凭 σ 判断投资好坏。

代码与实际输出见 [solution.ipynb](solution.ipynb)，明细见 [daily_returns.csv](daily_returns.csv) 和 [volatility_summary.csv](volatility_summary.csv)。
"""
    (ROOT / 'chapter01' / 'README.md').write_text(answer1, encoding='utf-8')
    (ROOT / 'chapter02' / 'README.md').write_text(answer2, encoding='utf-8')
    (ROOT / 'chapter01' / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    execute_notebook(ROOT / 'chapter01' / 'solution.ipynb', [
        md('# 第一章章末挑战：把 AAPL 换成 TSLA\n\n任务：绘制近六个月价格与成交量，并回答最新收盘价和整体涨跌。数据已保存，以下代码可离线运行。'),
        code(SETUP),
        code("tsla = pd.read_csv(ROOT / 'data' / 'TSLA.csv', index_col='Date', parse_dates=True)\n"
             "summary = price_summary(tsla['Close'])\n"
             "recent = tsla.loc[summary['start_date']:summary['end_date']]\n"
             "display(recent.tail())\n"
             "print(f\"最新完整交易日：{summary['end_date']}，收盘价：{summary['latest_close']:.2f} USD\")\n"
             "print(f\"六个月区间：{summary['start_date']} 至 {summary['end_date']}，涨跌幅：{summary['period_return']:+.2%}\")"),
        code("fig = price_volume_chart(recent)\nfig.savefig(ROOT / 'chapter01' / 'price_volume.png', dpi=180, facecolor='white')\ndisplay(Image(filename=str(ROOT / 'chapter01' / 'price_volume.png')))\nplt.close(fig)"),
        md(answer1),
    ])
    execute_notebook(ROOT / 'chapter02' / 'solution.ipynb', [
        md('# 第二章章末挑战：MSFT / TSLA / NVDA 波动比较\n\n将 AAPL 替换为 MSFT；比较三票波动，保存 Histogram 并回答长尾问题。'),
        code(SETUP),
        code("tickers = ['MSFT', 'TSLA', 'NVDA']\n"
             "prices = pd.concat({symbol: pd.read_csv(ROOT / 'data' / f'{symbol}.csv', index_col='Date', parse_dates=True)['Adj Close'] for symbol in tickers}, axis=1, join='inner')\n"
             "# 相同日期、相同复权口径；首行收益无法计算，不填充任何价格。\n"
             "returns, stats = volatility_comparison(prices)\n"
             "display(stats.style.format({'days': '{:.0f}', 'mean_daily_return': '{:+.3%}', 'daily_std': '{:.3%}', 'cumulative_return': '{:+.2%}', 'min_daily_return': '{:+.2%}', 'max_daily_return': '{:+.2%}'}))\n"
             "returns.to_csv(ROOT / 'chapter02' / 'daily_returns.csv', index_label='Date', float_format='%.12f')\n"
             "stats.to_csv(ROOT / 'chapter02' / 'volatility_summary.csv', index_label='Ticker', float_format='%.12f')\n"
             "print('日波动率从高到低：' + ' > '.join(stats.index))"),
        code("fig = returns_volatility_chart(returns, stats)\nfig.savefig(ROOT / 'chapter02' / 'returns_volatility.png', dpi=180, facecolor='white')\ndisplay(Image(filename=str(ROOT / 'chapter02' / 'returns_volatility.png')))\nplt.close(fig)"),
        code("fig = histogram_chart(returns, stats)\nfig.savefig(ROOT / 'chapter02' / 'returns_histogram.png', dpi=180, facecolor='white')\ndisplay(Image(filename=str(ROOT / 'chapter02' / 'returns_histogram.png')))\nplt.close(fig)"),
        md(answer2),
    ])
    print(json.dumps(summary, ensure_ascii=False))
    print(stats.to_string())


if __name__ == '__main__':
    build()

# Quant-Homework

[Quant-for-babies](https://github.com/ThreshoLdnnis/Quant-for-babies) 第 1–8 章章末挑战作业。**当前完成第 1、2 章，进度 2/8**；第 3–8 章待后续完成。

题目依据课程版本 [`d509024`](https://github.com/ThreshoLdnnis/Quant-for-babies/tree/d509024922291ae07aa28718e5a63aa3cc0f7207)。以下按全课程章号编号：第一阶段为 1–4 章，第二阶段为 5–8 章。

## 练习清单

| 章节 | 练习内容 | 状态 / 作业入口 |
|---|---|---|
| 1 · 什么是量化金融 | 将 AAPL 换成 TSLA，绘制近六个月价格和成交量，回答最新收盘价与区间涨跌。 | ✅ [答案与图](chapter01/README.md) · [Notebook](chapter01/solution.ipynb) |
| 2 · 你的第一个量化实验 | 将 AAPL 换成 MSFT，与 TSLA、NVDA 比较日收益波动，保存 Histogram，并解释长尾。 | ✅ [答案与图](chapter02/README.md) · [Notebook](chapter02/solution.ipynb) |
| 3 · 移动平均线策略 | 绘制 TSLA 金叉/死叉图，对比 MA5/20 与 MA10/30 买卖次数，回答金叉是否必赚。 | ⏳ 待完成 |
| 4 · 策略回测 | 比较 NVDA 策略与大盘净值、1 年/5 年最大回撤，用三句话解释回测。 | ⏳ 待完成 |
| 5 · 理解波动率 | 计算另一股票的年化波动率、加入 MSFT、画收益分布，从 5–10 票找近一年波动最高者。 | ⏳ 待完成 |
| 6 · 夏普比率与 Beta | 输出 10 只标的 Sharpe 前三，比较 JPM/NVDA 的 Beta，解释历史 Sharpe 的局限。 | ⏳ 待完成 |
| 7 · 最大回撤与仓位管理 | 用 MA10/30 比较满仓和 30% 仓位回撤，检查 60 个交易日内恢复情况，并讨论 −15% 风险约束。 | ⏳ 待完成 |
| 8 · 多标的组合与相关性 | 更换标的和样本期，输出相关热力图、波动及净值图，完成至少入门 3 项与进阶 2 项。 | ⏳ 待完成 |

## 已完成练习结果

数据快照最后完整交易日为 **2026-11-16（美国交易日）**，金额单位为美元。

- **第一章**：TSLA 收盘 **379.74 美元**；六个月有效交易区间为 **2026-05-18 至 2026-11-16**，收盘价从 **409.99** 变为 **379.74**，整体**下跌 7.38%**。
- **第二章**：2025-11-17 至 2026-11-16 的 251 条价格形成 250 条日收益率。日波动率从高到低为 **TSLA（2.872%）> NVDA（2.449%）> MSFT（2.144%）**。
- **长尾思考**：远离中心的收益表示少数交易日存在极端涨跌，需要关注尾部损失；有限样本的 Histogram 不能单独证明厚尾分布。

![第一章：价格与成交量](chapter01/price_volume.png)

![第二章：收益率 Histogram](chapter02/returns_histogram.png)

第二章的 [Histogram 高清图片](chapter02/returns_histogram.png) 已保存，可用于截图打卡或自行分享；本仓库提交不代表已发送到好友或学习群。

## 运行方式

建议 Python 3.10–3.13。已在 Python 3.13.5 上实际执行两个 Notebook 并通过测试。

```bash
git clone https://github.com/Sally-yi/Quant-Homework.git
cd Quant-Homework
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/build_homework.py
python -m unittest discover -s tests -v
```

`build_homework.py` 使用已提交的 CSV，**分析过程无需联网**；它会重新执行两个 Notebook，并导出图表、统计 CSV 和两章答案。也可直接打开各章 `solution.ipynb` 查看已保存的代码、表格与图像输出。实际验证环境版本记录在 [requirements-tested.txt](requirements-tested.txt)。

如需重新拉取**同一固定日期区间**的行情，再运行：

```bash
python scripts/download_data.py
python scripts/build_homework.py
```

下载脚本需要能访问 Yahoo Finance，会读取操作系统标准代理配置。重新下载可能因供应商历史复权调整而出现微小变化；直接运行分析则复现当前提交的数据快照。若自行修改下载区间或标的，也应同步更新本 README 的样本日期和结果。

## 数据与计算口径

- 来源：Yahoo Finance chart API。保存了 [原始响应](data/raw/)、OHLCV CSV、[来源链接/下载时间/文件 SHA-256](data/metadata.json)。
- 固定下载区间：`[2025-11-17, 2026-11-17)`；日期为美国交易所本地交易日，未包含未完成日线。
- 第一章用 `Close` 回答实际收盘价；第二章用 `Adj Close` 计算简单日收益，减少拆股和股息对比较的影响。
- 三票按共同日期对齐；不向前填充价格。原始行的排除数量写入元数据，当前三票均未排除任何行。
- `r[t] = P[t]/P[t-1] - 1`，波动为日收益样本标准差 `ddof=1`，累计收益为 `(1+r).prod()-1`。此处日波动未年化。

```text
chapter01/     第一章 Notebook、价格成交量图、答案与摘要
chapter02/     第二章 Notebook、收益率/波动图、Histogram、明细与答案
data/          三只股票的日线快照、原始响应和数据来源记录
src/           收益计算、数据校验与画图函数
scripts/       行情下载与离线重建入口
tests/         收益率、复利、日历边界与无效输入检查
```

题目来自原课程，作业代码及分析围绕挑战独立编写；课程许可见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。实验结果描述给定历史样本。

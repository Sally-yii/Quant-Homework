"""下载固定区间的真实 Yahoo 日线；默认重跑作业无需联网。"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
START = '2025-11-17'
END_EXCLUSIVE = '2026-11-17'
SYMBOLS = ['TSLA', 'MSFT', 'NVDA']


def download():
    (ROOT / 'data' / 'raw').mkdir(parents=True, exist_ok=True)
    manifest = {
        'provider': 'Yahoo Finance chart API',
        'start_inclusive': START,
        'end_exclusive': END_EXCLUSIVE,
        'retrieved_at_utc': datetime.now(timezone.utc).isoformat(),
        'date_convention': '美国交易所本地交易日；仅使用完整日线',
        'close_convention': 'Close: Yahoo 未经股息复权的收盘价（已反映拆股）；Adj Close: Yahoo 股息及拆股复权价',
        'files': {},
    }
    for symbol in SYMBOLS:
        params = urlencode({
            'period1': int(pd.Timestamp(START, tz='UTC').timestamp()),
            'period2': int(pd.Timestamp(END_EXCLUSIVE, tz='UTC').timestamp()),
            'interval': '1d', 'events': 'div,splits',
        })
        url = f'https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?{params}'
        request = Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urlopen(request, timeout=30) as response:
            raw = response.read()
        payload = json.loads(raw)
        if payload['chart'].get('error'):
            raise RuntimeError(payload['chart']['error'])
        result = payload['chart']['result'][0]
        quote = result['indicators']['quote'][0]
        dates = pd.to_datetime(result['timestamp'], unit='s', utc=True)
        dates = dates.tz_convert(result['meta']['exchangeTimezoneName']).tz_localize(None).normalize()
        df = pd.DataFrame({
            'Open': quote['open'], 'High': quote['high'], 'Low': quote['low'],
            'Close': quote['close'],
            'Adj Close': result['indicators']['adjclose'][0]['adjclose'],
            'Volume': quote['volume'],
        }, index=dates)
        df.index.name = 'Date'
        before = len(df)
        df = df.loc[(df.index >= START) & (df.index < END_EXCLUSIVE)].dropna()
        if len(df) < 200 or not df.index.is_unique or not df.index.is_monotonic_increasing:
            raise ValueError(f'{symbol}: 行情不足或日期异常')
        if (df[['Open', 'High', 'Low', 'Close', 'Adj Close']] <= 0).any().any():
            raise ValueError(f'{symbol}: 无效价格')
        if not ((df['Low'] <= df[['Open', 'Close']].min(axis=1)) &
                (df['High'] >= df[['Open', 'Close']].max(axis=1)) &
                (df['Volume'] >= 0)).all():
            raise ValueError(f'{symbol}: OHLCV 不满足价格/成交量约束')
        df['Volume'] = df['Volume'].astype('int64')
        raw_path = ROOT / 'data' / 'raw' / f'{symbol}.json'
        csv_path = ROOT / 'data' / f'{symbol}.csv'
        raw_path.write_bytes(raw)
        df.to_csv(csv_path, float_format='%.10f')
        manifest['files'][symbol] = {
            'url': url, 'currency': result['meta']['currency'],
            'exchange_timezone': result['meta']['exchangeTimezoneName'],
            'first_date': df.index[0].date().isoformat(),
            'last_date': df.index[-1].date().isoformat(), 'rows': len(df),
            'excluded_rows': before - len(df),
            'csv_sha256': hashlib.sha256(csv_path.read_bytes()).hexdigest(),
            'raw_sha256': hashlib.sha256(raw).hexdigest(),
        }
        print(f'{symbol}: {len(df)} rows, {df.index[0].date()} to {df.index[-1].date()}')
    (ROOT / 'data' / 'metadata.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    download()

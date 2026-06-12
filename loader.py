"""
智号通 - 数据加载模块 v3
支持 .xls / .csv，自动从文章数据推导每日趋势和渠道分布
"""
import pandas as pd
import numpy as np
import os
from datetime import datetime


def fix_text(text):
    """修复XLS文件中的中文编码"""
    if not isinstance(text, str) or text == '':
        return text
    if all(ord(c) < 128 for c in text):
        return text
    try:
        recovered = text.encode('utf-16-le').decode('gbk')
        printable = sum(1 for c in recovered if c.isprintable() or c in '\n\r\t ')
        if printable / max(len(recovered), 1) > 0.8:
            return recovered
    except (UnicodeEncodeError, UnicodeDecodeError):
        pass
    return text


def is_garbled(text, threshold=0.05):
    """检测文本是否含乱码"""
    if not isinstance(text, str) or len(text) == 0:
        return False
    ctrl_chars = sum(1 for c in text if ord(c) < 32 and c not in '\n\r\t')
    return ctrl_chars > len(text) * threshold


def _parse_date(date_str):
    """解析日期字符串，支持 YYYYMMDD 和 YYYY-MM-DD 格式"""
    if not date_str:
        return None
    clean = str(date_str).strip().replace('-', '').replace('/', '')
    if len(clean) == 8 and clean.isdigit():
        try:
            return pd.Timestamp(
                year=int(clean[:4]),
                month=int(clean[4:6]),
                day=int(clean[6:8])
            )
        except ValueError:
            pass
    return pd.NaT


def load_csv(filepath):
    """加载CSV格式的公众号数据"""
    df_raw = pd.read_csv(filepath, encoding='utf-8-sig')
    articles = []
    for _, row in df_raw.iterrows():
        title = str(row.get('标题', row.iloc[0] if len(row) > 0 else ''))
        readers_raw = row.get('阅读量', row.iloc[1] if len(row) > 1 else 0)
        pub_date = str(row.get('发布日期', row.iloc[2] if len(row) > 2 else ''))
        channel = str(row.get('传播渠道', row.iloc[3] if len(row) > 3 else ''))

        if is_garbled(title) or not title or title == 'nan' or title == '标题':
            continue
        try:
            readers_val = int(float(readers_raw))
        except (ValueError, TypeError):
            readers_val = 0

        articles.append({
            'title': title.strip(),
            'readers': readers_val,
            'pub_date': pub_date.strip(),
            'source_channel': channel.strip()
        })
    return pd.DataFrame(articles)


def load_xls_trend(filepath):
    """加载XLS格式的每日趋势数据"""
    df_raw = pd.read_excel(filepath, header=None, engine='xlrd')
    trend_data = []
    channel_map = {
        'lQ\x17O鱏坢o`': '公众号消息', '\x0bg薙\x08W': '朋友圈',
        'hQ钀': '全部', 'vQ諲': '其他', '\x1cd\x00N\x1cd': '搜一搜',
    }
    for idx in range(3, len(df_raw)):
        row = df_raw.iloc[idx]
        date_val = row.iloc[1]
        channel = row.iloc[2]
        readers = row.iloc[3]
        if pd.isna(date_val):
            continue
        date_str = str(date_val).replace('\x00', '')
        channel_str = fix_text(str(channel)) if isinstance(channel, str) else str(channel)
        channel_str = channel_map.get(channel_str.replace('\x00', ''), channel_str)
        try:
            readers_val = float(readers) if pd.notna(readers) else 0
        except (ValueError, TypeError):
            readers_val = 0
        trend_data.append({
            'date': date_str.strip(), 'channel': channel_str.strip(), 'readers': int(readers_val)
        })
    return pd.DataFrame(trend_data)


def load_xls_articles(filepath):
    """加载XLS格式的文章明细"""
    df_raw = pd.read_excel(filepath, header=None, engine='xlrd')
    article_data = []
    channel_map = {
        'lQ\x17O鱏坢o`': '公众号消息', '\x0bg薙\x08W': '朋友圈',
        'hQ钀': '全部', 'vQ諲': '其他', '\x1cd\x00N\x1cd': '搜一搜',
    }
    for idx in range(3, len(df_raw)):
        row = df_raw.iloc[idx]
        title = row.iloc[13]
        readers = row.iloc[14]
        pub_date = row.iloc[12]
        channel = row.iloc[11]
        if pd.isna(title):
            continue
        title_str = fix_text(str(title)) if isinstance(title, str) else str(title)
        if is_garbled(title_str):
            continue
        channel_str = fix_text(str(channel)) if isinstance(channel, str) else str(channel)
        channel_str = channel_map.get(channel_str, channel_str).replace('\x00', '')
        pub_date_str = str(pub_date).replace('\x00', '') if pd.notna(pub_date) else ''
        try:
            readers_val = float(readers) if pd.notna(readers) else 0
        except (ValueError, TypeError):
            readers_val = 0
        article_data.append({
            'title': title_str.strip(), 'readers': int(readers_val),
            'pub_date': pub_date_str.strip(), 'source_channel': channel_str.strip()
        })
    return pd.DataFrame(article_data)


def _build_daily_trend(df_articles):
    """从文章数据构建每日阅读趋势"""
    if len(df_articles) == 0:
        return pd.DataFrame()
    df = df_articles.copy()
    df['date_parsed'] = df['pub_date'].apply(_parse_date)
    df = df.dropna(subset=['date_parsed'])
    if len(df) == 0:
        return pd.DataFrame()
    daily = df.groupby('date_parsed')['readers'].sum().reset_index()
    daily.columns = ['date', 'total_readers']
    daily = daily.sort_values('date')
    return daily


def _build_channel_stats(df_articles):
    """从文章数据的传播渠道字段构建渠道统计"""
    if len(df_articles) == 0:
        return pd.DataFrame()
    channel_counts = {}
    for _, row in df_articles.iterrows():
        channels = str(row.get('source_channel', '')).replace('、', '，').replace('，', ',')
        for ch in channels.split(','):
            ch = ch.strip()
            if ch and ch != 'nan':
                channel_counts[ch] = channel_counts.get(ch, 0) + row.get('readers', 0)
    if not channel_counts:
        return pd.DataFrame()
    stats = pd.DataFrame([
        {'channel': k, 'total_readers': v, 'avg_readers': round(v / max(len(df_articles), 1), 1)}
        for k, v in channel_counts.items()
    ])
    return stats.sort_values('total_readers', ascending=False)


def _detect_file_type(filepath):
    """通过文件头魔数检测真实文件类型"""
    try:
        with open(filepath, 'rb') as f:
            header = f.read(8)
        if header[:4] == b'\xd0\xcf\x11\xe0':
            return 'xls'
        if header[:2] == b'PK':
            return 'xlsx'
        return 'csv'
    except Exception:
        return os.path.splitext(filepath)[1].lower().lstrip('.')


def load_and_process(filepath):
    """主加载函数。自动检测类型，构建完整数据结构。"""
    ftype = _detect_file_type(filepath)

    if ftype == 'csv':
        df_articles = load_csv(filepath)
        df_trend = pd.DataFrame()
    elif ftype == 'xls':
        df_trend = load_xls_trend(filepath)
        df_articles = load_xls_articles(filepath)
    else:
        try:
            df_raw = pd.read_excel(filepath, header=None, engine='openpyxl')
        except Exception:
            df_raw = pd.read_excel(filepath, header=None, engine='calamine')
        df_trend = pd.DataFrame()
        df_articles = pd.DataFrame()

    if len(df_articles) == 0:
        return _empty_result()

    # 去重
    df_unique = df_articles.groupby(['title', 'pub_date']).agg({
        'readers': 'sum',
        'source_channel': lambda x: '、'.join(sorted(set(x)))
    }).reset_index()

    # 指标
    total_readers = int(df_unique['readers'].sum())
    avg_readers = round(df_unique['readers'].mean(), 1)
    total_articles = len(df_unique)
    max_readers = int(df_unique['readers'].max())
    median_readers = round(df_unique['readers'].median(), 1)

    # 每日趋势：优先用XLS原始数据，否则从文章数据推导
    if len(df_trend) > 0:
        df_trend['date_clean'] = pd.to_datetime(df_trend['date'], errors='coerce', format='%Y-%m-%d')
        daily_total = df_trend.groupby('date_clean')['readers'].sum().reset_index()
        daily_total.columns = ['date', 'total_readers']
    else:
        daily_total = _build_daily_trend(df_articles)

    # 渠道统计：优先用XLS原始数据，否则从文章数据推导
    if len(df_trend) > 0:
        channel_stats = df_trend.groupby('channel').agg({
            'readers': ['sum', 'mean', 'count']
        }).reset_index()
        channel_stats.columns = ['channel', 'total_readers', 'avg_readers', 'days']
        channel_stats = channel_stats.sort_values('total_readers', ascending=False)
    else:
        channel_stats = _build_channel_stats(df_articles)

    # TOP文章
    top_articles = df_unique.nlargest(15, 'readers')[
        ['title', 'readers', 'pub_date', 'source_channel']
    ]

    df_unique['title_length'] = df_unique['title'].str.len()

    return {
        'df_trend': df_trend,
        'df_articles': df_articles,
        'df_articles_unique': df_unique,
        'daily_total': daily_total,
        'channel_stats': channel_stats,
        'top_articles': top_articles,
        'metrics': {
            'total_readers': total_readers,
            'avg_readers': avg_readers,
            'total_articles': total_articles,
            'max_readers': max_readers,
            'median_readers': median_readers,
        }
    }


def _empty_result():
    return {
        'df_trend': pd.DataFrame(), 'df_articles': pd.DataFrame(),
        'df_articles_unique': pd.DataFrame(), 'daily_total': pd.DataFrame(),
        'channel_stats': pd.DataFrame(), 'top_articles': pd.DataFrame(),
        'metrics': {'total_readers': 0, 'avg_readers': 0, 'total_articles': 0, 'max_readers': 0, 'median_readers': 0}
    }


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    for f in ['AIta_tendency.xls', '../2026-06-12T02-49_export.csv']:
        if os.path.exists(f):
            data = load_and_process(f)
            m = data['metrics']
            print(f"\n{f}: {m['total_articles']} articles, {m['total_readers']} reads")
            print(f"  Daily trend: {len(data['daily_total'])} days")
            print(f"  Channels: {len(data['channel_stats'])} types")
            if len(data['channel_stats']) > 0:
                for _, r in data['channel_stats'].head(5).iterrows():
                    print(f"    {r['channel']}: {r['total_readers']}")

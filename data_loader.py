"""
智号通 - 数据加载模块 v2
支持：公众号后台导出的 .xls / .csv 文件
修复中文编码问题，自动过滤乱码数据
"""
import pandas as pd
import numpy as np
import os


def fix_text(text):
    """
    修复XLS文件中的中文编码问题。
    BIFF8文件中GBK字符串被xlrd按UTF-16LE解释后产生乱码，
    通过逆向编码恢复原始中文。
    """
    if not isinstance(text, str):
        return text
    if text == '':
        return text
    if all(ord(c) < 128 for c in text):
        return text
    try:
        recovered = text.encode('utf-16-le').decode('gbk')
        printable = sum(1 for c in recovered if c.isprintable() or c in '\n\r\t ')
        quality = printable / max(len(recovered), 1)
        if quality > 0.8:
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


def load_csv(filepath):
    """加载CSV格式的公众号数据（UTF-8编码）"""
    df_raw = pd.read_csv(filepath, encoding='utf-8-sig')

    articles = []
    for _, row in df_raw.iterrows():
        title = str(row.get('标题', row.iloc[0] if len(row) > 0 else ''))
        readers_raw = row.get('阅读量', row.iloc[1] if len(row) > 1 else 0)
        pub_date = str(row.get('发布日期', row.iloc[2] if len(row) > 2 else ''))
        channel = str(row.get('传播渠道', row.iloc[3] if len(row) > 3 else ''))

        # 跳过乱码
        if is_garbled(title):
            continue
        # 跳过空标题
        if not title or title == 'nan' or title == '标题':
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
    """加载XLS格式的每日趋势数据（修复编码）"""
    df_raw = pd.read_excel(filepath, header=None, engine='xlrd')

    # 解析每日渠道阅读趋势 (Cols 0-4)
    trend_data = []
    for idx in range(3, len(df_raw)):
        row = df_raw.iloc[idx]
        date_val = row.iloc[1]
        channel = row.iloc[2]
        readers = row.iloc[3]

        if pd.isna(date_val):
            continue

        date_str = str(date_val).replace('\x00', '')
        channel_str = fix_text(str(channel)) if isinstance(channel, str) else str(channel)
        channel_str = channel_str.replace('\x00', '')

        # 渠道名称映射
        channel_map = {
            'lQ\x17O鱏坢o`': '公众号消息',
            '\x0bg薙\x08W': '朋友圈',
            'hQ钀': '全部',
            'vQ諲': '其他',
            '\x1cd\x00N\x1cd': '搜一搜',
        }
        channel_str = channel_map.get(channel_str, channel_str)

        try:
            readers_val = float(readers) if pd.notna(readers) else 0
        except (ValueError, TypeError):
            readers_val = 0

        trend_data.append({
            'date': date_str.strip(),
            'channel': channel_str.strip(),
            'readers': int(readers_val)
        })

    return pd.DataFrame(trend_data)


def load_xls_articles(filepath):
    """加载XLS格式的文章明细（修复编码）"""
    df_raw = pd.read_excel(filepath, header=None, engine='xlrd')

    article_data = []
    channel_map = {
        'lQ\x17O鱏坢o`': '公众号消息',
        '\x0bg薙\x08W': '朋友圈',
        'hQ钀': '全部',
        'vQ諲': '其他',
        '\x1cd\x00N\x1cd': '搜一搜',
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
        channel_str = channel_map.get(channel_str, channel_str)
        channel_str = channel_str.replace('\x00', '')

        pub_date_str = str(pub_date).replace('\x00', '') if pd.notna(pub_date) else ''

        try:
            readers_val = float(readers) if pd.notna(readers) else 0
        except (ValueError, TypeError):
            readers_val = 0

        article_data.append({
            'title': title_str.strip(),
            'readers': int(readers_val),
            'pub_date': pub_date_str.strip(),
            'source_channel': channel_str.strip()
        })

    return pd.DataFrame(article_data)


def _detect_file_type(filepath):
    """通过文件头魔数检测真实文件类型，不依赖扩展名"""
    try:
        with open(filepath, 'rb') as f:
            header = f.read(8)
        # OLE2 Compound Document (.xls)
        if header[:4] == b'\xd0\xcf\x11\xe0':
            return 'xls'
        # ZIP-based (.xlsx)
        if header[:2] == b'PK':
            return 'xlsx'
        # CSV: starts with BOM or text
        if header[:3] == b'\xef\xbb\xbf' or header[:2] == b'\xff\xfe':  # UTF-8/UTF-16 BOM
            return 'csv'
        # Plain text CSV (no BOM): check if starts with readable ASCII/Chinese bytes
        return 'csv'
    except Exception:
        # Fallback to extension
        ext = os.path.splitext(filepath)[1].lower()
        return ext.lstrip('.')


def load_and_process(filepath):
    """
    主加载函数。通过文件头魔数检测类型，自动选择解析器。
    """
    ftype = _detect_file_type(filepath)

    if ftype == 'csv':
        try:
            df_articles = load_csv(filepath)
        except Exception:
            df_articles = pd.DataFrame()
        df_trend = pd.DataFrame()
    else:
        # .xls or .xlsx
        try:
            if ftype == 'xls':
                df_trend = load_xls_trend(filepath)
                df_articles = load_xls_articles(filepath)
            else:
                df_raw = pd.read_excel(filepath, header=None, engine='openpyxl')
                df_trend = pd.DataFrame()  # XLSX 简化处理
                df_articles = pd.DataFrame()
        except Exception as e:
            # 最后尝试：用 calamine 引擎
            try:
                df_raw = pd.read_excel(filepath, header=None, engine='calamine')
                df_trend = pd.DataFrame()
                df_articles = pd.DataFrame()
            except Exception:
                raise ValueError(f"无法解析文件 {filepath}，文件类型检测为 {ftype}，原错误: {e}")

    if len(df_articles) == 0:
        return _empty_result()

    # 去重：同一标题合并阅读量
    df_unique = df_articles.groupby(['title', 'pub_date']).agg({
        'readers': 'sum',
        'source_channel': lambda x: '、'.join(sorted(set(x)))
    }).reset_index()

    # 计算指标
    total_readers = int(df_unique['readers'].sum())
    avg_readers = round(df_unique['readers'].mean(), 1)
    total_articles = len(df_unique)
    max_readers = int(df_unique['readers'].max())
    median_readers = round(df_unique['readers'].median(), 1)

    # 每日趋势
    if len(df_trend) > 0:
        df_trend['date_clean'] = pd.to_datetime(df_trend['date'], errors='coerce', format='%Y-%m-%d')
        daily_total = df_trend.groupby('date_clean')['readers'].sum().reset_index()
        daily_total.columns = ['date', 'total_readers']

        channel_stats = df_trend.groupby('channel').agg({
            'readers': ['sum', 'mean', 'count']
        }).reset_index()
        channel_stats.columns = ['channel', 'total_readers', 'avg_readers', 'days']
        channel_stats = channel_stats.sort_values('total_readers', ascending=False)
    else:
        daily_total = pd.DataFrame()
        channel_stats = pd.DataFrame()

    # TOP文章
    top_articles = df_unique.nlargest(10, 'readers')[
        ['title', 'readers', 'pub_date', 'source_channel']
    ]

    # 添加标题长度
    df_unique['title_length'] = df_unique['title'].str.len()

    metrics = {
        'total_readers': total_readers,
        'avg_readers': avg_readers,
        'total_articles': total_articles,
        'max_readers': max_readers,
        'median_readers': median_readers,
    }

    return {
        'df_trend': df_trend,
        'df_articles': df_articles,
        'df_articles_unique': df_unique,
        'daily_total': daily_total,
        'channel_stats': channel_stats,
        'top_articles': top_articles,
        'metrics': metrics
    }


def _empty_result():
    return {
        'df_trend': pd.DataFrame(),
        'df_articles': pd.DataFrame(),
        'df_articles_unique': pd.DataFrame(),
        'daily_total': pd.DataFrame(),
        'channel_stats': pd.DataFrame(),
        'top_articles': pd.DataFrame(),
        'metrics': {
            'total_readers': 0,
            'avg_readers': 0,
            'total_articles': 0,
            'max_readers': 0,
            'median_readers': 0,
        }
    }


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')

    for f in ['AIta_tendency.xls', '../2026-06-12T02-49_export.csv']:
        if os.path.exists(f):
            print(f"\n{'='*60}")
            print(f"Loading: {f}")
            data = load_and_process(f)
            m = data['metrics']
            print(f"  Articles: {m['total_articles']}, Total reads: {m['total_readers']}, "
                  f"Avg: {m['avg_readers']}, Max: {m['max_readers']}")
            print(f"  Top 3:")
            for _, row in data['top_articles'].head(3).iterrows():
                print(f"    [{row['readers']:>4d}] {row['title'][:60]}")

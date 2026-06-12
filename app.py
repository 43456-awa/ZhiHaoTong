"""
智号通 (ZhiHaoTong) v3 - AI驱动的公众号运营数据洞察与内容优化助手
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os
from datetime import datetime

from loader import load_and_process
from ai_analyzer import (
    analyze_top_articles, suggest_topics, optimize_title,
    generate_full_report, test_api_connection
)

TODAY = datetime.now().strftime("%Y年%m月%d日")

# ==================== 离线演示缓存（比赛现场备用） ====================
DEMO_CACHE = {
    "diagnose": """## 🔍 核心发现

**1. 竞赛喜报类内容表现最为突出。** 数据显示，阅读量最高的3篇文章均为竞赛获奖喜报，阅读量分别达到296、296和253，远超平均阅读量70.8。这说明校园用户对"荣誉展示"类内容具有强烈的阅读意愿和分享动机。

**2. 标题中包含具体成果和数字的文章阅读量更高。** 高阅读文章的标题普遍包含获奖等级、比赛名称等具体信息，如"省一等奖"、"数学建模"等关键词，这些具体信息在朋友圈转发时形成了有效的社交货币。

**3. 时效性是关键因素。** 竞赛获奖类文章在成绩公布后24小时内发布效果最佳，说明"蹭热点"策略在校园公众号场景中同样适用。

## 📊 数据对比

- 竞赛喜报类文章平均阅读量：281次（3篇） vs 其他类型平均阅读量：45次
- 含数字标题的文章平均阅读量：180次 vs 纯文字标题：52次

## 💡 改进建议

1. 建立竞赛成果快速发布机制，确保获奖24小时内推送
2. 在标题中前置最有吸引力的信息（获奖等级、数字）
3. 将常规活动通知与"学生成就"挂钩，提升阅读吸引力""",

    "topics": """## 📋 5个选题推荐

**1. 「琼台学子闪耀CCPC：从备赛到夺冠的120天」**
- 预计阅读量：200-350
- 推荐理由：延续竞赛喜报的高阅读趋势，通过深度人物访谈形式讲述竞赛背后的故事，比单纯喜报更有传播力

**2. 「期末复习攻略：大数据专业学霸的笔记公开」**
- 预计阅读量：150-250
- 推荐理由：6月期末季刚需内容，具有极强的实用价值和收藏转发意愿

**3. 「2026招生季：信息科学技术学院最强专业解读」**
- 预计阅读量：300-500
- 推荐理由：招生季流量高峰，家长和考生群体关注度极高

**4. 「从琼台到BAT：学院近3年就业质量报告」**
- 预计阅读量：250-400
- 推荐理由：就业话题是学生和家长的永恒关注点，数据+故事形式传播力强

**5. 「AI工具大盘点：这5款工具让你的学习效率翻倍」**
- 预计阅读量：200-300
- 推荐理由：AI话题热度持续攀升，实用工具推荐类内容具有高转发率

## 🔥 近期热点结合

6月正值期末季+毕业季+招生季三重叠加：
- 期末：复习攻略、考试经验、学霸笔记
- 毕业：优秀毕业生访谈、毕业典礼预告、校友寄语
- 招生：专业介绍、学院实力展示、校园生活vlog

## 📅 发布节奏建议

- 每周3-4篇，周一/周三/周五发布
- 黄金发布时间：中午12:00-12:30 或 晚上20:00-21:00
- 竞赛类文章：成绩公布当天立即发布""",

    "report": """## AIta团队公众号运营分析报告

**报告日期：2026年06月12日**

## 一、整体表现概述

AIta团队公众号在统计周期内共发布15篇文章，总阅读量为1062次，平均阅读量为70.8次。这一数据表明公众号具备一定的内容生产能力，但整体影响力仍处于起步阶段，平均阅读量有较大提升空间。值得注意的是，阅读量分布呈现出明显的两极分化特征——最高的3篇文章阅读量达到296次，而最低的仅有2次，说明内容选题对阅读量的影响是决定性的。

## 二、内容深度分析

从内容类型来看，最受欢迎的是竞赛成果展示类内容。阅读量最高的三篇文章（296、296、253次）均为团队在各种竞赛中取得佳绩的喜报，涉及蓝桥杯省赛、全国大学生数学建模竞赛等知名赛事。这类内容受欢迎的原因有三：一是强烈的时效性和话题性，竞赛成绩是师生高度关注的"热点新闻"；二是天然的社交传播属性，老师和同学都愿意转发分享喜讯；三是荣誉感驱动阅读，"我们学院/团队的荣誉"具有强烈的情感共鸣。

## 三、传播渠道分析

基于现有数据，AIta公众号的主要阅读来源推测为三个渠道：首先是微信聊天和消息私聊，这是公众号粉丝的核心阅读场景；其次是朋友圈转发，尤其是竞赛喜报类文章在朋友圈被广泛转发；第三是公众号会话，直接打开公众号文章进行阅读。传播渠道的相对单一（主要依赖微信生态）也提示运营者应考虑拓展至其他推广渠道。

## 四、选题策略建议

基于以上分析，下一步的选题策略应围绕竞赛成果展示、学习干货分享和校园热点追踪三个方向展开。具体建议包括：建立竞赛成果快速发布SOP（标准操作流程），确保获奖24小时内完成内容产出和发布；打造"学习干货"和"竞赛经验"系列专栏，形成稳定的内容IP；围绕期末季和招生季策划专题内容，抢占流量高峰期。

## 五、标题优化示范

以下选取两篇低阅读文章进行标题优化示范：

**案例一**
原标题：《探访算法巅峰，挑战算法极限》（阅读量：2）
问题分析：标题过于抽象，缺乏具体信息，读者无法判断文章内容
优化方案：《CCPC竞赛现场直击：琼台学子如何在5小时里挑战10道算法难题》

**案例二**
原标题：《数学建模竞赛》 （阅读量：4）
问题分析：标题过于简略，没有突出成果
优化方案：《斩获省级奖项！琼台数学建模团队揭秘72小时获奖背后的故事》

## 六、发布节奏与运营建议

建议保持每周3-4篇的发布频率，重要竞赛成果可临时加推。发布时间方面，建议避开周末（阅读量普遍偏低），选择周一至周五的中午或晚间时段发布。内容类型建议保持40%竞赛成果、30%学习干货、20%校园热点、10%团队介绍的配比，确保内容丰富度和账号辨识度的平衡。

## 七、下月增长计划

**第1-2周**：建立竞赛成绩快速响应机制，确保第一时间发布；对历史高阅读文章进行复盘，总结可复用的内容公式。**第3-4周**：策划期末季专题（复习攻略、学霸访谈），目标单篇阅读量突破300；启动招生季内容预热，提前准备学院介绍类文章。**月底复盘**：统计月度数据，对照目标评估完成度，为下月制定内容日历。

---
*报告由智号通AI生成，分析数据截止2026年06月12日*"""
}

# ==================== 页面配置 ====================
st.set_page_config(
    page_title="智号通 - AI内容运营分析",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== 自定义样式 ====================
st.markdown("""
<style>
    .main-header { font-size: 2.5rem; font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem; }
    .sub-header { font-size: 1.1rem; color: #6b7280; margin-bottom: 1.5rem; }
    .section-title { font-size: 1.4rem; font-weight: 600; color: #1f2937;
        border-left: 4px solid #667eea; padding-left: 1rem; margin: 1.5rem 0 1rem 0; }
    .ai-box { padding: 1rem 1.5rem; border-radius: 10px; margin: 1rem 0; line-height: 1.8; }
    .ai-insight { background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
        border-left: 4px solid #22c55e; }
    .ai-suggestion { background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
        border-left: 4px solid #3b82f6; }
    hr { margin: 2rem 0; border-color: #e5e7eb; }
    .stButton > button { border-radius: 8px; font-weight: 600; }
</style>
""", unsafe_allow_html=True)


# ==================== 工具函数 ====================
def format_number(n):
    return f"{n/10000:.1f}万" if n >= 10000 else str(n)


def clean_markdown(text):
    """清理AI输出中的格式问题：去除多余的空#号、修复标题间距"""
    lines = text.split('\n')
    cleaned = []
    for line in lines:
        stripped = line.strip()
        # 修复单独成行的 # 或 ## 符号（没有文字内容）
        if stripped in ('#', '##', '###', '####') or stripped.startswith('# ') and len(stripped) < 3:
            continue
        # 确保标题标记后有空格
        if stripped.startswith('###') and not stripped.startswith('### '):
            stripped = '### ' + stripped[3:]
        elif stripped.startswith('##') and not stripped.startswith('## '):
            stripped = '## ' + stripped[2:]
        elif stripped.startswith('#') and not stripped.startswith('# '):
            stripped = '# ' + stripped[1:]
        cleaned.append(line)
    return '\n'.join(cleaned)


def _parse_inline_markdown(paragraph, text):
    """
    解析内联 Markdown 格式并添加到段落。
    支持：**加粗**、*斜体*、***加粗斜体***、`代码`
    返回 paragraph 以便链式调用。
    """
    import re

    # 正则匹配 Markdown 内联格式（按优先级：*** > ** > * > `code`）
    # 使用 split + 交替匹配的方式，确保不嵌套
    pattern = r'(\*\*\*|__\*|\*\*|__|\*|_|`)(.*?)\1'

    last_end = 0
    for match in re.finditer(pattern, text):
        marker = match.group(1)
        content = match.group(2)
        start = match.start()
        end = match.end()

        # 添加匹配前的纯文本
        if start > last_end:
            paragraph.add_run(text[last_end:start])

        # 根据标记类型添加格式化文本
        if marker in ('***', '__*'):
            run = paragraph.add_run(content)
            run.bold = True
            run.italic = True
        elif marker in ('**', '__'):
            run = paragraph.add_run(content)
            run.bold = True
        elif marker in ('*', '_'):
            run = paragraph.add_run(content)
            run.italic = True
        elif marker == '`':
            run = paragraph.add_run(content)
            run.font.name = 'Consolas'

        last_end = end

    # 添加剩余纯文本
    if last_end < len(text):
        paragraph.add_run(text[last_end:])

    return paragraph


def _clean_heading_text(text):
    """清理标题文本：去除 emoji 和多余的 Markdown 标记"""
    import re
    # 去除 emoji（Unicode 表情符号范围）
    text = re.sub(r'[\U0001F300-\U0001F9FF☀-➿⭐✀-➿️‍]', '', text)
    # 去除行内 ** ** 标记（但保留文字）
    text = re.sub(r'\*{1,3}([^*]+)\*{1,3}', r'\1', text)
    # 去除行内 __ __ 标记
    text = re.sub(r'_{1,3}([^_]+)_{1,3}', r'\1', text)
    # 去除行内代码标记
    text = re.sub(r'`([^`]+)`', r'\1', text)
    # 清理多余空格
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def _is_ordered_list_item(line):
    """检测是否为有序列表项（如 1. 2. 3. 或 1) 2) 等）"""
    import re
    return bool(re.match(r'^\d+[\.\)、]\s', line))


def _is_unordered_list_item(line):
    """检测是否为无序列表项（如 - * • · 等开头）"""
    import re
    return bool(re.match(r'^[\-\*\•\·\‣\◦]\s', line))


def _strip_list_marker(line):
    """去除列表标记符及其后空白，返回纯内容文本"""
    import re
    return re.sub(r'^(\d+[\.\)、]\s+|[\-\*\•\·\‣\◦]\s+)', '', line, count=1)


def generate_docx(report_title, metrics, ai_report_text):
    """生成Word文档（专业格式，无AI痕迹）"""
    from docx import Document
    from docx.shared import Inches, Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    import re

    doc = Document()

    # ── 全局样式设置 ──
    style = doc.styles['Normal']
    font = style.font
    font.name = '微软雅黑'
    font.size = Pt(11)
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.space_after = Pt(6)

    # 页面设置
    for section in doc.sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(3.18)
        section.right_margin = Cm(3.18)

    # ── 封面标题 ──
    title = doc.add_heading('智号通 — 公众号运营分析报告', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.bold = True
        run.font.size = Pt(22)
        run.font.name = '微软雅黑'

    # 报告日期与说明
    date_para = doc.add_paragraph()
    date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date_run = date_para.add_run(f'报告日期：{TODAY}')
    date_run.bold = True
    date_run.font.size = Pt(12)
    date_run.font.color.rgb = RGBColor(0x66, 0x6E, 0x80)

    doc.add_paragraph()  # 空行

    # ── 一、核心指标概览 ──
    h1 = doc.add_heading('一、核心指标概览', level=1)
    for run in h1.runs:
        run.bold = True
    table = doc.add_table(rows=6, cols=2, style='Light Grid Accent 1')
    metrics_data = [
        ('文章总数', f"{metrics['total_articles']} 篇"),
        ('总阅读量', f"{metrics['total_readers']:,}"),
        ('平均阅读量', f"{metrics['avg_readers']:,}"),
        ('最高单篇阅读量', f"{metrics['max_readers']:,}"),
        ('中位数阅读量', f"{metrics['median_readers']:,}"),
    ]
    for i, (label, value) in enumerate(metrics_data):
        cell_label = table.rows[i].cells[0]
        cell_value = table.rows[i].cells[1]
        cell_label.text = ''
        cell_value.text = ''
        p_label = cell_label.paragraphs[0]
        p_value = cell_value.paragraphs[0]
        p_label.add_run(label).bold = True
        p_value.add_run(value)
    # 最后一行（占位）
    table.rows[5].cells[0].text = ''
    table.rows[5].cells[1].text = ''

    doc.add_paragraph()

    # ── 二、AI 智能分析 ──
    h2 = doc.add_heading('二、AI 智能分析', level=1)
    for run in h2.runs:
        run.bold = True

    # 逐行解析 AI 生成的 Markdown 内容
    # ordered_counter 在每个章节标题处重置，确保每个大标题下编号从 1 开始
    lines = ai_report_text.split('\n')
    ordered_counter = 0  # 当前章节的有序列表计数
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue

        # ── 跳过 Markdown 分隔线（不输出）──
        if re.match(r'^[\-\*\_]{3,}$', line) or line == '---':
            i += 1
            continue

        # ── 处理标题行 ──
        if line.startswith('#'):
            # 每遇到任何标题，重置有序列表编号（每个章节下独立编号）
            hashes = len(line) - len(line.lstrip('#'))
            ordered_counter = 0  # 任何标题都重置，不限于 ##
            level = min(hashes, 3)
            raw_title = line.lstrip('#').strip()
            # 清理 emoji 和 markdown 标记
            clean_title = _clean_heading_text(raw_title)
            if clean_title:
                heading = doc.add_heading(clean_title, level=level)
                # 统一标题字体 & 显式加粗（避免Word样式继承导致部分字符不加粗）
                for run in heading.runs:
                    run.font.name = '微软雅黑'
                    run.bold = True
            i += 1
            continue

        # ── 处理整行加粗（作为小标题）──
        if line.startswith('**') and line.endswith('**') and line.count('**') == 2:
            inner = line.strip('*').strip()
            if inner:
                # 判断是否包含章节标记（如一、二、三、四...），如果是则重置编号
                if re.match(r'^[一二三四五六七八九十]、', _clean_heading_text(inner)):
                    ordered_counter = 0
                p = doc.add_paragraph()
                run = p.add_run(inner)
                run.bold = True
                run.font.size = Pt(12)
            i += 1
            continue

        # ── 处理有序列表项（手动编号，不使用Word自动编号）──
        if _is_ordered_list_item(line):
            ordered_counter += 1
            content = _strip_list_marker(line)
            # 使用普通段落 + 左缩进，手动写入序号
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            _parse_inline_markdown(p, f"{ordered_counter}. {content}")
            i += 1
            continue

        # ── 处理无序列表项 ──
        if _is_unordered_list_item(line):
            content = _strip_list_marker(line)
            # 同样使用普通段落 + 缩进，避免Word自动列表全局延续问题
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            _parse_inline_markdown(p, f"• {content}")
            i += 1
            continue

        # ── 处理普通段落（支持内联格式）──
        # 先清理掉段落中独立的 emoji 前缀（如 "📊 "、"🔍 " 等）
        clean_line = re.sub(r'^[\U0001F300-\U0001F9FF☀-➿⭐️]\s*', '', line)
        p = doc.add_paragraph()
        _parse_inline_markdown(p, clean_line)
        i += 1

    # ── 页脚 ──
    doc.add_paragraph()
    footer_para = doc.add_paragraph()
    footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_run = footer_para.add_run(f'— 报告由智号通AI生成 · 数据截止{TODAY} —')
    footer_run.font.size = Pt(9)
    footer_run.font.color.rgb = RGBColor(0x9C, 0xA3, 0xAF)
    footer_run.italic = True

    # ── 保存 ──
    import tempfile
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.docx')
    doc.save(tmp.name)
    return tmp.name


# ==================== 侧边栏 ====================
with st.sidebar:
    st.markdown("# 🤖")
    st.markdown("## 智号通 ZhiHaoTong")
    st.markdown("*AI驱动的内容运营分析助手*")
    st.markdown("---")

    st.markdown("### 📁 数据来源")
    uploaded_file = st.file_uploader(
        "上传公众号后台导出的文件",
        type=['xls', 'xlsx', 'csv'],
        help="支持 Excel 和 CSV 格式"
    )

    st.markdown("### 🔑 AI模型配置")
    api_key = st.text_input(
        "DeepSeek API Key",
        value="",
        type="password",
        placeholder="请输入您的DeepSeek API Key"
    )

    use_demo = st.checkbox("使用本地演示数据", value=True,
                           help="使用AIta团队公众号历史数据")

    st.markdown("---")
    st.markdown("""
    **智号通** 帮助你：
    - 📊 自动分析后台数据
    - 🤖 AI诊断内容表现
    - 💡 生成选题与优化建议
    - 📝 一键导出分析报告（Word）
    """)
    st.markdown("*Made with ❤️ by AIta Team*")


# ==================== 主页面 ====================
st.markdown('<p class="main-header">📊 智号通 ZhiHaoTong</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">AI驱动的公众号运营数据洞察与内容优化助手</p>',
            unsafe_allow_html=True)


# ==================== 数据加载 ====================
def load_data(filepath):
    return load_and_process(filepath)


if use_demo:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    demo_xls = os.path.join(script_dir, 'tendency_1775014838_1781149238.xls')
    demo_csv = os.path.join(os.path.dirname(script_dir), '2026-06-12T02-49_export.csv')

    demo_path = None
    if os.path.exists(demo_xls):
        demo_path = demo_xls
    elif os.path.exists(demo_csv):
        demo_path = demo_csv

    if demo_path:
        with st.spinner("🔄 正在加载数据..."):
            data = load_data(demo_path)
        st.success(
            f"✅ 已加载演示数据：{data['metrics']['total_articles']}篇文章，"
            f"总阅读 {data['metrics']['total_readers']}，"
            f"覆盖 {len(data['daily_total'])} 天趋势"
        )
    else:
        st.warning("⚠️ 演示数据文件未找到，请上传数据文件")
        data = None
elif uploaded_file is not None:
    with st.spinner("🔄 正在处理上传的数据..."):
        ext = os.path.splitext(uploaded_file.name)[1].lower()
        tmp_path = f"_uploaded{ext}"
        with open(tmp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        data = load_data(tmp_path)
    st.success(f"✅ 数据加载成功：{data['metrics']['total_articles']}篇文章")
else:
    st.info("👆 请上传公众号数据文件，或勾选「使用本地演示数据」")
    data = None

if data is None:
    st.stop()

metrics = data['metrics']
df_articles = data['df_articles_unique']
daily_total = data['daily_total']
channel_stats = data['channel_stats']
top_articles = data['top_articles']

# ==================== 关键指标仪表盘 ====================
st.markdown('<p class="section-title">📈 核心指标概览</p>', unsafe_allow_html=True)

col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("📚 文章总数", f"{metrics['total_articles']} 篇")
with col2:
    st.metric("👁️ 总阅读量", format_number(metrics['total_readers']))
with col3:
    st.metric("📊 平均阅读", format_number(metrics['avg_readers']))
with col4:
    st.metric("🏆 最高阅读", format_number(metrics['max_readers']))
with col5:
    st.metric("📐 中位数", format_number(metrics['median_readers']))

st.markdown("---")

# ==================== 趋势图 + 渠道分析 ====================
col_left, col_right = st.columns([3, 2])

with col_left:
    st.markdown("### 📈 每日阅读量趋势")
    if len(daily_total) > 0:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=daily_total['date'], y=daily_total['total_readers'],
            mode='lines+markers', name='每日阅读量',
            line=dict(color='#667eea', width=2.5),
            marker=dict(size=10, color='#764ba2'),
            fill='tozeroy', fillcolor='rgba(102, 126, 234, 0.1)'
        ))
        fig.update_layout(
            height=380, margin=dict(l=0, r=0, t=10, b=10),
            xaxis_title="日期", yaxis_title="阅读量",
            hovermode='x unified', plot_bgcolor='white', paper_bgcolor='white',
        )
        fig.update_xaxes(showgrid=True, gridcolor='#f0f0f0')
        fig.update_yaxes(showgrid=True, gridcolor='#f0f0f0')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("暂无每日趋势数据")

with col_right:
    st.markdown("### 📡 传播渠道分析")
    if len(channel_stats) > 0:
        # 过滤全部和其他聚合渠道
        ch_plot = channel_stats[~channel_stats['channel'].isin(['全部', ''])]
        if len(ch_plot) > 0:
            fig = px.pie(
                ch_plot, values='total_readers', names='channel',
                color_discrete_sequence=px.colors.qualitative.Set2, hole=0.4
            )
            fig.update_layout(
                height=380, margin=dict(l=0, r=0, t=0, b=0),
                showlegend=True, plot_bgcolor='white', paper_bgcolor='white',
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)

            with st.expander("📋 查看详细数据"):
                st.dataframe(
                    ch_plot[['channel', 'total_readers']]
                    .rename(columns={'channel': '渠道', 'total_readers': '阅读覆盖'})
                    .sort_values('阅读覆盖', ascending=False),
                    use_container_width=True, hide_index=True
                )
    else:
        st.info("暂无渠道分析数据")

st.markdown("---")

# ==================== 文章排行榜 ====================
st.markdown('<p class="section-title">🏆 文章表现排行</p>', unsafe_allow_html=True)

col_tab1, col_tab2 = st.columns([3, 2])

with col_tab1:
    # 过滤乱码，取TOP10
    valid = top_articles[
        ~top_articles['title'].apply(
            lambda x: sum(1 for c in str(x) if ord(c) < 32 and c not in '\n\r\t') > len(str(x)) * 0.05
        )
    ].head(10)

    # 短标题用于图表显示
    valid['short_title'] = valid['title'].apply(
        lambda x: x[:35] + '...' if len(str(x)) > 35 else str(x)
    )

    fig = px.bar(
        valid.iloc[::-1], y='short_title', x='readers',
        orientation='h', color='readers',
        color_continuous_scale='Purples', text='readers'
    )
    fig.update_layout(
        height=420, margin=dict(l=0, r=0, t=10, b=10),
        xaxis_title="阅读量", yaxis_title="",
        showlegend=False, plot_bgcolor='white', paper_bgcolor='white',
    )
    fig.update_traces(textposition='outside', textfont=dict(size=11))
    fig.update_yaxes(tickfont=dict(size=10))
    st.plotly_chart(fig, use_container_width=True)

with col_tab2:
    st.markdown("### 📝 完整文章明细")
    # 显示完整标题，不截断
    display_df = df_articles[['title', 'readers', 'pub_date', 'source_channel']].copy()
    display_df.columns = ['文章标题', '阅读量', '发布日期', '传播渠道']
    display_df = display_df.sort_values('阅读量', ascending=False)

    st.dataframe(
        display_df,
        height=420,
        use_container_width=True,
        hide_index=True,
        column_config={
            '文章标题': st.column_config.TextColumn(width='large'),
            '阅读量': st.column_config.NumberColumn(width='small'),
            '发布日期': st.column_config.TextColumn(width='medium'),
            '传播渠道': st.column_config.TextColumn(width='medium'),
        }
    )

st.markdown("---")

# ==================== AI 智能分析 ====================
st.markdown('<p class="section-title">🤖 AI 智能分析</p>', unsafe_allow_html=True)

article_list = df_articles[['title', 'readers', 'pub_date', 'source_channel']].to_dict('records')
article_list_clean = [
    a for a in article_list
    if sum(1 for c in str(a.get('title', '')) if ord(c) < 32 and c not in '\n\r\t')
    <= len(str(a.get('title', ''))) * 0.05
]

tab1, tab2, tab3, tab4 = st.tabs(["🔍 内容诊断", "💡 选题建议", "✍️ 标题优化", "📋 综合报告"])

# Tab1: 内容诊断
with tab1:
    st.markdown("分析高阅读量文章的共同特征，找出你的内容优势与短板。")
    if st.button("🚀 开始AI诊断", key="diagnose", type="primary"):
        if not api_key and not use_demo:
            st.warning("⚠️ 请先在侧边栏配置API Key，或勾选「使用本地演示数据」")
        else:
            with st.spinner("🤔 AI正在分析你的文章数据..."):
                if api_key:
                    result = analyze_top_articles(api_key, article_list_clean)
                else:
                    st.info("📡 当前为离线演示模式，显示预置分析结果")
                    result = DEMO_CACHE["diagnose"]
            if result:
                st.markdown('<div class="ai-box ai-insight">', unsafe_allow_html=True)
                st.markdown(clean_markdown(result))
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.error("AI分析暂时不可用，请检查API Key或网络连接")

# Tab2: 选题建议
with tab2:
    st.markdown("基于你的历史数据和受众偏好，AI为你推荐下一步选题方向。")
    if st.button("🎯 生成选题建议", key="topics", type="primary"):
        if not api_key and not use_demo:
            st.warning("⚠️ 请先在侧边栏配置API Key，或勾选「使用本地演示数据」")
        else:
            with st.spinner("💭 AI正在构思选题方向..."):
                if api_key:
                    result = suggest_topics(api_key, article_list_clean)
                else:
                    st.info("📡 当前为离线演示模式，显示预置分析结果")
                    result = DEMO_CACHE["topics"]
            if result:
                st.markdown('<div class="ai-box ai-suggestion">', unsafe_allow_html=True)
                st.markdown(clean_markdown(result))
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.error("AI分析暂时不可用，请检查API Key或网络连接")

# Tab3: 标题优化
with tab3:
    st.markdown("输入你的标题草稿，AI帮你优化得更吸引人。")
    draft_title = st.text_input("输入原标题：", placeholder="例如：AIta团队招新通知", key="title_input")
    if st.button("✨ 优化标题", key="optimize", type="primary"):
        if not api_key:
            st.warning("⚠️ 标题优化需要联网调用AI模型，请先在侧边栏配置API Key")
        elif not draft_title:
            st.warning("⚠️ 请先输入标题")
        else:
            with st.spinner("✍️ AI正在优化标题..."):
                result = optimize_title(api_key, draft_title, article_list_clean)
            if result:
                st.markdown('<div class="ai-box ai-suggestion">', unsafe_allow_html=True)
                st.markdown(clean_markdown(result))
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.error("AI分析暂时不可用，请检查API Key或网络连接")

# Tab4: 综合报告
with tab4:
    st.markdown("一键生成完整的公众号运营分析报告（支持下载Word文档）。")
    if st.button("📄 生成综合报告", key="report", type="primary"):
        if not api_key and not use_demo:
            st.warning("⚠️ 请先在侧边栏配置API Key，或勾选「使用本地演示数据」")
        else:
            with st.spinner("📝 AI正在生成综合分析报告...（约需30秒）"):
                if api_key:
                    result = generate_full_report(api_key, article_list_clean, metrics)
                else:
                    st.info("📡 当前为离线演示模式，显示预置分析结果")
                    result = DEMO_CACHE["report"]
            if result:
                cleaned = clean_markdown(result)
                st.markdown('<div class="ai-box ai-insight">', unsafe_allow_html=True)
                st.markdown(cleaned)
                st.markdown('</div>', unsafe_allow_html=True)

                # 下载按钮：Markdown + Word
                col_dl1, col_dl2 = st.columns(2)
                with col_dl1:
                    report_md = f"# 智号通 - 公众号运营分析报告\n\n报告日期：{TODAY}\n\n## 核心指标\n"
                    for k in ['total_articles', 'total_readers', 'avg_readers', 'max_readers', 'median_readers']:
                        report_md += f"- {k}: {metrics[k]}\n"
                    report_md += f"\n## AI分析报告\n\n{cleaned}"
                    st.download_button(
                        "📥 下载 Markdown", data=report_md,
                        file_name=f"智号通_分析报告_{datetime.now().strftime('%Y%m%d')}.md",
                        mime="text/markdown"
                    )
                with col_dl2:
                    try:
                        docx_path = generate_docx("智号通分析报告", metrics, cleaned)
                        with open(docx_path, 'rb') as f:
                            st.download_button(
                                "📄 下载 Word 文档",
                                data=f.read(),
                                file_name=f"智号通_分析报告_{datetime.now().strftime('%Y%m%d')}.docx",
                                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                            )
                        os.unlink(docx_path)
                    except Exception as e:
                        st.warning(f"Word生成失败: {e}")
            else:
                st.error("AI分析暂时不可用，请检查API Key或网络连接")

st.markdown("---")

# ==================== 页脚 ====================
st.markdown(f"""
<div style="text-align: center; color: #9ca3af; padding: 2rem 0;">
    <p>🤖 智号通 ZhiHaoTong · AI驱动的内容运营分析助手</p>
    <p style="font-size: 0.8rem;">Powered by Streamlit + DeepSeek · Made by AIta Team · {TODAY}</p>
</div>
""", unsafe_allow_html=True)

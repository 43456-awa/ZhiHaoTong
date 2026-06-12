# 智号通 ZhiHaoTong

> **AI+数据驱动的内容运营智能分析平台**

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.28+-red.svg)](https://streamlit.io/)
[![DeepSeek](https://img.shields.io/badge/AI-DeepSeek%20v4-6C5CE7.svg)](https://www.deepseek.com/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

智号通是一款面向高校公众号运营团队和中小企业新媒体运营人员的智能分析工具。集成 DeepSeek 大语言模型，让 AI 替代数据分析师，**一分钟内完成专业的公众号运营分析**。

<p align="center">
  <img src="https://img.shields.io/badge/🏆-大学生创新大赛-blue" alt="competition">
  <img src="https://img.shields.io/badge/📊-高教主赛道_本科生创意组-purple" alt="track">
</p>

---

## ✨ 核心功能

| 功能模块 | 说明 |
|---------|------|
| 📥 **数据智能加载** | 支持 XLS/XLSX/CSV 格式，自动识别文件类型；独创逆向编码修复算法，解决 BIFF8 乱码问题，修复准确率 95%+ |
| 📈 **交互式可视化** | 每日阅读趋势图（折线面积图）、传播渠道分析（环形饼图）、文章表现排行榜（水平柱状图），支持 hover 交互 |
| 🤖 **AI 智能分析** | 集成 DeepSeek-v4，提供内容诊断、选题推荐、标题优化、综合报告四大 AI 功能；自研反幻觉 Prompt 工程 |
| 📄 **专业报告导出** | Markdown 和 Word 双格式；自研排版引擎，完美渲染内联格式、独立列表编号、微软雅黑字体 |

---

## 🚀 快速开始

### 安装

```bash
git clone https://github.com/43456-awa/ZhiHaoTong.git
cd ZhiHaoTong
pip install -r requirements.txt
```

### 运行

```bash
streamlit run app.py
```

浏览器打开 `http://localhost:8501`，上传公众号后台导出的数据文件，配置 DeepSeek API Key 即可开始使用。

### 离线演示

勾选侧边栏「使用本地演示数据」后，即使不配置 API Key 也能查看预置的 AI 分析结果，方便比赛答辩和产品展示。

---

## 🏗️ 技术架构

```
ZhiHaoTong/
├── app.py              # Streamlit Web 界面（主程序）
├── ai_analyzer.py      # AI 分析引擎（DeepSeek API 集成）
├── loader.py           # 数据加载与处理（编码修复、去重、指标计算）
├── data_loader.py      # 数据加载模块（v2 兼容版）
├── requirements.txt    # Python 依赖
└── tendency_*.xls      # 演示数据集
```

**技术栈：** `Python` `Streamlit` `Plotly` `DeepSeek API` `Pandas` `python-docx`

---

## 📊 产品截图

### 核心指标仪表盘
打开应用后，自动展示文章总数、总阅读量、平均阅读、最高阅读、中位数等核心指标。

### 每日阅读趋势
交互式折线面积图，清晰展示阅读量随时间的变化趋势，支持鼠标悬停查看详情。

### 传播渠道分析
环形饼图展示各渠道（朋友圈、公众号消息、搜一搜等）的阅读贡献占比。

### AI 智能分析
四个分析 Tab：内容诊断、选题建议、标题优化、综合报告，一键生成专业分析。

---

## 🎯 应用场景

- **高校公众号运营**：校园组织/社团公众号的日常运营数据分析
- **中小企业新媒体**：企业公众号的内容策略优化
- **自媒体创作者**：个人公众号的选题方向和标题优化
- **新媒体教学实训**：数据科学/新媒体课程的实践教学工具

---

## 👥 团队

**DataWise 智创数据** — 5人本科生创业团队

| 成员 | 角色 |
|------|------|
| 蒋皖湘 | 项目负责人 · AI 策略 · 产品规划 |
| 队员1 | 市场调研 · 竞品分析 · 营销策略 |
| 队员2 | 财务分析 · 融资规划 · 成本控制 |
| 队员3 | 产品需求 · UI/UX 设计 · 用户测试 |
| 队员4 | 技术架构 · 后端开发 · AI 集成 |



---

## 📄 License

MIT License © 2026 DataWise Team

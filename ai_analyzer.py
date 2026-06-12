"""
智号通 - AI智能分析模块 v2
集成DeepSeek-v4 API，提供内容诊断、选题建议、标题优化和综合报告生成

修复内容：
- 注入当前日期，防止AI编造报告日期
- 严格的反幻觉规则，禁止编造竞赛名称/奖项等级
- 提高max_tokens防止内容截断
- 标题优化时强制基于原标题改写，不得捏造
"""
import requests
from datetime import datetime

DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
MODEL_NAME = "deepseek-chat"

# 当前日期（注入到所有prompt中防止AI编造日期）
TODAY = datetime.now().strftime("%Y年%m月%d日")
TODAY_ISO = datetime.now().strftime("%Y-%m-%d")

# 全局反幻觉规则
ANTI_HALLUCINATION_RULES = f"""
⚠️ 重要事实准确性规则（必须遵守）：
1. 当前日期是{TODAY}，报告中所有日期引用必须基于此日期
2. 关于竞赛奖项：美国大学生数学建模竞赛(MCM/ICM)的奖项分为：Unsuccessful/Successful Participant/Honorable Mention/Meritorious/Finalist/Outstanding Winner，不存在"国际一等奖"这种说法
3. 蓝桥杯奖项：省赛分为省一等奖/二等奖/三等奖，国赛分为国一等奖/二等奖/三等奖/优秀奖
4. 不要编造任何不存在的奖项名称或等级
5. 如果你不确定某个事实，请标注"据推测"或"可能"，或者直接不提及
6. 禁止使用"期待A"等含义不明的缩写或代号
"""


def call_deepseek(api_key, system_prompt, user_message, max_tokens=2048, temperature=0.7):
    """调用DeepSeek API"""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "stream": False
    }
    try:
        response = requests.post(DEEPSEEK_API_URL, headers=headers, json=payload, timeout=90)
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        else:
            print(f"API Error: {response.status_code} - {response.text[:300]}")
            return None
    except requests.exceptions.Timeout:
        print("API请求超时")
        return None
    except Exception as e:
        print(f"API请求异常: {e}")
        return None


def test_api_connection(api_key):
    """测试API连接"""
    result = call_deepseek(api_key, "你是一个有用的助手。", "请回复'连接成功'", max_tokens=50)
    return result is not None


def prepare_article_summary(articles):
    """准备文章数据摘要给AI，过滤乱码"""
    if not articles:
        return "暂无数据"

    lines = []
    for i, a in enumerate(articles, 1):
        title = str(a.get('title', '无标题'))
        readers = a.get('readers', 0)
        pub_date = str(a.get('pub_date', '未知'))

        # 跳过乱码文章
        ctrl_chars = sum(1 for c in title if ord(c) < 32)
        if ctrl_chars > len(title) * 0.05:
            continue

        # 截断过长标题
        if len(title) > 60:
            title = title[:57] + "..."

        lines.append(f"{i}. [阅读{readers}] {title} （发布日{pub_date}）")

    return '\n'.join(lines[:30])


def analyze_top_articles(api_key, articles):
    """分析高阅读量文章的共同特征"""
    system_prompt = f"""你是一位资深的校园公众号内容运营专家。请基于提供的公众号文章数据，
找出高阅读量文章的共同特征和可操作的改进方向。

{ANTI_HALLUCINATION_RULES}

分析维度：
1. 话题共性：高阅读文章涉及哪些话题？为什么这些话题受欢迎？
2. 标题特征：标题长度、数字使用、情绪词、符号等技巧分析
3. 内容风格：获奖喜报、活动通知、人物报道等类型分别表现如何？
4. 改进建议：针对低阅读文章的具体优化建议"""

    user_message = f"""请分析以下公众号文章数据：

{prepare_article_summary(articles)}

请输出：
🔍 **核心发现**（3-5个关键洞察）
📊 **数据对比**（高阅读 vs 低阅读文章的区别）
💡 **改进建议**（具体可执行的优化方案）
🎯 **行动清单**（3天内可做的事情）"""

    return call_deepseek(api_key, system_prompt, user_message, max_tokens=2000, temperature=0.6)


def suggest_topics(api_key, articles):
    """基于历史数据推荐下一步选题"""
    system_prompt = f"""你是一位校园公众号内容策划专家。基于公众号的历史文章数据，
为下一步内容策划提供选题建议。

{ANTI_HALLUCINATION_RULES}

要求：
1. 推荐5个具体选题，每个包含：选题名称、预计阅读量、推荐理由
2. 考虑校园/学术类公众号的受众特点（学生、教师、潜在新生）
3. 结合当前时间（{TODAY}，正值6月期末/毕业季/招生季）
4. 选题要有差异化，避免和现有内容撞车"""

    user_message = f"""基于以下公众号历史文章数据，推荐下一步选题方向：

{prepare_article_summary(articles)}

请输出（确保每个部分完整，不要截断）：
📋 **5个选题推荐**（每个含：选题名称、推荐理由、预计阅读量）
🔥 **近期热点结合**（6月期末季/毕业季/招生季可做的内容）
📅 **发布节奏建议**（每周几篇？什么时间发？）
🎨 **内容形式创新**（除了图文，还有什么形式？）"""

    return call_deepseek(api_key, system_prompt, user_message, max_tokens=2500, temperature=0.7)


def optimize_title(api_key, draft_title, articles):
    """
    优化标题。基于原标题进行改写，绝不捏造事实。
    """
    system_prompt = f"""你是一位公众号标题优化专家。你的任务是优化用户提供的标题，让它更吸引人。

⚠️ 核心规则（违反任何一条都是错误）：
1. 必须保留原标题中的所有事实信息（获奖名称、数字、人物、事件等）
2. 不得凭空添加原标题中没有的奖项等级、名次、荣誉
3. 只能在表达方式上优化：加数字、制造悬念、使用情绪词、突出利益点
4. 如果原标题说的是"数学建模竞赛获奖"，你不能改成"斩获一等奖"——因为你不知道具体奖项等级
5. 每个优化版本控制在15-30字
6. 校园公众号风格：正式但不死板，有活力但不浮夸
7. 当前日期是{TODAY}"""

    user_message = f"""请优化以下标题，生成3个版本。

原标题：{draft_title}

历史高表现文章参考（仅参考风格，不要照搬）：
{prepare_article_summary(articles)}

请输出3个优化版本，每个注明策略类型和优化理由：
1. **悬念型**（引发好奇心）
2. **数据型**（突出数字/成就）
3. **利益型**（告诉读者他们能得到什么）"""

    return call_deepseek(api_key, system_prompt, user_message, max_tokens=1500, temperature=0.6)


def generate_full_report(api_key, articles, metrics):
    """生成完整的公众号运营分析报告"""
    system_prompt = f"""你是一位资深的校园公众号运营顾问。基于提供的数据，生成一份专业的分析报告。

{ANTI_HALLUCINATION_RULES}

报告格式要求（重要）：
1. 使用标准的 Markdown 格式，段落之间用空行分隔
2. 每个章节用 ## 二级标题（如：## 一、整体表现概述）
3. 小节用 ### 三级标题
4. 用 **加粗** 强调关键数据发现，不要在标题中使用 **
5. 列表使用标准 Markdown 列表格式（- 开头）
6. 每个部分至少3句话，用数据说话，避免空洞套话
7. 建议要具体可执行，不要写"加强运营"这类废话
8. 不要在段落开头使用 emoji 表情符号作为装饰
9. 报告日期标注为{TODAY}
10. 在报告末尾标注"分析数据截止{TODAY}" """

    metrics_text = f"""
- 文章总数：{metrics.get('total_articles', 'N/A')} 篇
- 总阅读量：{metrics.get('total_readers', 'N/A')}
- 平均阅读：{metrics.get('avg_readers', 'N/A')}
- 最高单篇阅读：{metrics.get('max_readers', 'N/A')}
- 中位数阅读：{metrics.get('median_readers', 'N/A')}
"""

    user_message = f"""请生成完整的公众号运营分析报告。

## 基本信息
- 报告日期：{TODAY}
- 分析对象：AIta团队公众号
- 数据范围：最近发布的文章

## 核心指标
{metrics_text}

## 文章明细
{prepare_article_summary(articles)}

请按照以下结构输出完整报告（每部分至少3句话，用自然段落式叙述，标题用 ## 格式）：

## 一、整体表现概述
（概述公众号整体数据表现，分析阅读量分布特征）

## 二、内容深度分析
（什么类型内容最受欢迎？高阅读文章有什么共同特征？低阅读文章的问题在哪？）

## 三、传播渠道分析
（各渠道贡献了多少阅读量？哪些渠道值得重点运营？）

## 四、选题策略建议
（下一步该写什么话题？结合当前6月毕业季/招生季的特点）

## 五、标题优化示范
（选2篇低阅读文章，展示原标题的不足，给出优化后的版本并说明改进理由）

## 六、发布节奏与运营建议
（每周发布频率、最佳发布时间、内容配比等具体建议）

## 七、下月增长计划
（一个月内分阶段的具体行动计划，每个阶段有明确目标和执行事项）

---
*报告由智号通AI生成，分析数据截止{TODAY}*"""

    return call_deepseek(api_key, system_prompt, user_message, max_tokens=3500, temperature=0.5)


if __name__ == '__main__':
    api_key = input("API Key: ").strip()
    if test_api_connection(api_key):
        print("API connection OK")
    else:
        print("API connection FAILED")

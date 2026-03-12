#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
热点新闻抓取 Skill
支持多平台热点新闻抓取，返回适合企业微信/飞书发送的 Markdown 格式消息
"""

import requests
from typing import List, Optional, Dict, Any
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== 配置区域 ====================

# 平台显示名称映射
PLATFORM_DISPLAY_NAMES = {
    'baidu': '百度热搜',
    'weibo': '微博热搜',
    'zhihu': '知乎热榜',
    'hupu': '虎扑热帖',
    'github': 'GitHub趋势',
    'sina_finance': '新浪财经',
    'shaoshupai': '少数派',
    '36kr': '36氪',
    '52pojie': '吾爱破解',
    'bilibili': 'Bilibili',
    'douban': '豆瓣',
    'tieba': '百度贴吧',
    'juejin': '掘金',
    'douyin': '抖音',
    'v2ex': 'V2EX',
    'jinritoutiao': '今日头条',
    'tenxunwang': '腾讯网',
    'stackoverflow': 'Stack Overflow',
    'hackernews': 'Hacker News',
    'eastmoney': '东方财富',
    'xueqiu': '雪球',
    'cls': '财联社',
}

# 默认抓取平台
DEFAULT_PLATFORMS = ['baidu', 'weibo', 'zhihu', 'hupu', 'github', 'sina_finance']

# API 配置
API_BASE_URL = "https://orz.ai/api/v1/dailynews/"
REQUEST_TIMEOUT = 10  # 请求超时时间（秒）


# ==================== 核心功能函数 ====================

def fetch_platform_news(platform: str, limit: int = 10) -> List[Dict[str, Any]]:
    """
    获取单个平台的新闻列表

    Args:
        platform: 平台代号
        limit: 最多返回的新闻条数

    Returns:
        新闻列表，按热度降序排列
    """
    params = {'platform': platform}
    try:
        logger.info(f"正在抓取平台: {platform}")
        resp = requests.get(API_BASE_URL, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()

        if data.get('status') == '200' and data.get('data'):
            items = data['data']
            # 按 score 降序排序（score 可能为字符串）
            items.sort(key=lambda x: int(x.get('score', 0) or 0), reverse=True)
            return items[:limit]
        else:
            logger.warning(f"平台 {platform} 返回数据异常: {data.get('msg', '未知错误')}")
            return []

    except requests.exceptions.Timeout:
        logger.error(f"请求平台 {platform} 超时")
        return []
    except requests.exceptions.RequestException as e:
        logger.error(f"请求平台 {platform} 失败: {str(e)}")
        return []
    except ValueError as e:
        logger.error(f"解析平台 {platform} 响应数据失败: {str(e)}")
        return []
    except Exception as e:
        logger.error(f"抓取平台 {platform} 时发生未知错误: {str(e)}")
        return []


def format_news_markdown(all_news: Dict[str, List[Dict[str, Any]]]) -> str:
    """
    将多个平台的新闻格式化为 Markdown 字符串

    Args:
        all_news: 平台到新闻列表的映射

    Returns:
        格式化的 Markdown 字符串
    """
    # 获取当前时间用于显示
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines = [f"# 📰 热点新闻速览  ({current_time})\n"]

    # 统计总新闻数
    total_news = sum(len(items) for items in all_news.values())
    if total_news == 0:
        lines.append("> 😢 暂无新闻数据，请稍后再试。\n")
    else:
        for platform, items in all_news.items():
            if not items:
                continue

            display_name = PLATFORM_DISPLAY_NAMES.get(platform, platform.capitalize())
            lines.append(f"## 🔥 {display_name}  ({len(items)}条)\n")

            for idx, item in enumerate(items, 1):
                title = item.get('title', '无标题').strip()
                url = item.get('url', '#')
                desc = item.get('desc', '').strip()

                # 确保标题不为空
                if not title:
                    continue

                # 格式化单条新闻
                line = f"{idx}. [{title}]({url})"
                lines.append(line)

                # 如果有描述，以引用格式显示
                if desc:
                    # 限制描述长度，避免过长
                    if len(desc) > 100:
                        desc = desc[:97] + "..."
                    lines.append(f"   > {desc}")

            lines.append("")  # 平台间空行分隔

    # 添加页脚
    lines.append("\n---")
    lines.append("📊 数据来源：[orz.ai 热点聚合](https://orz.ai)")
    lines.append("🤖 由 OpenClaw 自动抓取")

    return "\n".join(lines)


def validate_platforms(platforms: List[str]) -> List[str]:
    """
    验证并过滤无效的平台

    Args:
        platforms: 原始平台列表

    Returns:
        有效的平台列表
    """
    valid_platforms = list(PLATFORM_DISPLAY_NAMES.keys())
    filtered = []

    for p in platforms:
        p_clean = p.strip().lower()
        if p_clean in valid_platforms:
            filtered.append(p_clean)
        else:
            logger.warning(f"忽略无效平台: {p_clean}")

    if not filtered:
        logger.info("没有有效的平台，使用默认平台")
        filtered = DEFAULT_PLATFORMS.copy()

    return filtered


# ==================== OpenClaw Skill 入口函数 ====================

def run(params: Dict[str, Any]) -> Dict[str, Any]:
    """
    OpenClaw 调用的入口函数

    Args:
        params: 包含以下键的字典：
            - platform: 可选，平台代号，多个用逗号分隔（如 "baidu,weibo"）
            - limit: 可选，每个平台返回条数，默认 10，最大 20
            - debug: 可选，是否输出调试信息

    Returns:
        包含 type 和 content 的字典
    """
    try:
        # 解析参数
        platform_str = params.get('platform', '')
        limit = min(int(params.get('limit', 10)), 20)  # 限制最大20条
        debug_mode = params.get('debug', False)

        # 处理平台参数
        if platform_str:
            raw_platforms = [p.strip() for p in platform_str.split(',') if p.strip()]
            platforms = validate_platforms(raw_platforms)
        else:
            platforms = DEFAULT_PLATFORMS.copy()

        if debug_mode:
            logger.info(f"参数信息 - 请求平台: {platforms}, 限制条数: {limit}")

        # 并行抓取多个平台（为了简单起见，这里使用串行）
        # 如需并行优化，可使用 concurrent.futures
        all_news = {}
        for p in platforms:
            news = fetch_platform_news(p, limit=limit)
            if news:
                all_news[p] = news
            if debug_mode:
                logger.info(f"平台 {p} 抓取到 {len(news)} 条新闻")

        # 格式化输出
        markdown_content = format_news_markdown(all_news)

        # 检查内容长度（企业微信限制4096字节）
        content_bytes = markdown_content.encode('utf-8')
        if len(content_bytes) > 4000:  # 留一些余量
            logger.warning(f"生成内容过长 ({len(content_bytes)} 字节)，可能超出企业微信限制")

        return {
            'type': 'markdown',
            'content': markdown_content
        }

    except Exception as e:
        logger.error(f"Skill 执行失败: {str(e)}", exc_info=True)
        error_msg = f"""# ❌ 热点新闻抓取失败

> 错误信息: {str(e)}

请稍后重试或检查以下可能的问题：
- 网络连接是否正常
- 平台参数是否正确
- API 服务是否可用

---

📊 数据来源：[orz.ai 热点聚合](https://orz.ai)"""

        return {
            'type': 'markdown',
            'content': error_msg
        }


# ==================== 辅助信息函数 ====================

def get_skill_info() -> Dict[str, Any]:
    """
    返回 Skill 的元信息
    """
    return {
        'name': '热点新闻抓取',
        'version': '1.0.0',
        'description': '抓取多个平台的热点新闻，支持百度、微博、知乎、虎扑、GitHub、新浪财经等',
        'author': 'OpenClaw Team',
        'params': {
            'platform': {
                'type': 'string',
                'description': '平台代号，多个用逗号分隔，例如 "baidu,weibo,zhihu"',
                'default': ','.join(DEFAULT_PLATFORMS)
            },
            'limit': {
                'type': 'integer',
                'description': '每个平台返回的新闻条数，最大20',
                'default': 10,
                'min': 1,
                'max': 20
            },
            'debug': {
                'type': 'boolean',
                'description': '是否输出调试信息',
                'default': False
            }
        },
        'supported_platforms': list(PLATFORM_DISPLAY_NAMES.keys()),
        'example': '{"platform": "baidu,weibo,zhihu", "limit": 5}'
    }


# ==================== 测试代码 ====================

if __name__ == "__main__":
    # 测试默认参数
    print("=" * 50)
    print("测试默认参数:")
    print("=" * 50)
    result = run({})
    print(result['content'])

    # 测试指定平台
    print("\n" + "=" * 50)
    print("测试指定平台 (baidu,zhihu) 限制3条:")
    print("=" * 50)
    result = run({'platform': 'baidu,zhihu', 'limit': 3})
    print(result['content'])

    # 测试无效平台
    print("\n" + "=" * 50)
    print("测试无效平台过滤:")
    print("=" * 50)
    result = run({'platform': 'baidu,invalid_platform,weibo'})
    print(result['content'])

    # 打印 Skill 信息
    print("\n" + "=" * 50)
    print("Skill 信息:")
    print("=" * 50)
    info = get_skill_info()
    for key, value in info.items():
        print(f"{key}: {value}")
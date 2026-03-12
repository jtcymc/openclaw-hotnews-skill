---
# 固定元数据头（必须，AI 优先读取）
name: hotnews
description: 多平台热点新闻抓取并生成企业微信或飞书消息
version: 1.0.1
author: shaw
permissions: 网络访问权限（用于调用查询热点新闻）
---

# Hot News Skill

## 1. Description（技能详细说明）
当用户询问/获取指定平台热点新闻时，抓取多平台热点新闻，返回适合企业微信/飞书发送的 Markdown 格式消息

## 2. When to use
- 用户说：“热点新闻”
- 用户说：“新闻”
- 用户说：“最火热的事情”

## 3. How to use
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
DEFAULT_PLATFORMS = ['baidu', 'weibo', 'zhihu', 'hupu', 'github', 'sina_finance']
1. 从用户消息中提取核心信息：
   - 指定平台
2.整理数据并返回，格式要求：
   - 总结当前热点新闻概要放在开头，新闻要保持连接格式
   - 适合企业微信/飞书发送的 Markdown 格式消息
   - 格式要美观
   - 消息过长可以分成多条消息

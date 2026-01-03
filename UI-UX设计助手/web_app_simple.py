#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI/UX Pro Max Web Interface - 全中文界面
简单的Web界面来使用UI/UX Pro Max搜索功能
"""

import os
import sys
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import csv
import re
from pathlib import Path
from math import log
from collections import defaultdict

# 简化版BM25搜索实现
class BM25:
    def __init__(self, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.corpus = []
        self.doc_lengths = []
        self.avgdl = 0
        self.idf = {}
        self.doc_freqs = defaultdict(int)
        self.N = 0

    def tokenize(self, text):
        text = re.sub(r'[^\w\s]', ' ', str(text).lower())
        return [w for w in text.split() if len(w) > 2]

    def fit(self, documents):
        self.corpus = [self.tokenize(doc) for doc in documents]
        self.doc_lengths = [len(doc) for doc in self.corpus]
        self.avgdl = sum(self.doc_lengths) / len(self.doc_lengths) if self.doc_lengths else 0
        self.N = len(self.corpus)
        
        # 计算IDF
        for doc in self.corpus:
            seen = set()
            for word in doc:
                if word not in seen:
                    self.doc_freqs[word] += 1
                    seen.add(word)
        
        for word in self.doc_freqs:
            self.idf[word] = log((self.N - self.doc_freqs[word] + 0.5) / (self.doc_freqs[word] + 0.5) + 1)

    def get_scores(self, query):
        scores = [0] * self.N
        query_terms = self.tokenize(query)
        
        for i, doc in enumerate(self.corpus):
            score = 0
            doc_len = self.doc_lengths[i]
            
            for term in query_terms:
                if term in self.idf:
                    tf = doc.count(term)
                    if tf > 0:
                        numerator = self.idf[term] * tf * (self.k1 + 1)
                        denominator = tf + self.k1 * (1 - self.b + self.b * doc_len / self.avgdl)
                        score += numerator / denominator
            scores[i] = score
        
        return scores

# 数据配置
DATA_DIR = Path(__file__).parent / ".shared" / "ui-ux-pro-max" / "data"

CSV_CONFIG = {
    "style": {"file": "styles.csv", "name": "UI风格指南"},
    "color": {"file": "colors.csv", "name": "颜色搭配"},
    "chart": {"file": "charts.csv", "name": "图表设计"},
    "landing": {"file": "landing.csv", "name": "落地页模式"},
    "product": {"file": "products.csv", "name": "产品设计"},
    "ux": {"file": "ux-guidelines.csv", "name": "UX最佳实践"},
    "typography": {"file": "typography.csv", "name": "字体搭配"},
    "prompt": {"file": "prompts.csv", "name": "AI提示词"}
}

# 字段映射表：英文→中文
FIELD_MAPPING = {
    'STT': '序号',
    'Style Category': '设计风格类别',
    'Type': '类型',
    'Keywords': '关键词',
    'Primary Colors': '主色调',
    'Secondary Colors': '辅助色',
    'Effects & Animation': '效果与动画',
    'Best For': '最佳适用场景',
    'Do Not Use For': '不适用场景',
    'Light Mode ✓': '浅色模式支持',
    'Dark Mode ✓': '深色模式支持',
    'Performance': '性能',
    'Accessibility': '无障碍支持',
    'Mobile-Friendly': '移动端友好度',
    'Conversion-Focused': '转化率导向',
    'Framework Compatibility': '框架兼容性',
    'Era/Origin': '起源时代',
    'Complexity': '复杂度',
    'Product Type': '产品类型',
    'Primary (Hex)': '主色(十六进制)',
    'Secondary (Hex)': '辅助色(十六进制)',
    'Background (Hex)': '背景色(十六进制)',
    'Text (Hex)': '文字色(十六进制)',
    'Pattern Name': '模式名称',
    'Section Order': '区块顺序',
    'Primary CTA Placement': '主要CTA位置',
    'Color Strategy': '配色策略',
    'Data Type': '数据类型',
    'Best Chart Type': '最佳图表类型',
    'Color Guidance': '配色指导',
    'Library Recommendation': '推荐库',
    'Font Pairing Name': '字体搭配名称',
    'Category': '类别',
    'Heading Font': '标题字体',
    'Body Font': '正文字体',
    'Mood/Style Keywords': '风格关键词',
    'Best For': '最佳适用场景',
    'Google Fonts URL': 'Google Fonts链接',
    'Issue': '问题',
    'Platform': '平台',
    'Description': '描述',
    'Do': '建议',
    "Don't": '避免',
    'Severity': '严重程度',
    'AI Prompt Keywords (Copy-Paste Ready)': 'AI提示词(可直接复制)',
    'CSS/Technical Keywords': 'CSS/技术关键词',
    'Implementation Checklist': '实施清单',
    'notes': '备注'
}

# 字段值翻译映射表
VALUE_TRANSLATIONS = {
    # 设计风格类别翻译
    'Style Category': {
        'Minimalism & Swiss Style': '极简主义与瑞士风格',
        'Neumorphism': '新拟态风格',
        'Glassmorphism': '玻璃拟态风格',
        'Dark Mode': '深色模式',
        'Light Mode': '浅色模式',
        'Flat Design': '扁平化设计',
        'Material Design': 'Material设计',
        'Vintage': '复古风格',
        'Creative': '创意风格',
        'Corporate': '企业风格'
    },
    # 性能翻译
    'Performance': {
        '⚡ Excellent': '⚡ 优秀',
        'Good': '良好',
        'Fair': '一般',
        'Poor': '较差'
    },
    # 支持状态翻译
    'Support Status': {
        '✓ Full': '✓ 完全支持',
        '✓ Partial': '✓ 部分支持',
        '◐ Medium': '◐ 中等',
        '✗ None': '✗ 不支持',
        '✓ High': '✓ 高',
        '✓ Good': '✓ 好',
        '⚠ Low contrast': '⚠ 低对比度',
        '⚠ Ensure 4.5:1': '⚠ 需确保对比度4.5:1'
    },
    # 通用翻译
    'Common': {
        'General': '通用',
        'Enterprise': '企业级',
        'SaaS': 'SaaS应用',
        'Dashboard': '仪表盘',
        'Documentation': '文档',
        'Portfolio': '作品集',
        'Entertainment': '娱乐',
        'Creative': '创意',
        'Professional': '专业',
        'Modern': '现代',
        'Minimal': '简约',
        'Complex': '复杂',
        'Low': '低',
        'Medium': '中',
        'High': '高',
        'Full': '完整',
        'Partial': '部分'
    },
    # 关键词翻译
    'Keywords': {
        'Clean': '简洁',
        'simple': '简单',
        'spacious': '宽敞',
        'functional': '功能性',
        'white space': '留白',
        'high contrast': '高对比度',
        'geometric': '几何',
        'sans-serif': '无衬线',
        'grid-based': '基于网格',
        'essential': '必要',
        'Monochromatic': '单色',
        'Black': '黑色',
        'White': '白色',
        'Neutral': '中性',
        'Beige': '米色',
        'Grey': '灰色',
        'Taupe': '灰褐色',
        'Primary accent': '主强调色',
        'Subtle hover': '微妙悬停',
        'smooth transitions': '平滑过渡',
        'sharp shadows': '锐利阴影',
        'clear type hierarchy': '清晰的字体层次',
        'fast loading': '快速加载',
        'Enterprise apps': '企业应用',
        'dashboards': '仪表盘',
        'documentation sites': '文档网站',
        'SaaS platforms': 'SaaS平台',
        'professional tools': '专业工具',
        'Creative portfolios': '创意作品集',
        'entertainment': '娱乐',
        'playful brands': '有趣品牌',
        'artistic experiments': '艺术实验'
    }
}

STACK_CONFIG = {
    "html-tailwind": {"file": "stacks/html-tailwind.csv", "name": "HTML + Tailwind"},
    "react": {"file": "stacks/react.csv", "name": "React"},
    "nextjs": {"file": "stacks/nextjs.csv", "name": "Next.js"},
    "vue": {"file": "stacks/vue.csv", "name": "Vue.js"},
    "svelte": {"file": "stacks/svelte.csv", "name": "Svelte"}
}

class UIProMaxHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urlparse(self.path)
        path = parsed_url.path
        
        if path == '/' or path == '/index.html':
            self.serve_index()
        elif path == '/search':
            self.handle_search()
        else:
            self.send_error(404)

    def serve_index(self):
        html_content = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>UI/UX 设计智能助手 - 中文版</title>
    <style>
        /* 玻璃拟态CSS变量 */
        :root {
            --glass-bg: rgba(255, 255, 255, 0.25);
            --glass-border: rgba(255, 255, 255, 0.3);
            --glass-shadow: 0 8px 32px rgba(31, 38, 135, 0.15);
            --glass-backdrop: blur(10px);
            --primary-color: #3B82F6;
            --secondary-color: #60A5FA;
            --success-color: #10B981;
            --accent-color: #F97316;
            --text-primary: #1E293B;
            --text-secondary: #6B7280;
            --bg-gradient: linear-gradient(135deg, #89f7fe 0%, #66a6ff 100%);
        }
        
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
            background: var(--bg-gradient);
            min-height: 100vh;
            padding: 20px;
            color: var(--text-primary);
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: var(--glass-bg);
            backdrop-filter: var(--glass-backdrop);
            -webkit-backdrop-filter: var(--glass-backdrop);
            border: 1px solid var(--glass-border);
            border-radius: 16px;
            box-shadow: var(--glass-shadow);
            overflow: hidden;
        }
        .header {
            background: var(--glass-bg);
            backdrop-filter: var(--glass-backdrop);
            -webkit-backdrop-filter: var(--glass-backdrop);
            border-bottom: 1px solid var(--glass-border);
            color: white;
            padding: 30px;
            text-align: center;
            position: relative;
            overflow: hidden;
        }
        .header::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: linear-gradient(135deg, rgba(59, 130, 246, 0.8) 0%, rgba(100, 170, 250, 0.6) 100%);
            z-index: -1;
        }
        .header h1 { font-size: 2.5em; margin-bottom: 10px; text-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .header p { opacity: 0.95; font-size: 1.1em; text-shadow: 0 1px 2px rgba(0,0,0,0.1); }
        .content { padding: 40px; }
        
        /* 新的分步式界面样式 */
        .wizard-steps {
            display: flex;
            justify-content: center;
            margin-bottom: 30px;
            background: var(--glass-bg);
            backdrop-filter: var(--glass-backdrop);
            -webkit-backdrop-filter: var(--glass-backdrop);
            border: 1px solid var(--glass-border);
            border-radius: 16px;
            padding: 4px;
            box-shadow: var(--glass-shadow);
        }
        .step {
            flex: 1;
            padding: 12px 20px;
            text-align: center;
            background: transparent;
            border: none;
            border-radius: 12px;
            cursor: pointer;
            transition: all 0.3s ease;
            font-weight: 600;
            color: var(--text-secondary);
            position: relative;
            overflow: hidden;
        }
        .step::before {
            content: '';
            position: absolute;
            top: 50%;
            left: 50%;
            width: 0;
            height: 0;
            border-radius: 50%;
            background: rgba(59, 130, 246, 0.3);
            transform: translate(-50%, -50%);
            transition: width 0.6s, height 0.6s;
        }
        .step:hover::before {
            width: 300px;
            height: 300px;
        }
        .step.active {
            background: linear-gradient(135deg, rgba(59, 130, 246, 0.8) 0%, rgba(100, 170, 250, 0.6) 100%);
            color: white;
            box-shadow: 0 4px 16px rgba(59, 130, 246, 0.3);
        }
        .step.completed {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.8) 0%, rgba(52, 211, 153, 0.6) 100%);
            color: white;
            box-shadow: 0 4px 16px rgba(16, 185, 129, 0.3);
        }
        .step span {
            position: relative;
            z-index: 1;
        }
        
        .step-content {
            display: none;
            background: var(--glass-bg);
            backdrop-filter: var(--glass-backdrop);
            -webkit-backdrop-filter: var(--glass-backdrop);
            border: 1px solid var(--glass-border);
            border-radius: 16px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: var(--glass-shadow);
        }
        .step-content.active {
            display: block;
            animation: fadeIn 0.3s ease-in-out;
        }
        
        /* 淡入动画 */
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .category-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        .category-card {
            background: var(--glass-bg);
            backdrop-filter: var(--glass-backdrop);
            -webkit-backdrop-filter: var(--glass-backdrop);
            border: 2px solid var(--glass-border);
            border-radius: 12px;
            padding: 20px;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }
        .category-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(100, 170, 250, 0.05) 100%);
            opacity: 0;
            transition: opacity 0.3s ease;
        }
        .category-card:hover {
            border-color: var(--primary-color);
            transform: translateY(-3px);
            box-shadow: 0 8px 24px rgba(59, 130, 246, 0.25);
        }
        .category-card:hover::before {
            opacity: 1;
        }
        .category-card.selected {
            background: linear-gradient(135deg, rgba(59, 130, 246, 0.8) 0%, rgba(100, 170, 250, 0.6) 100%);
            border-color: rgba(59, 130, 246, 0.5);
            color: white;
            box-shadow: 0 8px 24px rgba(59, 130, 246, 0.3);
        }
        .category-icon {
            font-size: 2em;
            margin-bottom: 10px;
            position: relative;
            z-index: 1;
        }
        .category-name {
            font-weight: 600;
            margin-bottom: 5px;
            position: relative;
            z-index: 1;
        }
        .category-desc {
            font-size: 0.9em;
            opacity: 0.85;
            position: relative;
            z-index: 1;
        }
        
        .preset-options {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
        }
        .preset-option {
            background: var(--glass-bg);
            backdrop-filter: var(--glass-backdrop);
            -webkit-backdrop-filter: var(--glass-backdrop);
            border: 2px solid var(--glass-border);
            border-radius: 12px;
            padding: 15px;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        .preset-option:hover {
            border-color: var(--success-color);
            transform: translateY(-3px);
            box-shadow: 0 8px 24px rgba(16, 185, 129, 0.2);
        }
        .preset-option.selected {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.7) 0%, rgba(52, 211, 153, 0.5) 100%);
            border-color: rgba(16, 185, 129, 0.5);
            color: white;
            box-shadow: 0 8px 24px rgba(16, 185, 129, 0.25);
        }
        .preset-title {
            font-weight: 600;
            color: var(--text-primary);
            margin-bottom: 8px;
        }
        .preset-option.selected .preset-title {
            color: white;
        }
        .preset-desc {
            font-size: 0.9em;
            color: var(--text-secondary);
        }
        .preset-option.selected .preset-desc {
            color: rgba(255, 255, 255, 0.9);
        }
        
        .action-buttons {
            display: flex;
            gap: 15px;
            justify-content: center;
            margin-top: 30px;
            flex-wrap: wrap;
        }
        .btn {
            padding: 12px 24px;
            border: 2px solid transparent;
            border-radius: 12px;
            cursor: pointer;
            font-weight: 600;
            transition: all 0.3s ease;
            font-size: 16px;
            position: relative;
            overflow: hidden;
            background: var(--glass-bg);
            backdrop-filter: var(--glass-backdrop);
            -webkit-backdrop-filter: var(--glass-backdrop);
            color: var(--text-primary);
            box-shadow: var(--glass-shadow);
        }
        .btn::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
            transition: left 0.5s;
        }
        .btn:hover::before {
            left: 100%;
        }
        .btn:hover {
            transform: translateY(-3px);
            box-shadow: 0 12px 40px rgba(31, 38, 135, 0.25);
        }
        .btn:active {
            transform: translateY(-1px);
        }
        .btn-primary {
            background: linear-gradient(135deg, rgba(59, 130, 246, 0.8) 0%, rgba(100, 170, 250, 0.6) 100%);
            color: white;
            border-color: rgba(59, 130, 246, 0.5);
        }
        .btn-primary:hover {
            background: linear-gradient(135deg, rgba(59, 130, 246, 0.9) 0%, rgba(100, 170, 250, 0.7) 100%);
            box-shadow: 0 12px 40px rgba(59, 130, 246, 0.35);
        }
        .btn-secondary {
            background: linear-gradient(135deg, rgba(107, 114, 128, 0.7) 0%, rgba(156, 163, 175, 0.5) 100%);
            color: white;
            border-color: rgba(107, 114, 128, 0.5);
        }
        .btn-secondary:hover {
            background: linear-gradient(135deg, rgba(107, 114, 128, 0.8) 0%, rgba(156, 163, 175, 0.6) 100%);
            box-shadow: 0 12px 40px rgba(107, 114, 128, 0.35);
        }
        .btn-success {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.8) 0%, rgba(52, 211, 153, 0.6) 100%);
            color: white;
            border-color: rgba(16, 185, 129, 0.5);
        }
        .btn-success:hover {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.9) 0%, rgba(52, 211, 153, 0.7) 100%);
            box-shadow: 0 12px 40px rgba(16, 185, 129, 0.35);
        }
        
        .results { margin-top: 30px; }
        .result-item {
            background: var(--glass-bg);
            backdrop-filter: var(--glass-backdrop);
            -webkit-backdrop-filter: var(--glass-backdrop);
            border: 1px solid var(--glass-border);
            border-radius: 16px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: var(--glass-shadow);
            transition: all 0.3s ease;
        }
        .result-item:hover {
            transform: translateY(-2px);
            box-shadow: 0 12px 40px rgba(31, 38, 135, 0.2);
        }
        .result-title {
            color: var(--primary-color);
            font-size: 1.3em;
            font-weight: 700;
            margin-bottom: 15px;
            text-shadow: 0 1px 2px rgba(0,0,0,0.05);
        }
        .result-detail { margin-bottom: 10px; }
        .result-detail strong {
            color: var(--text-primary);
            display: inline-block;
            min-width: 120px;
        }
        .result-content {
            display: grid;
            grid-template-columns: 300px 1fr;
            gap: 20px;
            margin-top: 20px;
        }
        .preview-container {
            background: var(--glass-bg);
            backdrop-filter: var(--glass-backdrop);
            -webkit-backdrop-filter: var(--glass-backdrop);
            border: 1px solid var(--glass-border);
            border-radius: 12px;
            padding: 20px;
            box-shadow: var(--glass-shadow);
        }
        .details-container {
            background: var(--glass-bg);
            backdrop-filter: var(--glass-backdrop);
            -webkit-backdrop-filter: var(--glass-backdrop);
            border: 1px solid var(--glass-border);
            border-radius: 12px;
            padding: 20px;
            box-shadow: var(--glass-shadow);
        }
        .preview-section {
            margin-bottom: 20px;
        }
        .preview-section h4 {
            color: var(--text-primary);
            margin-bottom: 15px;
            font-size: 1.1em;
        }
        .color-preview {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }
        .color-swatch {
            width: 40px;
            height: 40px;
            border-radius: 8px;
            border: 2px solid white;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            cursor: pointer;
            transition: transform 0.2s;
        }
        .color-swatch:hover {
            transform: scale(1.1);
        }
        .color-swatch.secondary {
            opacity: 0.8;
        }
        .style-preview {
            background: white;
            border-radius: 8px;
            padding: 20px;
            border: 1px solid #e5e7eb;
        }
        .style-demo {
            width: 100%;
            height: 200px;
            border-radius: 12px;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            box-shadow: 0 8px 32px rgba(31, 38, 135, 0.15);
            transition: all 0.3s ease;
        }
        .style-demo:hover {
            transform: translateY(-2px);
            box-shadow: 0 12px 40px rgba(31, 38, 135, 0.25);
        }
        .demo-header {
            height: 40px;
            background: rgba(59, 130, 246, 0.8);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border-bottom: 1px solid rgba(255, 255, 255, 0.3);
        }
        .demo-content {
            flex: 1;
            background: rgba(255, 255, 255, 0.5);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            padding: 20px;
            display: flex;
            gap: 10px;
        }
        .demo-footer {
            height: 30px;
            background: rgba(255, 255, 255, 0.3);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border-top: 1px solid rgba(255, 255, 255, 0.3);
        }
        .demo-card {
            flex: 1;
            background: rgba(255, 255, 255, 0.7);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.5);
            border-radius: 8px;
            box-shadow: 0 4px 16px rgba(31, 38, 135, 0.1);
        }
        /* 风格变体 */
        .style-demo.minimal .demo-header {
            background: rgba(31, 41, 55, 0.8);
        }
        .style-demo.minimal .demo-card {
            background: rgba(243, 244, 246, 0.8);
            border: 1px solid rgba(255, 255, 255, 0.5);
        }
        .style-demo.modern .demo-header {
            background: linear-gradient(135deg, rgba(59, 130, 246, 0.8) 0%, rgba(100, 170, 250, 0.6) 100%);
        }
        .style-demo.modern .demo-card {
            background: linear-gradient(135deg, rgba(240, 249, 255, 0.8) 0%, rgba(224, 242, 254, 0.6) 100%);
            border: 1px solid rgba(186, 230, 253, 0.8);
        }
        .style-demo.vintage .demo-header {
            background: rgba(139, 69, 19, 0.8);
        }
        .style-demo.vintage .demo-card {
            background: rgba(245, 222, 179, 0.8);
            border: 1px solid rgba(210, 180, 140, 0.8);
        }
        .style-demo.creative .demo-header {
            background: linear-gradient(135deg, rgba(236, 72, 153, 0.8) 0%, rgba(249, 115, 22, 0.6) 100%);
        }
        .style-demo.creative .demo-card {
            background: linear-gradient(135deg, rgba(254, 243, 199, 0.8) 0%, rgba(253, 230, 138, 0.6) 100%);
            border: 1px solid rgba(252, 211, 77, 0.8);
        }
        .style-demo.corporate .demo-header {
            background: rgba(30, 64, 175, 0.8);
        }
        .style-demo.corporate .demo-card {
            background: rgba(219, 234, 254, 0.8);
            border: 1px solid rgba(147, 197, 253, 0.8);
        }
        /* 玻璃拟态风格特定样式 */
        .style-demo.glass .demo-header {
            background: rgba(59, 130, 246, 0.8);
            backdrop-filter: blur(15px);
            -webkit-backdrop-filter: blur(15px);
        }
        .style-demo.glass .demo-content {
            background: rgba(255, 255, 255, 0.4);
            backdrop-filter: blur(15px);
            -webkit-backdrop-filter: blur(15px);
        }
        .style-demo.glass .demo-card {
            background: rgba(255, 255, 255, 0.6);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.7);
            box-shadow: 0 8px 24px rgba(31, 38, 135, 0.1);
        }
        .style-demo.glass .demo-footer {
            background: rgba(255, 255, 255, 0.3);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
        }
        /* 新拟态风格特定样式 */
        .style-demo.neumorphism .demo-header {
            background: rgba(229, 231, 235, 0.8);
            box-shadow: inset 2px 2px 5px rgba(0,0,0,0.1), inset -2px -2px 5px rgba(255,255,255,0.7);
        }
        .style-demo.neumorphism .demo-card {
            background: rgba(229, 231, 235, 0.8);
            box-shadow: 5px 5px 10px rgba(0,0,0,0.1), -5px -5px 10px rgba(255,255,255,0.7);
            border: none;
        }
        .loading {
            text-align: center;
            padding: 40px;
            color: var(--text-secondary);
            background: var(--glass-bg);
            backdrop-filter: var(--glass-backdrop);
            -webkit-backdrop-filter: var(--glass-backdrop);
            border: 1px solid var(--glass-border);
            border-radius: 16px;
            box-shadow: var(--glass-shadow);
        }
        .spinner {
            border: 3px solid rgba(255, 255, 255, 0.3);
            border-top: 3px solid var(--primary-color);
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 20px;
            box-shadow: 0 4px 16px rgba(59, 130, 246, 0.3);
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .selection-summary {
            background: var(--glass-bg);
            backdrop-filter: var(--glass-backdrop);
            -webkit-backdrop-filter: var(--glass-backdrop);
            border: 2px solid var(--success-color);
            border-radius: 16px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: var(--glass-shadow);
        }
        .selection-summary h3 {
            color: var(--success-color);
            margin-bottom: 10px;
            text-shadow: 0 1px 2px rgba(0,0,0,0.05);
        }
        .selected-items {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }
        .selected-tag {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.8) 0%, rgba(52, 211, 153, 0.6) 100%);
            color: white;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 0.9em;
            box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2);
            transition: all 0.2s ease;
        }
        .selected-tag:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(16, 185, 129, 0.3);
        }
        
        /* 响应式设计 */
        @media (max-width: 768px) {
            body {
                padding: 10px;
            }
            .container {
                border-radius: 12px;
            }
            .content {
                padding: 20px;
            }
            .header h1 {
                font-size: 2em;
            }
            .wizard-steps {
                flex-direction: column;
                gap: 8px;
                padding: 8px;
            }
            .step {
                padding: 10px 15px;
            }
            .step-content {
                padding: 20px;
            }
            .category-grid {
                grid-template-columns: 1fr;
            }
            .preset-options {
                grid-template-columns: 1fr;
            }
            .result-content {
                grid-template-columns: 1fr;
            }
            .action-buttons {
                flex-direction: column;
                align-items: center;
            }
            .btn {
                width: 100%;
                max-width: 300px;
            }
        }
        
        @media (max-width: 480px) {
            .header {
                padding: 20px;
            }
            .header h1 {
                font-size: 1.8em;
            }
            .step-content {
                padding: 15px;
            }
            .wizard-steps {
                padding: 6px;
            }
            .step {
                padding: 8px 12px;
                font-size: 14px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h1>🎨 UI/UX 设计智能助手</h1>
                <button id="helpBtn" class="btn btn-secondary" onclick="showHelp()" style="padding: 8px 16px; font-size: 14px;">❓ 帮助</button>
            </div>
            <p>中文界面 - 让设计更简单，选择您的设计需求即可获得专业建议</p>
        </div>
        
        <!-- 使用指南弹窗 -->
        <div id="helpModal" class="modal" style="display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.5);">
            <div class="modal-content" style="background-color: white; margin: 5% auto; padding: 30px; border-radius: 12px; width: 80%; max-width: 800px; max-height: 80vh; overflow-y: auto; box-shadow: 0 10px 30px rgba(0,0,0,0.3);">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                    <h2 style="color: #374151;">📖 使用指南</h2>
                    <button class="close" onclick="closeHelp()" style="background: none; border: none; font-size: 28px; cursor: pointer; color: #6b7280;">&times;</button>
                </div>
                
                <div class="help-content">
                    <h3>🔍 工具介绍</h3>
                    <p>UI/UX设计智能助手是一个帮助您快速获取设计建议的工具，根据您选择的设计类型和具体需求，提供专业的设计指导和建议。</p>
                    
                    <h3>🚀 使用步骤</h3>
                    <ol>
                        <li><strong>选择设计类型</strong>：从8种设计类型中选择您需要的设计方向</li>
                        <li><strong>选择具体需求</strong>：根据您的设计类型，选择更具体的设计需求</li>
                        <li><strong>获取设计建议</strong>：点击"获取设计建议"按钮，系统会为您生成专业的设计建议</li>
                    </ol>
                    
                    <h3>🎯 设计类型说明</h3>
                    <ul>
                        <li><strong>UI风格</strong>：寻找合适的界面风格和设计模式</li>
                        <li><strong>颜色搭配</strong>：为产品选择合适的颜色调色板</li>
                        <li><strong>落地页设计</strong>：创建高转化率的落地页面</li>
                        <li><strong>图表设计</strong>：选择合适的数据可视化方案</li>
                        <li><strong>产品设计</strong>：整产品的设计风格指南</li>
                        <li><strong>字体搭配</strong>：选择合适的字体组合</li>
                        <li><strong>UX最佳实践</strong>：提升用户体验的设计准则</li>
                        <li><strong>AI提示词</strong>：获取AI设计提示词模板</li>
                    </ul>
                    
                    <h3>💡 使用建议</h3>
                    <ul>
                        <li>根据您的产品特点选择合适的设计类型</li>
                        <li>仔细阅读设计建议中的"最佳适用场景"和"不适用场景"</li>
                        <li>参考颜色预览和风格示意，直观了解设计效果</li>
                        <li>结合设计建议，根据实际项目需求进行调整</li>
                    </ul>
                    
                    <h3>📚 如何应用设计建议</h3>
                    <p>1. <strong>理解设计原则</strong>：仔细阅读设计建议中的设计原则和关键词</p>
                    <p>2. <strong>应用颜色方案</strong>：使用建议的主色调和辅助色</p>
                    <p>3. <strong>参考风格示意</strong>：根据风格预览调整界面布局和元素</p>
                    <p>4. <strong>遵循最佳实践</strong>：按照建议的交互和动画效果进行开发</p>
                    <p>5. <strong>进行用户测试</strong>：根据实际用户反馈进行优化</p>
                    
                    <h3>🤝 最佳实践案例</h3>
                    <p><strong>企业应用设计</strong>：选择"UI风格" → "企业级风格"，应用简洁的设计和专业的配色方案</p>
                    <p><strong>电商网站设计</strong>：选择"颜色搭配" → "电商配色"，使用高对比度和转化导向的设计</p>
                    <p><strong>数据可视化设计</strong>：选择"图表设计" → "商业数据"，使用清晰的数据可视化方案</p>
                </div>
            </div>
        </div>
        <div class="content">
            <div class="wizard-steps">
                <div class="step active" onclick="goToStep(1)"><span>1. 选择设计类型</span></div>
                <div class="step" onclick="goToStep(2)"><span>2. 选择具体需求</span></div>
                <div class="step" onclick="goToStep(3)"><span>3. 获取设计建议</span></div>
            </div>
            
            <!-- 第一步：选择设计类型 -->
            <div id="step1" class="step-content active">
                <h2 style="margin-bottom: 20px; color: var(--text-primary); text-shadow: 0 1px 2px rgba(0,0,0,0.05);">请选择您需要设计什么？</h2>
                <div class="category-grid">
                    <div class="category-card" onclick="selectCategory('style', this)">
                        <div class="category-icon">🎨</div>
                        <div class="category-name">UI风格</div>
                        <div class="category-desc">寻找合适的界面风格和设计模式</div>
                    </div>
                    <div class="category-card" onclick="selectCategory('color', this)">
                        <div class="category-icon">🌈</div>
                        <div class="category-name">颜色搭配</div>
                        <div class="category-desc">为产品选择合适的颜色调色板</div>
                    </div>
                    <div class="category-card" onclick="selectCategory('landing', this)">
                        <div class="category-icon">📄</div>
                        <div class="category-name">落地页设计</div>
                        <div class="category-desc">创建高转化率的落地页面</div>
                    </div>
                    <div class="category-card" onclick="selectCategory('chart', this)">
                        <div class="category-icon">📊</div>
                        <div class="category-name">图表设计</div>
                        <div class="category-desc">选择合适的数据可视化方案</div>
                    </div>
                    <div class="category-card" onclick="selectCategory('product', this)">
                        <div class="category-icon">📱</div>
                        <div class="category-name">产品设计</div>
                        <div class="category-desc">整产品的设计风格指南</div>
                    </div>
                    <div class="category-card" onclick="selectCategory('typography', this)">
                        <div class="category-icon">🔤</div>
                        <div class="category-name">字体搭配</div>
                        <div class="category-desc">选择合适的字体组合</div>
                    </div>
                    <div class="category-card" onclick="selectCategory('ux', this)">
                        <div class="category-icon">💡</div>
                        <div class="category-name">UX最佳实践</div>
                        <div class="category-desc">提升用户体验的设计准则</div>
                    </div>
                    <div class="category-card" onclick="selectCategory('prompt', this)">
                        <div class="category-icon">🤖</div>
                        <div class="category-name">AI提示词</div>
                        <div class="category-desc">获取AI设计提示词模板</div>
                    </div>
                </div>
            </div>
            
            <!-- 第二步：选择具体需求 -->
            <div id="step2" class="step-content">
                <h2 style="margin-bottom: 20px; color: var(--text-primary); text-shadow: 0 1px 2px rgba(0,0,0,0.05);">选择您的具体需求</h2>
                <div id="presetOptions" class="preset-options"></div>
            </div>
            
            <!-- 第三步：显示结果 -->
            <div id="step3" class="step-content">
                <div id="selectionSummary" class="selection-summary" style="display: none;"></div>
                <div id="loading" class="loading" style="display: none;">
                    <div class="spinner"></div>
                    <p>正在生成设计建议...</p>
                </div>
                <div id="results" class="results"></div>
            </div>
            
            <div class="action-buttons">
                <button id="prevBtn" class="btn btn-secondary" onclick="previousStep()" style="display: none;">上一步</button>
                <button id="nextBtn" class="btn btn-primary" onclick="nextStep()">下一步</button>
                <button id="searchBtn" class="btn btn-success" onclick="performSearch()" style="display: none;">获取设计建议</button>
                <button id="resetBtn" class="btn btn-secondary" onclick="resetWizard()">重新开始</button>
            </div>
        </div>
    </div>

    <script>
        // 全局变量
        let currentStep = 1;
        let selectedCategory = '';
        let selectedPreset = '';
        
        // 预设选项数据
        const PRESET_OPTIONS = {
            'style': [
                { id: 'modern', title: '现代简约风格', desc: '简洁、现代的设计风格' },
                { id: 'corporate', title: '企业级风格', desc: '专业、权威的企业设计' },
                { id: 'creative', title: '创意设计风格', desc: '富有创意的视觉设计' },
                { id: 'minimalist', title: '极简风格', desc: '极简主义设计理念' },
                { id: 'vibrant', title: '活力风格', desc: '色彩丰富、充满活力的设计' }
            ],
            'color': [
                { id: 'corporate', title: '企业配色', desc: '专业的企业级颜色搭配' },
                { id: 'warm', title: '暖色调', desc: '温暖、亲和的颜色方案' },
                { id: 'cool', title: '冷色调', desc: '冷静、专业的颜色方案' },
                { id: 'monochrome', title: '单色配色', desc: '优雅的单色配色方案' },
                { id: 'gradient', title: '渐变配色', desc: '现代的渐变色彩搭配' }
            ],
            'landing': [
                { id: 'saas', title: 'SaaS产品落地页', desc: '软件即服务的落地页面设计' },
                { id: 'ecommerce', title: '电商落地页', desc: '电商产品的销售落地页' },
                { id: 'leadgen', title: '线索生成页', desc: '收集潜在客户的落地页' },
                { id: 'product', title: '产品展示页', desc: '产品功能介绍落地页' },
                { id: 'event', title: '活动推广页', desc: '活动宣传的落地页面' }
            ],
            'chart': [
                { id: 'business', title: '商业数据', desc: '商业分析图表设计' },
                { id: 'analytics', title: '分析图表', desc: '数据分析和展示图表' },
                { id: 'realtime', title: '实时数据', desc: '实时监控和展示图表' },
                { id: 'comparison', title: '对比分析', desc: '数据对比和分析图表' },
                { id: 'financial', title: '财务数据', desc: '财务数据的可视化' }
            ],
            'product': [
                { id: 'mobile-app', title: '移动应用', desc: '手机APP的界面设计' },
                { id: 'web-app', title: 'Web应用', desc: '网页应用的界面设计' },
                { id: 'dashboard', title: '仪表板', desc: '数据仪表板界面设计' },
                { id: 'ecommerce', title: '电商平台', desc: '电商平台的界面设计' },
                { id: 'social', title: '社交媒体', desc: '社交应用的界面设计' }
            ],
            'typography': [
                { id: 'sans-serif', title: '无衬线字体', desc: '现代、简洁的无衬线字体' },
                { id: 'serif', title: '衬线字体', desc: '经典、优雅的衬线字体' },
                { id: 'display', title: '标题字体', desc: '适合标题的字体搭配' },
                { id: 'reading', title: '阅读字体', desc: '适合长文本的字体' },
                { id: 'brand', title: '品牌字体', desc: '体现品牌特色的字体' }
            ],
            'ux': [
                { id: 'navigation', title: '导航设计', desc: '用户友好的导航设计' },
                { id: 'forms', title: '表单设计', desc: '易用的表单界面设计' },
                { id: 'mobile', title: '移动端UX', desc: '移动设备的用户体验' },
                { id: 'accessibility', title: '无障碍设计', desc: '包容性的设计实践' },
                { id: 'microinteractions', title: '微交互', desc: '提升用户体验的微交互' }
            ],
            'prompt': [
                { id: 'ui-generation', title: 'UI界面生成', desc: '生成用户界面的AI提示词' },
                { id: 'design-system', title: '设计系统', desc: '创建设计系统的提示词' },
                { id: 'color-palette', title: '配色方案', desc: '生成颜色搭配的提示词' },
                { id: 'layout', title: '布局设计', desc: '页面布局的AI生成提示词' },
                { id: 'style-guide', title: '风格指南', desc: '设计风格指南的生成' }
            ]
        };
        
        // 类别名称映射
        const CATEGORY_NAMES = {
            'style': 'UI风格',
            'color': '颜色搭配',
            'landing': '落地页设计',
            'chart': '图表设计',
            'product': '产品设计',
            'typography': '字体搭配',
            'ux': 'UX最佳实践',
            'prompt': 'AI提示词'
        };
        
        // 选择类别函数
        function selectCategory(category, element) {
            // 清除之前的选择
            document.querySelectorAll('.category-card').forEach(card => {
                card.classList.remove('selected');
            });
            
            // 选择当前类别
            element.classList.add('selected');
            selectedCategory = category;
        }
        
        // 选择预设函数
        function selectPreset(preset, element) {
            // 清除之前的选择
            document.querySelectorAll('.preset-option').forEach(option => {
                option.classList.remove('selected');
            });
            
            // 选择当前预设
            element.classList.add('selected');
            selectedPreset = preset;
            
            // 更新按钮状态
            updateButtons();
        }
        
        // 进入指定步骤函数
        function goToStep(step) {
            if (step === 2 && !selectedCategory) {
                alert('请先选择一个设计类型！');
                return;
            }
            
            if (step === 3 && !selectedPreset) {
                alert('请先选择一个具体需求！');
                return;
            }
            
            // 隐藏当前步骤
            document.getElementById(`step${currentStep}`).classList.remove('active');
            document.querySelectorAll('.step')[currentStep - 1].classList.remove('active');
            
            // 添加完成状态
            if (currentStep < step) {
                document.querySelectorAll('.step')[currentStep - 1].classList.add('completed');
            }
            
            // 更新当前步骤
            currentStep = step;
            
            // 显示新步骤
            document.getElementById(`step${currentStep}`).classList.add('active');
            document.querySelectorAll('.step')[currentStep - 1].classList.add('active');
            
            // 根据当前步骤执行相应操作
            if (currentStep === 2) {
                loadPresetOptions();
            } else if (currentStep === 3) {
                showSelectionSummary();
            }
            
            // 更新按钮状态
            updateButtons();
        }
        
        // 下一步函数
        function nextStep() {
            if (currentStep === 1 && !selectedCategory) {
                alert('请先选择一个设计类型！');
                return;
            }
            
            if (currentStep === 2 && !selectedPreset) {
                alert('请先选择一个具体需求！');
                return;
            }
            
            goToStep(currentStep + 1);
        }
        
        // 上一步函数
        function previousStep() {
            goToStep(currentStep - 1);
        }
        
        // 更新按钮状态函数
        function updateButtons() {
            const prevBtn = document.getElementById('prevBtn');
            const nextBtn = document.getElementById('nextBtn');
            const searchBtn = document.getElementById('searchBtn');
            
            // 上一步按钮
            prevBtn.style.display = currentStep > 1 ? 'inline-block' : 'none';
            
            // 下一步按钮
            nextBtn.style.display = currentStep < 3 ? 'inline-block' : 'none';
            
            // 搜索按钮 - 在第二步和第三步都显示
            searchBtn.style.display = selectedPreset ? 'inline-block' : 'none';
        }
        
        // 加载预设选项函数
        function loadPresetOptions() {
            const options = PRESET_OPTIONS[selectedCategory] || [];
            const container = document.getElementById('presetOptions');
            
            container.innerHTML = options.map(option => `
                <div class="preset-option" onclick="selectPreset('${option.id}', this)">
                    <div class="preset-title">${option.title}</div>
                    <div class="preset-desc">${option.desc}</div>
                </div>
            `).join('');
        }
        
        // 显示选择摘要函数
        function showSelectionSummary() {
            const summary = document.getElementById('selectionSummary');
            const categoryName = CATEGORY_NAMES[selectedCategory];
            const presetName = PRESET_OPTIONS[selectedCategory]?.find(p => p.id === selectedPreset)?.title || selectedPreset;
            
            summary.innerHTML = `
                <h3>您的选择</h3>
                <div class="selected-items">
                    <span class="selected-tag">设计类型: ${categoryName}</span>
                    <span class="selected-tag">具体需求: ${presetName}</span>
                </div>
            `;
            summary.style.display = 'block';
        }
        
        // 执行搜索函数
        function performSearch() {
            // 显示加载状态
            document.getElementById('loading').style.display = 'block';
            document.getElementById('results').innerHTML = '';
            
            // 先跳转到第三步
            goToStep(3);
            
            // 构建搜索参数
            const params = new URLSearchParams({
                category: selectedCategory,
                preset: selectedPreset
            });
            
            // 发送搜索请求
            fetch(`/search?${params}`)
                .then(response => response.json())
                .then(data => {
                    displayResults(data);
                })
                .catch(error => {
                    document.getElementById('results').innerHTML = `
                        <div class="result-item">
                            <div class="result-title">搜索错误</div>
                            <div class="result-detail">抱歉，搜索过程中出现错误：${error.message}</div>
                        </div>
                    `;
                })
                .finally(() => {
                    document.getElementById('loading').style.display = 'none';
                });
        }
        
        // 生成效果预览函数
        function generatePreview(result) {
            let previewHtml = '';
            
            // 提取颜色值用于风格预览
            let allColors = [];
            let headerColor = '#4f46e5';
            let cardColor = '#e5e7eb';
            let bgColor = '#ffffff';
            
            // 收集所有颜色字段
            const colorFields = [
                { name: '主色调', key: '主色调' },
                { name: '辅助色', key: '辅助色' },
                { name: '主色(十六进制)', key: '主色(十六进制)' },
                { name: '辅助色(十六进制)', key: '辅助色(十六进制)' },
                { name: 'CTA (Hex)', key: 'CTA (Hex)' },
                { name: 'CTA (十六进制)', key: 'CTA (十六进制)' },
                { name: '背景色(十六进制)', key: '背景色(十六进制)' },
                { name: '文字色(十六进制)', key: '文字色(十六进制)' },
                { name: '边框色(十六进制)', key: '边框色(十六进制)' }
            ];
            
            // 提取颜色并设置默认值
            const extractedColors = [];
            colorFields.forEach(field => {
                if (result[field.key]) {
                    const colorRegex = /#([0-9A-Fa-f]{6})/g;
                    const colors = [...result[field.key].matchAll(colorRegex)].map(match => match[0]);
                    colors.forEach(color => {
                        extractedColors.push({ field: field.name, color: color });
                        allColors.push(color);
                    });
                }
            });
            
            // 设置风格预览颜色
            if (extractedColors.length > 0) {
                headerColor = extractedColors[0].color;
                cardColor = extractedColors.length > 1 ? extractedColors[1].color : extractedColors[0].color;
                // 查找背景色
                const bgColorItem = extractedColors.find(item => item.field.includes('背景'));
                if (bgColorItem) {
                    bgColor = bgColorItem.color;
                } else if (extractedColors.length > 2) {
                    bgColor = extractedColors[2].color;
                }
            }
            
            // 颜色预览
            if (extractedColors.length > 0) {
                previewHtml += '<div class="preview-section">';
                previewHtml += '<h4>🎨 颜色预览</h4>';
                previewHtml += '<div class="color-preview" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(60px, 1fr)); gap: 12px;">';
                
                // 分组显示颜色，带有标签
                const colorGroups = {};
                extractedColors.forEach(item => {
                    if (!colorGroups[item.field]) {
                        colorGroups[item.field] = [];
                    }
                    colorGroups[item.field].push(item.color);
                });
                
                Object.entries(colorGroups).forEach(([field, colors]) => {
                    colors.forEach(color => {
                        previewHtml += `
                            <div style="display: flex; flex-direction: column; align-items: center;">
                                <div class="color-swatch" 
                                    style="background-color: ${color}; width: 50px; height: 50px; margin-bottom: 5px; cursor: pointer;"
                                    title="${field}: ${color}"
                                    onclick="copyToClipboard('${color}')">
                                </div>
                                <div style="font-size: 0.8em; color: var(--text-secondary); text-align: center; max-width: 60px; overflow: hidden; text-overflow: ellipsis;">${color}</div>
                                <div style="font-size: 0.7em; color: var(--text-secondary); opacity: 0.8;">${field}</div>
                            </div>
                        `;
                    });
                });
                
                previewHtml += '</div></div>';
            }
            
            // 风格预览
            previewHtml += '<div class="preview-section">';
            previewHtml += '<h4>🖼️ 风格预览</h4>';
            previewHtml += '<div class="style-preview">';
            
            // 简单的风格示意
            const style = result['设计风格类别'] || result['产品类型'] || '';
            let styleClass = '';
            
            if (style.includes('简约') || style.includes('极简') || style.includes('Minimal')) {
                styleClass = 'minimal';
            } else if (style.includes('现代') || style.includes('Modern')) {
                styleClass = 'modern';
            } else if (style.includes('复古') || style.includes('Vintage')) {
                styleClass = 'vintage';
            } else if (style.includes('创意') || style.includes('Creative')) {
                styleClass = 'creative';
            } else if (style.includes('企业') || style.includes('Corporate')) {
                styleClass = 'corporate';
            } else if (style.includes('玻璃') || style.includes('Glass')) {
                styleClass = 'glass';
            } else if (style.includes('新拟态') || style.includes('Neumorphism')) {
                styleClass = 'neumorphism';
            } else if (style.includes('暖色调') || style.includes('warm')) {
                styleClass = 'vintage';
            } else if (style.includes('冷色调') || style.includes('cool')) {
                styleClass = 'modern';
            } else {
                styleClass = 'modern';
            }
            
            // 构建样式
            const demoStyles = {
                container: `background-color: ${bgColor};`,
                header: `background-color: ${headerColor};`,
                card: `background-color: ${cardColor};`
            };
            
            // 根据风格类别调整样式
            let styleSpecificStyles = '';
            if (styleClass === 'glass') {
                styleSpecificStyles = `
                    .demo-header { background: rgba(79, 70, 229, 0.8); backdrop-filter: blur(10px); }
                    .demo-content { background: rgba(255, 255, 255, 0.5); backdrop-filter: blur(10px); }
                `;
            } else if (styleClass === 'neumorphism') {
                styleSpecificStyles = `
                    .demo-header { background: #e5e7eb; box-shadow: inset 2px 2px 5px rgba(0,0,0,0.1), inset -2px -2px 5px rgba(255,255,255,0.7); }
                    .demo-card { background: #e5e7eb; box-shadow: 5px 5px 10px rgba(0,0,0,0.1), -5px -5px 10px rgba(255,255,255,0.7); border: none; }
                `;
            }
            
            previewHtml += `
                <style scoped>${styleSpecificStyles}</style>
                <div class="style-demo ${styleClass}" style="${demoStyles.container}">
                    <div class="demo-header" style="${demoStyles.header}"></div>
                    <div class="demo-content">
                        <div class="demo-card" style="${demoStyles.card}"></div>
                        <div class="demo-card" style="${demoStyles.card}; opacity: 0.8;"></div>
                        <div class="demo-card" style="${demoStyles.card}; opacity: 0.6;"></div>
                    </div>
                    <div class="demo-footer"></div>
                </div>
            `;
            
            previewHtml += '</div></div>';
            
            return previewHtml;
        }
        
        // 显示结果函数
        function displayResults(data) {
            const resultsDiv = document.getElementById('results');
            
            if (data.error) {
                resultsDiv.innerHTML = `
                    <div class="result-item">
                        <div class="result-title">错误</div>
                        <div class="result-detail">${data.error}</div>
                    </div>
                `;
                return;
            }
            
            let html = `
                <div class="result-item">
                    <div class="result-title">🎉 设计建议结果</div>
                    <div class="result-detail"><strong>设计类型:</strong> ${data.category || selectedCategory}</div>
                    <div class="result-detail"><strong>具体需求:</strong> ${data.preset || selectedPreset}</div>
                    <div class="result-detail"><strong>数据来源:</strong> ${data.file || '本地数据库'}</div>
                    <div class="result-detail"><strong>找到:</strong> ${data.count || data.results?.length || 0} 条建议</div>
                </div>
            `;
            
            if (data.results && data.results.length > 0) {
                data.results.forEach((result, index) => {
                    html += `
                        <div class="result-item">
                            <div class="result-title">📋 建议 ${index + 1}</div>
                            <div class="result-content">
                                <div class="preview-container">
                                    ${generatePreview(result)}
                                </div>
                                <div class="details-container">
                    `;
                    
                    Object.entries(result).forEach(([key, value]) => {
                        if (value && value.toString().trim() && key !== 'category' && key !== 'preset' && key !== '序号') {
                            html += `<div class="result-detail"><strong>${key}:</strong> ${value}</div>`;
                        }
                    });
                    
                    html += `
                                </div>
                            </div>
                        </div>
                    `;
                });
            } else {
                html += `
                    <div class="result-item">
                        <div class="result-title">没有找到具体建议</div>
                        <div class="result-detail">请尝试选择其他设计类型或具体需求，或者查看通用设计原则。</div>
                    </div>
                `;
            }
            
            resultsDiv.innerHTML = html;
        }
        
        // 重置函数
        function resetWizard() {
            // 重置全局变量
            currentStep = 1;
            selectedCategory = '';
            selectedPreset = '';
            
            // 重置界面
            document.querySelectorAll('.step-content').forEach(content => {
                content.classList.remove('active');
            });
            document.querySelectorAll('.step').forEach(step => {
                step.classList.remove('active', 'completed');
            });
            
            document.getElementById('step1').classList.add('active');
            document.querySelectorAll('.step')[0].classList.add('active');
            document.getElementById('results').innerHTML = '';
            document.getElementById('selectionSummary').style.display = 'none';
            
            // 更新按钮状态
            updateButtons();
        }
        
        // 显示帮助弹窗
        function showHelp() {
            document.getElementById('helpModal').style.display = 'block';
        }
        
        // 关闭帮助弹窗
        function closeHelp() {
            document.getElementById('helpModal').style.display = 'none';
        }
        
        // 点击弹窗外部关闭
        window.onclick = function(event) {
            const modal = document.getElementById('helpModal');
            if (event.target == modal) {
                modal.style.display = 'none';
            }
        }
        

        
        // 复制颜色到剪贴板
        function copyToClipboard(color) {
            navigator.clipboard.writeText(color).then(() => {
                // 创建临时提示
                const tooltip = document.createElement('div');
                tooltip.textContent = `已复制: ${color}`;
                tooltip.style.cssText = `
                    position: fixed;
                    top: 20px;
                    right: 20px;
                    background: rgba(16, 185, 129, 0.9);
                    color: white;
                    padding: 10px 16px;
                    border-radius: 8px;
                    box-shadow: 0 4px 16px rgba(16, 185, 129, 0.3);
                    z-index: 1000;
                    font-size: 14px;
                    animation: fadeInOut 2s ease-in-out;
                `;
                
                // 添加动画样式
                const style = document.createElement('style');
                style.textContent = `
                    @keyframes fadeInOut {
                        0% { opacity: 0; transform: translateY(-20px); }
                        20% { opacity: 1; transform: translateY(0); }
                        80% { opacity: 1; transform: translateY(0); }
                        100% { opacity: 0; transform: translateY(-20px); }
                    }
                `;
                document.head.appendChild(style);
                
                document.body.appendChild(tooltip);
                
                // 2秒后移除
                setTimeout(() => {
                    tooltip.remove();
                    style.remove();
                }, 2000);
            }).catch(err => {
                console.error('复制失败:', err);
            });
        }
        
        // 初始化
        updateButtons();
    </script>
</body>
</html>
        """
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html_content.encode('utf-8'))

    def translate_value(self, field_name, value):
        """翻译字段值"""
        # 先尝试字段特定翻译
        if field_name in VALUE_TRANSLATIONS:
            if value in VALUE_TRANSLATIONS[field_name]:
                return VALUE_TRANSLATIONS[field_name][value]
        
        # 再尝试通用翻译
        for key in VALUE_TRANSLATIONS['Common']:
            if key in value:
                value = value.replace(key, VALUE_TRANSLATIONS['Common'][key])
        
        # 关键词特殊处理
        if field_name == 'Keywords' or field_name == '关键词':
            for key in VALUE_TRANSLATIONS['Keywords']:
                if key in value:
                    value = value.replace(key, VALUE_TRANSLATIONS['Keywords'][key])
        
        return value
    
    def handle_search(self):
        parsed_url = urlparse(self.path)
        params = parse_qs(parsed_url.query)
        
        category = params.get('category', [''])[0]
        preset = params.get('preset', [''])[0]
        
        if not category:
            self.send_json_response({'error': '请选择设计类型'})
            return
        
        try:
            result = self.perform_chinese_search(category, preset)
            self.send_json_response(result)
            
        except Exception as e:
            self.send_json_response({'error': f'搜索错误: {str(e)}'})
    
    def perform_chinese_search(self, category, preset):
        """执行中文搜索逻辑"""
        if category not in CSV_CONFIG:
            return {'error': f'未知的设计类型: {category}', 'category': category, 'preset': preset}
        
        # 构建搜索查询
        search_query = f"{category} {preset}"
        
        # 获取数据文件路径
        config = CSV_CONFIG[category]
        data_file = DATA_DIR / config["file"]
        
        if not data_file.exists():
            return {'error': f'数据文件不存在: {data_file}', 'category': category, 'preset': preset}
        
        # 读取CSV文件
        results = []
        try:
            with open(data_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # 构建搜索文本
                    search_text = ' '.join([str(v) for v in row.values() if v])
                    
                    # 简单的关键词匹配
                    if preset and preset.lower() in search_text.lower():
                        # 将英文字段名转换为中文，并翻译字段值
                        chinese_row = {}
                        for key, value in row.items():
                            chinese_key = FIELD_MAPPING.get(key, key)
                            translated_value = self.translate_value(key, value)
                            chinese_row[chinese_key] = translated_value
                        results.append(chinese_row)
                    elif category.lower() in search_text.lower():
                        # 将英文字段名转换为中文，并翻译字段值
                        chinese_row = {}
                        for key, value in row.items():
                            chinese_key = FIELD_MAPPING.get(key, key)
                            translated_value = self.translate_value(key, value)
                            chinese_row[chinese_key] = translated_value
                        results.append(chinese_row)
                    
                    # 限制结果数量
                    if len(results) >= 3:
                        break
            
            # 如果没有找到精确匹配，尝试模糊匹配
            if not results:
                with open(data_file, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        search_text = ' '.join([str(v) for v in row.values() if v])
                        
                        # 包含任何相关关键词
                        keywords = self.get_category_keywords(category, preset)
                        for keyword in keywords:
                            if keyword.lower() in search_text.lower():
                                # 将英文字段名转换为中文，并翻译字段值
                                chinese_row = {}
                                for key, value in row.items():
                                    chinese_key = FIELD_MAPPING.get(key, key)
                                    translated_value = self.translate_value(key, value)
                                    chinese_row[chinese_key] = translated_value
                                results.append(chinese_row)
                                break
                        
                        if len(results) >= 3:
                            break
            
            # 如果还是没有结果，返回一些示例数据
            if not results:
                results = self.get_fallback_data(category)
                # 将英文字段名转换为中文，并翻译字段值
                for i, result in enumerate(results):
                    chinese_row = {}
                    for key, value in result.items():
                        chinese_key = FIELD_MAPPING.get(key, key)
                        translated_value = self.translate_value(key, value)
                        chinese_row[chinese_key] = translated_value
                    results[i] = chinese_row
            
        except Exception as e:
            return {'error': f'读取数据文件失败: {str(e)}', 'category': category, 'preset': preset}
        
        return {
            'category': category,
            'preset': preset,
            'query': search_query,
            'file': config["file"],
            'count': len(results),
            'results': results
        }
    
    def get_category_keywords(self, category, preset):
        """获取类别的相关关键词"""
        keyword_map = {
            'style': ['modern', 'minimalist', 'corporate', 'creative', 'design', 'ui', 'interface'],
            'color': ['color', 'palette', 'scheme', 'hue', 'primary', 'secondary', 'background'],
            'landing': ['landing', 'page', 'conversion', 'cta', 'hero', 'section'],
            'chart': ['chart', 'graph', 'data', 'visualization', 'bar', 'line', 'pie'],
            'product': ['app', 'application', 'mobile', 'web', 'dashboard', 'ecommerce'],
            'typography': ['font', 'typeface', 'text', 'heading', 'body', 'pairing'],
            'ux': ['user', 'experience', 'usability', 'navigation', 'interaction', 'design'],
            'prompt': ['prompt', 'ai', 'generation', 'template', 'input', 'instruction']
        }
        
        base_keywords = keyword_map.get(category, [])
        
        # 根据预设添加特定关键词
        preset_keywords = {
            'modern': ['modern', 'contemporary', 'clean'],
            'corporate': ['business', 'professional', 'enterprise'],
            'creative': ['creative', 'artistic', 'unique'],
            'minimalist': ['minimal', 'simple', 'clean'],
            'vibrant': ['colorful', 'bright', 'energetic'],
            'saas': ['saas', 'software', 'cloud'],
            'ecommerce': ['shop', 'store', 'retail'],
            'mobile': ['mobile', 'phone', 'app'],
            'dark': ['dark', 'night', 'black'],
            'light': ['light', 'bright', 'white']
        }
        
        return base_keywords + preset_keywords.get(preset, [])
    
    def get_fallback_data(self, category):
        """获取备用数据，当没有找到匹配结果时使用"""
        fallback_data = {
            'style': [
                {
                    'Style Category': '现代简约',
                    'Type': 'UI界面风格',
                    'Keywords': '现代 简约 clean minimal',
                    'Best For': '企业级应用、产品展示页面',
                    'Primary Colors': '白色背景，蓝色主色调，灰色文字',
                    'Complexity': '中等'
                }
            ],
            'color': [
                {
                    'Product Type': '企业应用',
                    'Keywords': '企业 商务 专业',
                    'Primary (Hex)': '#2563eb',
                    'Secondary (Hex)': '#64748b',
                    'Background (Hex)': '#ffffff',
                    'Text (Hex)': '#1e293b'
                }
            ],
            'landing': [
                {
                    'Pattern Name': '现代SaaS落地页',
                    'Keywords': 'saas 软件 现代',
                    'Section Order': 'Hero, 特性, 定价, 客户案例, CTA',
                    'Primary CTA Placement': '首屏中心位置',
                    'Color Strategy': '蓝色系专业配色'
                }
            ],
            'chart': [
                {
                    'Data Type': '业务数据',
                    'Keywords': '业务 分析 dashboard',
                    'Best Chart Type': '柱状图 + 折线图组合',
                    'Color Guidance': '使用品牌色作为主色，灰色作为辅助色',
                    'Library Recommendation': 'Chart.js 或 D3.js'
                }
            ],
            'product': [
                {
                    'Product Type': 'Web应用',
                    'Keywords': 'web 应用 dashboard',
                    'Primary Style Recommendation': '现代简洁的Material Design风格',
                    'Landing Page Pattern': '特性展示 + 用户评价',
                    'Color Palette Focus': '蓝色系，体现专业和信任'
                }
            ],
            'typography': [
                {
                    'Font Pairing Name': '现代无衬线组合',
                    'Category': 'Sans-serif',
                    'Heading Font': 'Inter',
                    'Body Font': 'Inter',
                    'Mood/Style Keywords': '现代 清晰 专业',
                    'Best For': 'Web应用和数字产品',
                    'Google Fonts URL': 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap'
                }
            ],
            'ux': [
                {
                    'Category': '导航设计',
                    'Issue': '导航不清晰',
                    'Platform': 'Web',
                    'Description': '用户难以找到所需功能',
                    'Do': '使用清晰的标签和逻辑分组',
                    "Don't": '使用模糊或技术性术语',
                    'Severity': '高'
                }
            ],
            'prompt': [
                {
                    'Style Category': 'UI界面生成',
                    'AI Prompt Keywords (Copy-Paste Ready)': '设计一个现代简约的登录界面，包含用户名和密码输入框，使用蓝色作为主色调',
                    'CSS/Technical Keywords': 'form, input, button, modern, clean',
                    'Implementation Checklist': '1. 使用语义化HTML标签 2. 添加适当的输入验证 3. 确保无障碍访问'
                }
            ]
        }
        
        return fallback_data.get(category, [])
    
    def send_json_response(self, data):
        self.send_response(200)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def log_message(self, format, *args):
        # 减少日志输出
        pass

def run_server(port=8000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, UIProMaxHandler)
    print(f"🚀 UI/UX Pro Max Web界面启动成功！")
    print(f"📱 访问地址: http://localhost:{port}")
    print(f"🎨 本地UI/UX设计智能工具包已就绪")
    print(f"按 Ctrl+C 停止服务器")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 服务器已停止")
        httpd.shutdown()

if __name__ == '__main__':
    run_server()
// BM25搜索算法实现
class BM25 {
    constructor(k1 = 1.5, b = 0.75) {
        this.k1 = k1;
        this.b = b;
        this.corpus = [];
        this.doc_lengths = [];
        this.avgdl = 0;
        this.idf = {};
        this.doc_freqs = new Map();
        this.N = 0;
    }

    tokenize(text) {
        text = text.replace(/[^\w\s]/g, ' ').toLowerCase();
        return text.split(/\s+/).filter(w => w.length > 2);
    }

    fit(documents) {
        this.corpus = documents.map(doc => this.tokenize(doc));
        this.doc_lengths = this.corpus.map(doc => doc.length);
        this.avgdl = this.doc_lengths.reduce((sum, len) => sum + len, 0) / this.doc_lengths.length || 0;
        this.N = this.corpus.length;
        
        // 计算IDF
        for (const doc of this.corpus) {
            const seen = new Set();
            for (const word of doc) {
                if (!seen.has(word)) {
                    this.doc_freqs.set(word, (this.doc_freqs.get(word) || 0) + 1);
                    seen.add(word);
                }
            }
        }
        
        for (const [word, freq] of this.doc_freqs) {
            this.idf[word] = Math.log((this.N - freq + 0.5) / (freq + 0.5) + 1);
        }
    }

    get_scores(query) {
        const scores = Array(this.N).fill(0);
        const query_terms = this.tokenize(query);
        
        for (let i = 0; i < this.N; i++) {
            let score = 0;
            const doc = this.corpus[i];
            const doc_len = this.doc_lengths[i];
            
            for (const term of query_terms) {
                if (this.idf[term]) {
                    const tf = doc.filter(w => w === term).length;
                    if (tf > 0) {
                        const numerator = this.idf[term] * tf * (this.k1 + 1);
                        const denominator = tf + this.k1 * (1 - this.b + this.b * doc_len / this.avgdl);
                        score += numerator / denominator;
                    }
                }
            }
            scores[i] = score;
        }
        
        return scores;
    }
}

// 数据配置
const CSV_CONFIG = {
    "style": {"file": "styles.json", "name": "UI风格指南"},
    "color": {"file": "colors.json", "name": "颜色搭配"},
    "chart": {"file": "charts.json", "name": "图表设计"},
    "landing": {"file": "landing.json", "name": "落地页模式"},
    "product": {"file": "products.json", "name": "产品设计"},
    "ux": {"file": "ux-guidelines.json", "name": "UX最佳实践"},
    "typography": {"file": "typography.json", "name": "字体搭配"},
    "prompt": {"file": "prompts.json", "name": "AI提示词"}
};

// 字段映射表：英文→中文
const FIELD_MAPPING = {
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
};

// 字段值翻译映射表
const VALUE_TRANSLATIONS = {
    // 设计风格类别翻译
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
    // 性能翻译
    'Performance': {
        '⚡ Excellent': '⚡ 优秀',
        'Good': '良好',
        'Fair': '一般',
        'Poor': '较差'
    },
    // 支持状态翻译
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
    // 通用翻译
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
    // 关键词翻译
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
};

// 全局变量
let currentStep = 1;
let selectedCategory = '';
let selectedPreset = '';
let allData = {};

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

// 加载数据文件
async function loadData(category) {
    if (allData[category]) {
        return allData[category];
    }
    
    try {
        const config = CSV_CONFIG[category];
        const response = await fetch(`static/data/${config.file}`);
        const data = await response.json();
        allData[category] = data;
        return data;
    } catch (error) {
        console.error('加载数据失败:', error);
        return [];
    }
}

// 翻译字段值
function translateValue(field_name, value) {
    // 先尝试字段特定翻译
    if (VALUE_TRANSLATIONS[field_name] && VALUE_TRANSLATIONS[field_name][value]) {
        return VALUE_TRANSLATIONS[field_name][value];
    }
    
    // 再尝试通用翻译
    let translatedValue = value;
    for (const [key, translation] of Object.entries(VALUE_TRANSLATIONS['Common'])) {
        if (translatedValue.includes(key)) {
            translatedValue = translatedValue.replace(new RegExp(key, 'g'), translation);
        }
    }
    
    // 关键词特殊处理
    if (field_name === 'Keywords' || field_name === '关键词') {
        for (const [key, translation] of Object.entries(VALUE_TRANSLATIONS['Keywords'])) {
            if (translatedValue.includes(key)) {
                translatedValue = translatedValue.replace(new RegExp(key, 'g'), translation);
            }
        }
    }
    
    return translatedValue;
}

// 将英文字段转换为中文
function translateFields(row) {
    const translatedRow = {};
    for (const [key, value] of Object.entries(row)) {
        const chineseKey = FIELD_MAPPING[key] || key;
        const translatedValue = translateValue(key, value);
        translatedRow[chineseKey] = translatedValue;
    }
    return translatedRow;
}

// 执行搜索
async function performSearch() {
    // 显示加载状态
    document.getElementById('loading').style.display = 'block';
    document.getElementById('results').innerHTML = '';
    
    try {
        // 加载数据
        const data = await loadData(selectedCategory);
        
        // 构建搜索查询
        const search_query = `${selectedCategory} ${selectedPreset}`;
        
        // 准备搜索数据
        const searchTexts = data.map(row => {
            return Object.values(row).join(' ');
        });
        
        // 使用BM25进行搜索
        const bm25 = new BM25();
        bm25.fit(searchTexts);
        const scores = bm25.get_scores(search_query);
        
        // 合并结果和分数
        const resultsWithScores = data.map((row, index) => ({
            row: row,
            score: scores[index]
        }));
        
        // 按分数排序并限制结果数量
        const sortedResults = resultsWithScores
            .sort((a, b) => b.score - a.score)
            .slice(0, 3)
            .map(item => translateFields(item.row));
        
        // 显示结果
        displayResults({
            category: selectedCategory,
            preset: selectedPreset,
            query: search_query,
            file: CSV_CONFIG[selectedCategory].file,
            count: sortedResults.length,
            results: sortedResults
        });
    } catch (error) {
        console.error('搜索失败:', error);
        document.getElementById('results').innerHTML = `
            <div class="result-item">
                <div class="result-title">搜索错误</div>
                <div class="result-detail">抱歉，搜索过程中出现错误：${error.message}</div>
            </div>
        `;
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
}

// 获取类别的相关关键词
function getCategoryKeywords(category, preset) {
    const keyword_map = {
        'style': ['modern', 'minimalist', 'corporate', 'creative', 'design', 'ui', 'interface'],
        'color': ['color', 'palette', 'scheme', 'hue', 'primary', 'secondary', 'background'],
        'landing': ['landing', 'page', 'conversion', 'cta', 'hero', 'section'],
        'chart': ['chart', 'graph', 'data', 'visualization', 'bar', 'line', 'pie'],
        'product': ['app', 'application', 'mobile', 'web', 'dashboard', 'ecommerce'],
        'typography': ['font', 'typeface', 'text', 'heading', 'body', 'pairing'],
        'ux': ['user', 'experience', 'usability', 'navigation', 'interaction', 'design'],
        'prompt': ['prompt', 'ai', 'generation', 'template', 'input', 'instruction']
    };
    
    const base_keywords = keyword_map[category] || [];
    
    // 根据预设添加特定关键词
    const preset_keywords = {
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
    };
    
    return [...base_keywords, ...(preset_keywords[preset] || [])];
}

// 选择类别
function selectCategory(category, element) {
    // 清除之前的选择
    document.querySelectorAll('.category-card').forEach(card => {
        card.classList.remove('selected');
    });
    
    // 选择当前类别
    element.classList.add('selected');
    selectedCategory = category;
}

// 选择预设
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

// 进入指定步骤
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

// 下一步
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

// 上一步
function previousStep() {
    goToStep(currentStep - 1);
}

// 更新按钮状态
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

// 加载预设选项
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

// 显示选择摘要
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

// 显示结果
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
            <div class="result-detail"><strong>设计类型:</strong> ${CATEGORY_NAMES[data.category] || data.category}</div>
            <div class="result-detail"><strong>具体需求:</strong> ${PRESET_OPTIONS[data.category]?.find(p => p.id === data.preset)?.title || data.preset}</div>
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

// 生成效果预览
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
            const matches = result[field.key].matchAll(colorRegex);
            for (const match of matches) {
                extractedColors.push({ field: field.name, color: match[0] });
                allColors.push(match[0]);
            }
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
        
        for (const [field, colors] of Object.entries(colorGroups)) {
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
        }
        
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

// 重置向导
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

// 显示帮助
function showHelp() {
    document.getElementById('helpModal').style.display = 'block';
}

// 关闭帮助
function closeHelp() {
    document.getElementById('helpModal').style.display = 'none';
}

// 复制到剪贴板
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

// 点击弹窗外部关闭
window.onclick = function(event) {
    const modal = document.getElementById('helpModal');
    if (event.target == modal) {
        modal.style.display = 'none';
    }
};
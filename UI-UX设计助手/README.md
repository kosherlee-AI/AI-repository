# UI UX Pro Max

一个为跨平台和多框架构建专业UI/UX提供设计智能的AI技能。

<p align="center">
  <img src="screenshots/website.png" alt="UI UX Pro Max" width="800">
</p>

## 概述

UI UX Pro Max是一个可搜索的数据库，包含UI风格、颜色调色板、字体搭配、图表类型、产品推荐、UX指南和特定技术栈的最佳实践。它可作为AI编码助手（Claude Code、Cursor、Windsurf等）的技能/工作流使用。

## 功能特点

- **57种UI风格** - 玻璃拟态、黏土拟态、极简主义、野兽派、新拟态、便当网格、深色模式等
- **95种配色方案** - 针对SaaS、电商、医疗健康、金融科技、美容等行业的配色方案
- **56种字体搭配** - 精选的排版组合，带有Google Fonts导入
- **24种图表类型** - 仪表盘和分析图表推荐
- **8种技术栈** - React、Next.js、Vue、Svelte、SwiftUI、React Native、Flutter、HTML+Tailwind
- **98条UX指南** - 最佳实践、反模式和可访问性规则

## 安装方法

### 使用CLI（推荐）

```bash
# 全局安装CLI
npm install -g uipro-cli

# 进入您的项目目录
cd /path/to/your/project

# 为您的AI助手安装
uipro init --ai claude      # Claude Code
uipro init --ai cursor      # Cursor
uipro init --ai windsurf    # Windsurf
uipro init --ai antigravity # Antigravity (.agent + .shared)
uipro init --ai copilot     # GitHub Copilot
uipro init --ai kiro        # Kiro
uipro init --ai all         # 所有助手
```

### 其他CLI命令

```bash
uipro versions              # 列出可用版本
uipro update                # 更新到最新版本
uipro init --version v1.0.0 # 安装特定版本
```

### 手动安装

将适当的文件夹复制到您的项目中：

| AI助手         | 需复制的文件夹                                                     |
| -------------- | ------------------------------------------------------------------- |
| Claude Code    | `.claude/skills/ui-ux-pro-max/`                                     |
| Cursor         | `.cursor/commands/ui-ux-pro-max.md` + `.shared/ui-ux-pro-max/`      |
| Windsurf       | `.windsurf/workflows/ui-ux-pro-max.md` + `.shared/ui-ux-pro-max/`   |
| Antigravity    | `.agent/workflows/ui-ux-pro-max.md` + `.shared/ui-ux-pro-max/`      |
| GitHub Copilot | `.github/prompts/ui-ux-pro-max.prompt.md` + `.shared/ui-ux-pro-max/`|
| Kiro           | `.kiro/steering/ui-ux-pro-max.md` + `.shared/ui-ux-pro-max/`        |

## 系统要求

搜索脚本需要Python 3.x。

```bash
# 检查是否已安装Python
python3 --version

# macOS
brew install python3

# Ubuntu/Debian
sudo apt update && sudo apt install python3

# Windows
winget install Python.Python.3.12
```

## 如何添加AI技能

### 方法一：使用CLI工具（推荐）

1. 全局安装UI UX Pro Max CLI：
   ```bash
   npm install -g uipro-cli
   ```

2. 进入您的AI项目目录：
   ```bash
   cd /path/to/your/ai-project
   ```

3. 为您的AI助手安装技能：
   ```bash
   # 为特定AI助手安装
   uipro init --ai claude
   
   # 或为所有支持的AI助手安装
   uipro init --ai all
   ```

### 方法二：手动添加

1. 将项目中的以下文件夹复制到您的AI项目中：
   - 根据您使用的AI助手，选择对应的文件夹（参考上面的手动安装表格）
   - 确保包含`.shared/ui-ux-pro-max/`文件夹，这是核心数据和脚本目录

2. 验证安装：
   - 启动您的AI助手
   - 检查是否能看到UI UX Pro Max技能/命令

## 在AI项目中调用

### Claude Code

当您请求UI/UX工作时，技能会自动激活。只需自然地聊天：

```
为我的SaaS产品构建一个落地页
```

### Cursor / Windsurf / Antigravity

使用斜杠命令调用技能：

```
/ui-ux-pro-max 为我的SaaS产品构建一个落地页
```

### Kiro

在聊天中输入`/`查看可用命令，然后选择`ui-ux-pro-max`：

```
/ui-ux-pro-max 为我的SaaS产品构建一个落地页
```

### GitHub Copilot

在VS Code中使用Copilot，在聊天中输入`/`查看可用提示，然后选择`ui-ux-pro-max`：

```
/ui-ux-pro-max 为我的SaaS产品构建一个落地页
```

### 示例提示词

```
为我的SaaS产品构建一个落地页

创建一个医疗健康分析仪表盘

设计一个带有深色模式的作品集网站

制作一个电商移动应用UI
```

### 工作原理

1. **您提出请求** - 请求任何UI/UX任务（构建、设计、创建、实现、审查、修复、改进）
2. **技能激活** - AI自动搜索设计数据库，查找相关的风格、颜色、排版和指南
3. **智能推荐** - 根据您的产品类型和需求，找到最匹配的设计系统
4. **代码生成** - 使用适当的颜色、字体、间距和最佳实践实现UI

## 支持的技术栈

该技能为以下技术栈提供特定的指南：

- **HTML + Tailwind**（默认）
- **React** / **Next.js**
- **Vue** / **Svelte**
- **SwiftUI** / **React Native** / **Flutter**

只需在提示词中提及您偏好的技术栈，或使用默认的HTML + Tailwind。

## 如何在自定义AI项目中集成

1. **导入核心模块**：
   - 核心功能位于`.shared/ui-ux-pro-max/scripts/`目录
   - 您可以直接导入`core.py`和`search.py`模块

2. **调用搜索功能**：
   ```python
   from .shared.ui-ux-pro-max.scripts import search
   
   # 搜索UI风格
   results = search.search_database("modern landing page", domain="style")
   
   # 搜索颜色调色板
   color_results = search.search_database("fintech startup", domain="color")
   ```

3. **使用Web界面**：
   - 启动本地Web服务器：
     ```bash
     python web_app_simple.py
     ```
   - 访问http://localhost:8000使用可视化界面

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=nextlevelbuilder/ui-ux-pro-max-skill&type=Date)](https://star-history.com/#nextlevelbuilder/ui-ux-pro-max-skill&Date)

## 许可证

本项目采用[MIT许可证](LICENSE)。
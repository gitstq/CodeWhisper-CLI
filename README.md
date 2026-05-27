<div align="center">

# 🚀 CodeWhisper-CLI

**智能终端AI编码助手**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange.svg)](https://github.com/gitstq/CodeWhisper-CLI/releases)

[简体中文](#简体中文) | [繁體中文](#繁體中文) | [English](#english)

</div>

---

## 简体中文

### 🎉 项目介绍

CodeWhisper-CLI 是一款专为开发者打造的**智能终端AI编码助手**，灵感来源于 GitHub Trending 热门项目 [oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode)，但进行了深度差异化创新：

- **多AI模型自由切换** - 支持 OpenAI、Claude、Gemini、GLM 等主流模型
- **代码片段智能管理** - 自动识别、收藏、搜索代码片段
- **会话历史完整记录** - 自动保存所有对话，随时回顾
- **流式响应体验** - 实时显示AI回复，无需等待
- **代码高亮美化** - 支持100+编程语言的语法高亮

### ✨ 核心特性

| 特性 | 描述 | 状态 |
|------|------|------|
| 🤖 **多模型支持** | OpenAI GPT、Claude、Gemini、智谱GLM 一键切换 | ✅ |
| 📦 **代码片段管理** | 自动保存、标签分类、全文搜索 | ✅ |
| 💾 **会话历史** | 自动记录、支持搜索、永久保存 | ✅ |
| ⚡ **流式响应** | 实时输出、零等待体验 | ✅ |
| 🎨 **终端美化** | Rich渲染、代码高亮、Markdown支持 | ✅ |
| 📋 **一键复制** | 快速复制代码块到剪贴板 | ✅ |
| 🔧 **灵活配置** | YAML配置、环境变量、命令行参数 | ✅ |
| 🌐 **多语言支持** | 简体中文、繁體中文、English | ✅ |

### 🚀 快速开始

#### 环境要求
- Python 3.8 或更高版本
- 至少一个AI平台的API密钥

#### 安装步骤

```bash
# 方式1: 通过 pip 安装
pip install codewhisper-cli

# 方式2: 从源码安装
git clone https://github.com/gitstq/CodeWhisper-CLI.git
cd CodeWhisper-CLI
pip install -r requirements.txt
pip install -e .
```

#### 配置API密钥

```bash
# 启动交互模式
codewhisper

# 在程序内配置
/config apikey openai sk-your-openai-key
/config apikey anthropic sk-your-claude-key
/config apikey glm your-glm-key
```

#### 启动使用

```bash
# 交互模式（推荐）
codewhisper
# 或简写
cw

# 单条命令模式
cw ask "用Python写一个快速排序"

# 查看配置
cw config

# 查看代码片段
cw snippets

# 查看历史记录
cw history
```

### 📖 详细使用指南

#### 交互模式命令

| 命令 | 说明 | 示例 |
|------|------|------|
| `/help` | 显示帮助信息 | `/help` |
| `/exit` | 退出程序 | `/exit` |
| `/clear` | 清屏 | `/clear` |
| `/model <name>` | 切换AI模型 | `/model anthropic` |
| `/models` | 列出可用模型 | `/models` |
| `/snippet list` | 列出代码片段 | `/snippet list` |
| `/snippet add` | 添加代码片段 | `/snippet add "排序算法" python` |
| `/snippet search` | 搜索代码片段 | `/snippet search 排序` |
| `/history` | 查看会话历史 | `/history` |
| `/copy` | 复制最后代码块 | `/copy` |
| `/config` | 查看/修改配置 | `/config set ui.theme monokai` |

#### 配置项说明

配置文件位于 `~/.codewhisper/config.yaml`：

```yaml
default_provider: openai
providers:
  openai:
    api_key: "sk-..."
    model: "gpt-4o-mini"
    temperature: 0.7
  anthropic:
    api_key: "sk-ant-..."
    model: "claude-3-sonnet-20240229"
  gemini:
    api_key: "..."
    model: "gemini-pro"
  glm:
    api_key: "..."
    model: "glm-4-flash"
ui:
  theme: "monokai"
  language: "zh"
  show_line_numbers: true
features:
  auto_save_history: true
  max_history: 100
```

### 💡 设计思路与迭代规划

#### 技术选型原因
- **Python**: 生态丰富，开发效率高
- **Rich**: 终端美化首选，支持代码高亮和Markdown
- **Click**: CLI框架标准，支持命令和交互模式
- **Prompt Toolkit**: 提供Tab补全、历史记录等交互体验
- **异步架构**: 流式响应，不阻塞用户输入

#### 后续迭代计划
- [ ] 支持本地LLM模型 (Ollama、LM Studio)
- [ ] 代码执行沙箱功能
- [ ] 团队协作与云端同步
- [ ] IDE插件 (VS Code、JetBrains)
- [ ] 自定义Prompt模板

### 📦 打包与部署

```bash
# 构建分发包
python setup.py sdist bdist_wheel

# 上传到PyPI
twine upload dist/*
```

### 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

### 📄 开源协议

本项目采用 [MIT](LICENSE) 协议开源。

---

## 繁體中文

### 🎉 專案介紹

CodeWhisper-CLI 是一款專為開發者打造的**智慧終端AI編碼助手**，靈感來源於 GitHub Trending 熱門專案，但進行了深度差異化創新：

- **多AI模型自由切換** - 支援 OpenAI、Claude、Gemini、GLM 等主流模型
- **程式碼片段智慧管理** - 自動識別、收藏、搜尋程式碼片段
- **會話歷史完整記錄** - 自動儲存所有對話，隨時回顧
- **流式響應體驗** - 即時顯示AI回覆，無需等待
- **程式碼高亮美化** - 支援100+程式語言的語法高亮

### ✨ 核心特性

| 特性 | 描述 | 狀態 |
|------|------|------|
| 🤖 **多模型支援** | OpenAI GPT、Claude、Gemini、智譜GLM 一鍵切換 | ✅ |
| 📦 **程式碼片段管理** | 自動儲存、標籤分類、全文搜尋 | ✅ |
| 💾 **會話歷史** | 自動記錄、支援搜尋、永久儲存 | ✅ |
| ⚡ **流式響應** | 即時輸出、零等待體驗 | ✅ |
| 🎨 **終端美化** | Rich渲染、程式碼高亮、Markdown支援 | ✅ |
| 📋 **一鍵複製** | 快速複製程式碼塊到剪貼簿 | ✅ |
| 🔧 **靈活配置** | YAML配置、環境變數、命令列參數 | ✅ |
| 🌐 **多語言支援** | 簡體中文、繁體中文、English | ✅ |

### 🚀 快速開始

#### 環境要求
- Python 3.8 或更高版本
- 至少一個AI平臺的API金鑰

#### 安裝步驟

```bash
# 方式1: 透過 pip 安裝
pip install codewhisper-cli

# 方式2: 從原始碼安裝
git clone https://github.com/gitstq/CodeWhisper-CLI.git
cd CodeWhisper-CLI
pip install -r requirements.txt
pip install -e .
```

#### 配置API金鑰

```bash
# 啟動互動模式
codewhisper

# 在程式內配置
/config apikey openai sk-your-openai-key
/config apikey anthropic sk-your-claude-key
/config apikey glm your-glm-key
```

#### 啟動使用

```bash
# 互動模式（推薦）
codewhisper
# 或簡寫
cw

# 單條命令模式
cw ask "用Python寫一個快速排序"

# 查看配置
cw config

# 查看程式碼片段
cw snippets

# 查看歷史記錄
cw history
```

### 📖 詳細使用指南

#### 互動模式命令

| 命令 | 說明 | 範例 |
|------|------|------|
| `/help` | 顯示說明資訊 | `/help` |
| `/exit` | 退出程式 | `/exit` |
| `/clear` | 清屏 | `/clear` |
| `/model <name>` | 切換AI模型 | `/model anthropic` |
| `/models` | 列出可用模型 | `/models` |
| `/snippet list` | 列出程式碼片段 | `/snippet list` |
| `/snippet add` | 新增程式碼片段 | `/snippet add "排序演算法" python` |
| `/snippet search` | 搜尋程式碼片段 | `/snippet search 排序` |
| `/history` | 檢視會話歷史 | `/history` |
| `/copy` | 複製最後程式碼塊 | `/copy` |
| `/config` | 檢視/修改配置 | `/config set ui.theme monokai` |

### 💡 設計思路與迭代規劃

#### 技術選型原因
- **Python**: 生態豐富，開發效率高
- **Rich**: 終端美化首選，支援程式碼高亮和Markdown
- **Click**: CLI框架標準，支援命令和互動模式
- **Prompt Toolkit**: 提供Tab補全、歷史記錄等互動體驗
- **非同步架構**: 流式響應，不阻塞使用者輸入

### 📄 開源協議

本專案採用 [MIT](LICENSE) 協議開源。

---

## English

### 🎉 Introduction

CodeWhisper-CLI is an **intelligent terminal AI coding assistant** designed for developers. Inspired by the GitHub Trending project [oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode), but with deep differentiation and innovation:

- **Multi-AI Model Switching** - Support OpenAI, Claude, Gemini, GLM and more
- **Smart Code Snippet Management** - Auto-detect, bookmark, and search code snippets
- **Complete Session History** - Auto-save all conversations for review anytime
- **Streaming Response** - Real-time AI output without waiting
- **Code Highlighting** - Syntax highlighting for 100+ programming languages

### ✨ Key Features

| Feature | Description | Status |
|---------|-------------|--------|
| 🤖 **Multi-Model Support** | One-click switch between OpenAI GPT, Claude, Gemini, GLM | ✅ |
| 📦 **Snippet Management** | Auto-save, tag classification, full-text search | ✅ |
| 💾 **Session History** | Auto-record, searchable, permanent storage | ✅ |
| ⚡ **Streaming Response** | Real-time output, zero-wait experience | ✅ |
| 🎨 **Terminal Beautification** | Rich rendering, code highlighting, Markdown support | ✅ |
| 📋 **One-Click Copy** | Quickly copy code blocks to clipboard | ✅ |
| 🔧 **Flexible Configuration** | YAML config, environment variables, CLI args | ✅ |
| 🌐 **Multi-Language** | 简体中文, 繁體中文, English | ✅ |

### 🚀 Quick Start

#### Requirements
- Python 3.8 or higher
- API key from at least one AI platform

#### Installation

```bash
# Method 1: Install via pip
pip install codewhisper-cli

# Method 2: Install from source
git clone https://github.com/gitstq/CodeWhisper-CLI.git
cd CodeWhisper-CLI
pip install -r requirements.txt
pip install -e .
```

#### Configure API Keys

```bash
# Start interactive mode
codewhisper

# Configure within the program
/config apikey openai sk-your-openai-key
/config apikey anthropic sk-your-claude-key
/config apikey glm your-glm-key
```

#### Usage

```bash
# Interactive mode (recommended)
codewhisper
# or shorthand
cw

# Single command mode
cw ask "Write a quicksort in Python"

# View configuration
cw config

# View code snippets
cw snippets

# View history
cw history
```

### 📖 Detailed Usage Guide

#### Interactive Mode Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/help` | Show help information | `/help` |
| `/exit` | Exit the program | `/exit` |
| `/clear` | Clear screen | `/clear` |
| `/model <name>` | Switch AI model | `/model anthropic` |
| `/models` | List available models | `/models` |
| `/snippet list` | List code snippets | `/snippet list` |
| `/snippet add` | Add code snippet | `/snippet add "sorting algorithm" python` |
| `/snippet search` | Search code snippets | `/snippet search sort` |
| `/history` | View session history | `/history` |
| `/copy` | Copy last code block | `/copy` |
| `/config` | View/Modify configuration | `/config set ui.theme monokai` |

### 💡 Design Philosophy & Roadmap

#### Technology Choices
- **Python**: Rich ecosystem, high development efficiency
- **Rich**: Terminal beautification with code highlighting and Markdown support
- **Click**: CLI framework standard supporting both command and interactive modes
- **Prompt Toolkit**: Tab completion, history, and enhanced interactive experience
- **Async Architecture**: Streaming responses without blocking user input

#### Roadmap
- [ ] Local LLM support (Ollama, LM Studio)
- [ ] Code execution sandbox
- [ ] Team collaboration and cloud sync
- [ ] IDE plugins (VS Code, JetBrains)
- [ ] Custom prompt templates

### 📦 Packaging & Deployment

```bash
# Build distribution package
python setup.py sdist bdist_wheel

# Upload to PyPI
twine upload dist/*
```

### 🤝 Contributing

Issues and Pull Requests are welcome!

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Create a Pull Request

### 📄 License

This project is licensed under the [MIT](LICENSE) License.

---

<div align="center">

**Made with ❤️ by CodeWhisper Team**

⭐ Star us on GitHub — it motivates us a lot!

</div>

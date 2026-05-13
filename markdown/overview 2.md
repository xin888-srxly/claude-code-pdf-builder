# Claude Code 概述

> 来源: https://code.claude.com/docs/zh-CN/overview  
> 抓取日期: 2026-05-10 14:13 UTC  
> 语言: zh-CN

[Claude Code Docs home page](/docs/zh-CN/overview)

简体中文

搜索...

⌘K询问AI

搜索...

Navigation

快速开始

Claude Code 概述

[快速开始](/docs/zh-CN/overview)[使用 Claude Code 构建](/docs/zh-CN/sub-agents)[管理](/docs/zh-CN/admin-setup)[配置](/docs/zh-CN/settings)[参考](/docs/zh-CN/cli-reference)[Agent SDK](/docs/zh-CN/agent-sdk/overview)[最新动态](/docs/zh-CN/whats-new)[资源](/docs/zh-CN/legal-and-compliance)

在此页面

- [开始使用](#%E5%BC%80%E5%A7%8B%E4%BD%BF%E7%94%A8)
- [你可以做什么](#%E4%BD%A0%E5%8F%AF%E4%BB%A5%E5%81%9A%E4%BB%80%E4%B9%88)
- [在任何地方使用 Claude Code](#%E5%9C%A8%E4%BB%BB%E4%BD%95%E5%9C%B0%E6%96%B9%E4%BD%BF%E7%94%A8-claude-code)
- [后续步骤](#%E5%90%8E%E7%BB%AD%E6%AD%A5%E9%AA%A4)

Claude Code 是一个由 AI 驱动的编码助手，可帮助你构建功能、修复错误和自动化开发任务。它理解你的整个代码库，可以跨多个文件和工具工作以完成任务。

## [​](#开始使用) 开始使用

选择你的环境来开始使用。大多数界面需要 [Claude 订阅](https://claude.com/pricing?utm_source=claude_code&utm_medium=docs&utm_content=overview_pricing) 或 [Anthropic 控制台](https://console.anthropic.com/) 账户。终端 CLI 和 VS Code 也支持[第三方提供商](/docs/zh-CN/third-party-integrations)。

- Terminal
- VS Code
- Desktop app
- Web
- JetBrains

功能完整的 CLI，用于直接在终端中使用 Claude Code。编辑文件、运行命令，并从命令行管理整个项目。To install Claude Code, use one of the following methods:

- Native Install (Recommended)
- Homebrew
- WinGet

**macOS, Linux, WSL:**

```
curl -fsSL https://claude.ai/install.sh | bash
```

**Windows PowerShell:**

```
irm https://claude.ai/install.ps1 | iex
```

**Windows CMD:**

```
curl -fsSL https://claude.ai/install.cmd -o install.cmd && install.cmd && del install.cmd
```

If you see `The token '&&' is not a valid statement separator`, you’re in PowerShell, not CMD. If you see `'irm' is not recognized as an internal or external command`, you’re in CMD, not PowerShell. Your prompt shows `PS C:\` when you’re in PowerShell and `C:\` without the `PS` when you’re in CMD.[Git for Windows](https://git-scm.com/downloads/win) is recommended on native Windows so Claude Code can use the Bash tool. If Git for Windows is not installed, Claude Code uses PowerShell as the shell tool instead. WSL setups do not need Git for Windows.

Native installations automatically update in the background to keep you on the latest version.

```
brew install --cask claude-code
```

Homebrew offers two casks. `claude-code` tracks the stable release channel, which is typically about a week behind and skips releases with major regressions. `claude-code@latest` tracks the latest channel and receives new versions as soon as they ship.

Homebrew installations do not auto-update. Run `brew upgrade claude-code` or `brew upgrade claude-code@latest`, depending on which cask you installed, to get the latest features and security fixes.

```
winget install Anthropic.ClaudeCode
```

WinGet installations do not auto-update. Run `winget upgrade Anthropic.ClaudeCode` periodically to get the latest features and security fixes.

You can also install with [apt, dnf, or apk](/docs/en/setup#install-with-linux-package-managers) on Debian, Fedora, RHEL, and Alpine.然后在任何项目中启动 Claude Code：

```
cd your-project
claude
```

首次使用时，系统会提示你登录。就这样！[继续快速入门 →](/docs/zh-CN/quickstart)

查看[高级设置](/docs/zh-CN/setup)了解安装选项、手动更新或卸载说明。如果遇到问题，请访问[安装故障排除](/docs/zh-CN/troubleshoot-install)。

VS Code 扩展在编辑器中直接提供内联差异、@-提及、计划审查和对话历史。

- [为 VS Code 安装](vscode:extension/anthropic.claude-code)
- [为 Cursor 安装](cursor:extension/anthropic.claude-code)

或在扩展视图中搜索”Claude Code”（Mac 上为 `Cmd+Shift+X`，Windows/Linux 上为 `Ctrl+Shift+X`）。安装后，打开命令面板（`Cmd+Shift+P` / `Ctrl+Shift+P`），输入”Claude Code”，然后选择**在新标签页中打开**。[开始使用 VS Code →](/docs/zh-CN/vs-code#get-started)

一个独立应用，用于在 IDE 或终端之外运行 Claude Code。直观地查看差异、并行运行多个会话、安排定期任务，并启动云会话。下载并安装：

- [macOS](https://claude.ai/api/desktop/darwin/universal/dmg/latest/redirect?utm_source=claude_code&utm_medium=docs)（Intel 和 Apple Silicon）
- [Windows](https://claude.ai/api/desktop/win32/x64/setup/latest/redirect?utm_source=claude_code&utm_medium=docs)（x64）
- [Windows ARM64](https://claude.ai/api/desktop/win32/arm64/setup/latest/redirect?utm_source=claude_code&utm_medium=docs)

安装后，启动 Claude，登录，然后点击**代码**标签开始编码。需要[付费订阅](https://claude.com/pricing?utm_source=claude_code&utm_medium=docs&utm_content=overview_desktop_pricing)。[了解更多关于桌面应用的信息 →](/docs/zh-CN/desktop-quickstart)

在浏览器中运行 Claude Code，无需本地设置。启动长时间运行的任务，完成后再检查，处理你本地没有的仓库，或并行运行多个任务。可在桌面浏览器和 Claude iOS 应用中使用。在 [claude.ai/code](https://claude.ai/code) 开始编码。[开始在网络上使用 →](/docs/zh-CN/web-quickstart)

一个用于 IntelliJ IDEA、PyCharm、WebStorm 和其他 JetBrains IDE 的插件，具有交互式差异查看和选择上下文共享。从 JetBrains Marketplace 安装 [Claude Code 插件](https://plugins.jetbrains.com/plugin/27310-claude-code-beta-)，然后重启你的 IDE。[开始使用 JetBrains →](/docs/zh-CN/jetbrains)

## [​](#你可以做什么) 你可以做什么

以下是你可以使用 Claude Code 的一些方式：

自动化你一直在推迟的工作

Claude Code 处理那些占用你一整天的繁琐任务：为未测试的代码编写测试、修复项目中的 lint 错误、解决合并冲突、更新依赖项和编写发布说明。

```
claude "write tests for the auth module, run them, and fix any failures"
```

构建功能和修复错误

用简单的语言描述你想要的内容。Claude Code 规划方法、跨多个文件编写代码，并验证其工作。对于错误，粘贴错误消息或描述症状。Claude Code 通过你的代码库追踪问题、识别根本原因并实施修复。查看[常见工作流](/docs/zh-CN/common-workflows)了解更多示例。

创建提交和拉取请求

Claude Code 直接与 git 配合工作。它暂存更改、编写提交消息、创建分支并打开拉取请求。

```
claude "commit my changes with a descriptive message"
```

在 CI 中，你可以使用 [GitHub Actions](/docs/zh-CN/github-actions) 或 [GitLab CI/CD](/docs/zh-CN/gitlab-ci-cd) 自动化代码审查和问题分类。

使用 MCP 连接你的工具

[Model Context Protocol (MCP)](/docs/zh-CN/mcp) 是一个开放标准，用于将 AI 工具连接到外部数据源。使用 MCP，Claude Code 可以读取 Google Drive 中的设计文档、更新 Jira 中的工单、从 Slack 拉取数据，或使用你自己的自定义工具。

使用说明、skills 和 hooks 进行自定义

[`CLAUDE.md`](/docs/zh-CN/memory) 是一个 markdown 文件，你可以将其添加到项目根目录，Claude Code 会在每个会话开始时读取它。使用它来设置编码标准、架构决策、首选库和审查清单。Claude 还会在工作时构建[自动内存](/docs/zh-CN/memory#auto-memory)，保存学习内容，如构建命令和调试见解，跨会话使用，无需你编写任何内容。创建 [skills](/docs/zh-CN/skills) 来打包你的团队可以共享的可重复工作流，如 `/review-pr` 或 `/deploy-staging`。[Hooks](/docs/zh-CN/hooks) 让你在 Claude Code 操作之前或之后运行 shell 命令，如在每次文件编辑后自动格式化或在提交前运行 lint。

运行代理团队并构建自定义代理

生成[多个 Claude Code 代理](/docs/zh-CN/sub-agents)，同时处理任务的不同部分。主导代理协调工作、分配子任务并合并结果。对于完全自定义的工作流，[Agent SDK](/docs/zh-CN/agent-sdk/overview) 让你构建由 Claude Code 的工具和功能驱动的自己的代理，完全控制编排、工具访问和权限。

使用 CLI 进行管道、脚本和自动化

Claude Code 是可组合的，遵循 Unix 哲学。将日志管道传入其中、在 CI 中运行它，或将其与其他工具链接：

```
# 分析最近的日志输出
tail -200 app.log | claude -p "Slack me if you see any anomalies"

# 在 CI 中自动化翻译
claude -p "translate new strings into French and raise a PR for review"

# 跨文件的批量操作
git diff main --name-only | claude -p "review these changed files for security issues"
```

查看 [CLI 参考](/docs/zh-CN/cli-reference)了解完整的命令和标志集。

安排定期任务

按计划运行 Claude 以自动化重复的工作：早晨 PR 审查、夜间 CI 失败分析、每周依赖项审计或在 PR 合并后同步文档。

- [Routines](/docs/zh-CN/routines) 在 Anthropic 管理的基础设施上运行，因此即使你的计算机关闭，它们也会继续运行。它们也可以在 API 调用或 GitHub 事件上触发。从网络、桌面应用或通过在 CLI 中运行 `/schedule` 来创建它们。
- [桌面计划任务](/docs/zh-CN/desktop-scheduled-tasks)在你的机器上运行，可直接访问你的本地文件和工具
- [`/loop`](/docs/zh-CN/scheduled-tasks) 在 CLI 会话中重复提示以进行快速轮询

从任何地方工作

会话不受限于单一界面。当你的上下文改变时，在环境之间移动工作：

- 离开你的办公桌，使用[远程控制](/docs/zh-CN/remote-control)从你的手机或任何浏览器继续工作
- 向 [Dispatch](/docs/zh-CN/desktop#sessions-from-dispatch) 发送来自你手机的任务，并打开它创建的桌面会话
- 在[网络](/docs/zh-CN/claude-code-on-the-web)或 [iOS 应用](https://apps.apple.com/app/claude-by-anthropic/id6473753684)上启动长时间运行的任务，然后使用 `claude --teleport` 将其拉入你的终端
- 使用 `/desktop` 将终端会话交给[桌面应用](/docs/zh-CN/desktop)进行视觉差异审查
- 从团队聊天路由任务：在 [Slack](/docs/zh-CN/slack) 中提及 `@Claude` 并附上错误报告，获得拉取请求

## [​](#在任何地方使用-claude-code) 在任何地方使用 Claude Code

每个界面都连接到相同的底层 Claude Code 引擎，因此你的 CLAUDE.md 文件、设置和 MCP 服务器可在所有界面中工作。
除了上面的[终端](/docs/zh-CN/quickstart)、[VS Code](/docs/zh-CN/vs-code)、[JetBrains](/docs/zh-CN/jetbrains)、[桌面](/docs/zh-CN/desktop)和[网络](/docs/zh-CN/claude-code-on-the-web)环境外，Claude Code 还与 CI/CD、聊天和浏览器工作流集成：

| 我想要… | 最佳选项 |
| --- | --- |
| 从我的手机或另一台设备继续本地会话 | [远程控制](/docs/zh-CN/remote-control) |
| 从 Telegram、Discord、iMessage 或我自己的 webhook 推送事件到会话中 | [Channels](/docs/zh-CN/channels) |
| 在本地启动任务，在移动设备上继续 | [网络](/docs/zh-CN/claude-code-on-the-web)或 [Claude iOS 应用](https://apps.apple.com/app/claude-by-anthropic/id6473753684) |
| 按定期计划运行 Claude | [Routines](/docs/zh-CN/routines) 或[桌面计划任务](/docs/zh-CN/desktop-scheduled-tasks) |
| 自动化 PR 审查和问题分类 | [GitHub Actions](/docs/zh-CN/github-actions) 或 [GitLab CI/CD](/docs/zh-CN/gitlab-ci-cd) |
| 在每个 PR 上获得自动代码审查 | [GitHub Code Review](/docs/zh-CN/code-review) |
| 将 Slack 中的错误报告路由到拉取请求 | [Slack](/docs/zh-CN/slack) |
| 调试实时网络应用 | [Chrome](/docs/zh-CN/chrome) |
| 为你自己的工作流构建自定义代理 | [Agent SDK](/docs/zh-CN/agent-sdk/overview) |

## [​](#后续步骤) 后续步骤

安装 Claude Code 后，这些指南可帮助你深入了解。

- [快速入门](/docs/zh-CN/quickstart)：通过你的第一个真实任务，从探索代码库到提交修复
- [存储说明和内存](/docs/zh-CN/memory)：使用 CLAUDE.md 文件和自动内存为 Claude 提供持久说明
- [常见工作流](/docs/zh-CN/common-workflows)和[最佳实践](/docs/zh-CN/best-practices)：充分利用 Claude Code 的模式
- [设置](/docs/zh-CN/settings)：为你的工作流自定义 Claude Code
- [故障排除](/docs/zh-CN/troubleshooting)：常见问题的解决方案
- [code.claude.com](https://code.claude.com/)：演示、定价和产品详情

[快速开始](/docs/zh-CN/quickstart)

⌘I

助手

AI生成的回答可能包含错误。
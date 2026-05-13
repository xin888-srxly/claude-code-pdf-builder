# agent-sdk/slash-commands

> 来源: https://code.claude.com/docs/zh-CN/agent-sdk/slash-commands  
> 抓取日期: 2026-05-10 15:50 UTC  
> 语言: zh-CN

Slash commands 提供了一种方式来控制 Claude Code 会话，使用以 `/` 开头的特殊命令。这些命令可以通过 SDK 发送，以执行诸如压缩上下文、列出上下文使用情况或调用自定义命令等操作。只有在不需要交互式终端的情况下工作的命令才能通过 SDK 分派；`system/init` 消息列出了在您的会话中可用的命令。

## 发现可用的 Slash Commands

Claude Agent SDK 在系统初始化消息中提供有关可用 slash commands 的信息。在您的会话开始时访问此信息：

## 发送 Slash Commands

通过在您的提示字符串中包含 slash commands 来发送它们，就像常规文本一样：

## 常见的 Slash Commands

### `/compact` - 压缩对话历史

`/compact` 命令通过总结较早的消息同时保留重要上下文来减少您的对话历史的大小：

### 清除对话

交互式 `/clear` 命令在 SDK 中不可用。每个 `query()` 调用已经开始一个新的对话，所以要清除上下文，请结束当前的 `query()` 并开始一个新的。之前的对话保存在磁盘上，可以通过将其会话 ID 传递给 [`resume` 选项](/docs/zh-CN/agent-sdk/sessions#resume-by-id) 来返回。

## 创建自定义 Slash Commands

除了使用内置 slash commands 外，您还可以创建自己的自定义命令，这些命令可通过 SDK 使用。自定义命令定义为特定目录中的 markdown 文件，类似于 subagents 的配置方式。

`.claude/commands/` 目录是旧版格式。推荐的格式是 `.claude/skills/<name>/SKILL.md`，它支持相同的 slash command 调用（`/name`）加上 Claude 的自主调用。有关当前格式，请参阅 [Skills](/docs/zh-CN/agent-sdk/skills)。CLI 继续支持两种格式，下面的示例对于 `.claude/commands/` 仍然准确。

### 文件位置

自定义 slash commands 根据其范围存储在指定的目录中：

- **项目命令**：`.claude/commands/` - 仅在当前项目中可用（旧版；优先使用 `.claude/skills/`）
- **个人命令**：`~/.claude/commands/` - 在您的所有项目中可用（旧版；优先使用 `~/.claude/skills/`）

### 文件格式

每个自定义命令都是一个 markdown 文件，其中：

- 文件名（不带 `.md` 扩展名）成为命令名称
- 文件内容定义命令的功能
- 可选的 YAML frontmatter 提供配置

#### 基本示例

创建 `.claude/commands/refactor.md`：
这创建了 `/refactor` 命令，您可以通过 SDK 使用它。

#### 带有 Frontmatter

创建 `.claude/commands/security-check.md`：

### 在 SDK 中使用自定义命令

一旦在文件系统中定义，自定义命令就会自动通过 SDK 可用：

### 高级功能

#### 参数和占位符

自定义命令支持使用占位符的动态参数：
创建 `.claude/commands/fix-issue.md`：
在 SDK 中使用：

#### Bash 命令执行

自定义命令可以执行 bash 命令并包含其输出：
创建 `.claude/commands/git-commit.md`：

#### 文件引用

使用 `@` 前缀包含文件内容：
创建 `.claude/commands/review-config.md`：

### 使用命名空间进行组织

在子目录中组织命令以获得更好的结构：
子目录出现在命令描述中，但不影响命令名称本身。

### 实际示例

#### 代码审查命令

创建 `.claude/commands/code-review.md`：

#### 测试运行器命令

创建 `.claude/commands/test.md`：
通过 SDK 使用这些命令：

## 另请参阅

- [Slash Commands](/docs/zh-CN/skills) - 完整的 slash command 文档
- [SDK 中的 Subagents](/docs/zh-CN/agent-sdk/subagents) - 类似的基于文件系统的 subagents 配置
- [TypeScript SDK 参考](/docs/zh-CN/agent-sdk/typescript) - 完整的 API 文档
- [SDK 概述](/docs/zh-CN/agent-sdk/overview) - 一般 SDK 概念
- [CLI 参考](/docs/zh-CN/cli-reference) - 命令行界面
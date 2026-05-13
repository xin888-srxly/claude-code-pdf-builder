# whats-new/2026-w16

> 来源: https://code.claude.com/docs/zh-CN/whats-new/2026-w16  
> 抓取日期: 2026-05-10 15:50 UTC  
> 语言: zh-CN

发布版本 [v2.1.105 → v2.1.113](/zh-CN/docs/changelog#2-1-105)5 项功能 · 4 月 13–17 日

Claude Opus 4.7新模型

Anthropic 最强大的编码模型现在是 Max 和 Team Premium 的默认模型，也可以从 `/model` 在其他地方使用。它添加了一个新的 `xhigh` 努力级别，位于 `high` 和 `max` 之间：为大多数编码和代理任务提供最佳结果，在您第一次切换到 4.7 时应用为默认值。`/effort` 现在在您不带参数调用它时打开一个交互式箭头键滑块，因此您可以在不记住级别名称的情况下平衡智能与速度。

一次性切换模型和努力级别：

[模型配置：努力级别](/zh-CN/docs/model-config#adjust-effort-level)

Routinesweb

模板化云代理，按计划、GitHub 事件或 API 调用触发。在 Claude Code 网页版上定义一次例程，包括提示、它可以接触的仓库和它需要的连接器，然后让 PR 打开、发布发布或您自己的 webhook 在您的机器不运行的情况下触发它。触发选择器现在涵盖 GitHub 事件和可选过滤器，并为每个例程提供一个令牌化的 `/fire` 端点供外部系统使用。

从网页 UI 创建一个，或从您的终端搭建：

[Routines 指南](/zh-CN/docs/routines)

/usage breakdownCLI

更好地了解您的 Claude Code 使用情况。`/usage` 现在显示驱动您的限制的因素：并行会话、子代理、缓存未命中和长上下文，每个都显示过去 24 小时的百分比和优化提示。按 `d` 或 `w` 在日视图和周视图之间切换。

随时运行它：

[命令参考](/zh-CN/docs/commands)

移动推送通知mobile

连接了 [Remote Control](/zh-CN/docs/remote-control)，Claude 可以在长任务完成或需要决定继续时向您的手机发送推送通知。在 `/config` 中使用”Claude 决定时推送”打开它，或在您的提示中请求一个。当您启动长代理运行并想离开终端时很有用。

要求 Claude 在完成时 ping 您：

[Remote Control：移动推送通知](/zh-CN/docs/remote-control#mobile-push-notifications)

原生二进制文件v2.1.113

`claude` CLI 现在生成原生的每平台二进制文件，而不是捆绑的 JavaScript，因此已安装的 `claude` 命令不再调用 Node。npm 包通过可选依赖项（如 `@anthropic-ai/claude-code-darwin-arm64`）拉入正确的二进制文件，因此您的安装命令不会改变。独立安装程序已经提供了此二进制文件；npm 现在与其匹配。

升级并检查您正在运行的内容：

[设置指南](/zh-CN/docs/setup)

其他亮点

新的 [`/ultrareview`](/zh-CN/docs/ultrareview)：使用并行多代理分析和对抗性批评通过在云中进行全面代码审查。不带参数运行它来审查您当前的分支，或 `/ultrareview <PR#>` 来审查特定 PR

[自动模式](/zh-CN/docs/permission-modes#eliminate-prompts-with-auto-mode)现在可供 Max 订阅者在 Opus 4.7 上使用，`—enable-auto-mode` 标志不再需要

[会话回顾](/zh-CN/docs/interactive-mode#session-recap)显示您离开时发生的一行摘要；按需运行 `/recap` 或从 `/config` 关闭它

新的 `/tui` 命令和 `tui` 设置在对话中间切换经典和无闪烁渲染；焦点视图从 `Ctrl+O` 移至其自己的 `/focus` 命令

插件可以通过顶级 `monitors` 清单键提供后台监视器，在会话启动或技能调用时自动启用

`/theme` 中的”自动（匹配终端）“选项遵循您的终端的深色/浅色模式

`/fewer-permission-prompts` 扫描您的记录以查找常见的只读 Bash 和 MCP 调用，并为 `.claude/settings.json` 提议一个允许列表

Claude 现在可以通过 Skill 工具发现并运行内置命令，如 `/init`、`/review` 和 `/security-review`

`PreCompact` hooks 可以通过以代码 2 退出或返回 `“decision”:“block”` 来阻止压缩

`ENABLE_PROMPT_CACHING_1H` 选择 API 密钥、Bedrock、Vertex 和 Foundry 用户进入 1 小时提示缓存 TTL

`sandbox.network.deniedDomains` 设置从更广泛的 `allowedDomains` 通配符中分离特定域

`/undo` 现在是 `/rewind` 的别名，`/proactive` 是 `/loop` 的别名

强化的 Bash 权限：拒绝规则现在通过 `env`/`sudo`/`watch` 包装器匹配，`Bash(find:*)` 允许规则不再自动批准 `-exec` 或 `-delete`

[v2.1.105–v2.1.113 的完整更改日志 →](/docs/zh-CN/changelog#2-1-105)
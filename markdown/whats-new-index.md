# whats-new/index

> 来源: https://code.claude.com/docs/zh-CN/whats-new/index  
> 抓取日期: 2026-05-10 15:50 UTC  
> 语言: zh-CN

每周开发摘要突出了最有可能改变您工作方式的功能。每个条目都包括可运行的代码、简短的演示和完整文档的链接。有关每个错误修复和次要改进，请参阅[更新日志](/docs/zh-CN/changelog)。

Week 19

v2.1.128–v2.1.136

May 4–8, 2026

**插件从 `.zip` 存档和 URL 加载**：`--plugin-dir` 现在接受 `.zip` 文件，`--plugin-url` 为当前会话获取插件存档。本周还有：**`worktree.baseRef`** 选择新的 worktrees 是从远程默认分支还是本地 `HEAD` 分支；**auto mode 硬拒绝规则**无条件阻止操作，无论允许例外如何；**hooks 看到活跃的努力级别**通过 `effort.level` 和 `$CLAUDE_EFFORT`。[阅读 Week 19 摘要 →](/docs/zh-CN/whats-new/2026-w19)

Week 18

v2.1.120–v2.1.126

April 27 – May 1, 2026

**没有 Git Bash 的 Windows**：不再需要 Git for Windows，当 Bash 不存在时，Claude Code 使用 PowerShell 作为 shell 工具。本周还有：**`claude ultrareview`** 将云代码审查带到 CI 和脚本；**`claude project purge`** 清理项目的本地状态；将 **PR URL 粘贴到 `/resume`** 中找到创建它的会话。[阅读 Week 18 摘要 →](/docs/zh-CN/whats-new/2026-w18)

Week 17

v2.1.114–v2.1.119

April 20–24, 2026

**`/ultrareview`** 作为公开研究预览版开放：一队错误搜寻代理在云中运行，发现结果会自动返回到您的 CLI 或桌面应用。本周还有：**会话回顾**显示终端失焦时发生的情况；**自定义主题**让您可以从 `/theme` 或插件构建和发布调色板；**Claude Code 网页版**进行了重新设计，包括新的会话侧边栏和拖放布局。[阅读 Week 17 摘要 →](/docs/zh-CN/whats-new/2026-w17)

Week 16

v2.1.105–v2.1.113

April 13–17, 2026

**Claude Opus 4.7** 成为 Max 和 Team Premium 的新默认版本，具有新的 `xhigh` 努力级别（推荐用于大多数编码工作）和交互式 `/effort` 滑块来调整它。本周还有：**Routines** 在 Claude Code 网页版上从计划、GitHub 事件或 API 调用触发模板化云代理；**移动推送通知**在长任务完成或 Claude 需要您时向您的手机发送通知；`/usage` 显示驱动您限制的因素；CLI 迁移到本机二进制文件。[阅读 Week 16 摘要 →](/docs/zh-CN/whats-new/2026-w16)

Week 15

v2.1.92–v2.1.101

April 6–10, 2026

**Ultraplan** 进入早期预览：从您的 CLI 在云中草拟计划，在网页编辑器中审查和评论，然后远程运行或拉回本地。第一次运行现在会自动为您创建云环境。本周还有：**Monitor** 工具将后台事件流式传输到对话中，以便 Claude 可以跟踪日志并实时响应，`/loop` 在您省略间隔时自动调整速度，`/team-onboarding` 将您的设置打包成可重放的指南，`/autofix-pr` 从您的终端打开 PR 自动修复。[阅读 Week 15 摘要 →](/docs/zh-CN/whats-new/2026-w15)

Week 14

v2.1.86–v2.1.91

March 30 – April 3, 2026

**计算机使用**在研究预览版中来到 CLI：Claude 可以打开本机应用、点击 UI 并从您的终端验证更改。最适合关闭只有 GUI 才能验证的事情。本周还有：`/powerup` 交互式课程、无闪烁的替代屏幕渲染、每个工具的 MCP 结果大小覆盖（最高 500K）和 Bash 工具 `PATH` 上的插件可执行文件。[阅读 Week 14 摘要 →](/docs/zh-CN/whats-new/2026-w14)

Week 13

v2.1.83–v2.1.85

March 23–27, 2026

**Auto mode** 在研究预览版中推出：分类器处理您的权限提示，以便安全操作无中断运行，风险操作被阻止。这是批准所有内容和 `--dangerously-skip-permissions` 之间的中间地带。本周还有：桌面应用中的计算机使用、Web 上的 PR 自动修复、使用 `/` 的成绩单搜索、适用于 Windows 的本机 PowerShell 工具和条件 `if` hooks。[阅读 Week 13 摘要 →](/docs/zh-CN/whats-new/2026-w13)
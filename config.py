"""Configuration — Full build: 126 pages, 7 volumes."""

BASE_URL_ZH = "https://code.claude.com/docs/zh-CN"
BASE_URL_EN = "https://code.claude.com/docs/en"
LLMS_TXT_URL = "https://code.claude.com/docs/llms.txt"

# ---- Volume definitions ----
V01_SLUGS = {
    "overview", "quickstart", "setup", "authentication",
    "common-workflows", "best-practices",
    "cli-reference", "commands", "interactive-mode",
    "memory", "claude-directory", "settings", "env-vars",
    "permission-modes", "permissions", "auto-mode-config",
    "context-window", "checkpointing",
    "troubleshooting", "errors",
    "features-overview", "skills", "hooks-guide", "hooks",
    "sub-agents", "mcp", "output-styles",
}

V02_SLUGS = {
    "sandboxing", "security", "data-usage", "costs",
    "monitoring-usage", "debug-your-config",
    "how-claude-code-works", "glossary", "tools-reference",
    "plugins", "plugins-reference", "plugin-dependencies",
    "plugin-marketplaces", "discover-plugins",
    "code-review",
    "terminal-config", "keybindings",
    "fast-mode", "fullscreen", "voice-dictation", "statusline",
    "model-config", "computer-use", "devcontainer",
    "troubleshoot-install",
}

V03_SLUGS = {
    "github-actions", "gitlab-ci-cd", "github-enterprise-server",
    "slack", "chrome",
    "channels", "channels-reference",
    "remote-control", "deep-links",
    "scheduled-tasks", "routines", "headless",
    "claude-code-on-the-web", "web-quickstart",
    "desktop", "desktop-quickstart", "desktop-scheduled-tasks",
    "vs-code", "jetbrains",
    "ultraplan", "ultrareview",
    "platforms", "agent-teams",
}

V04_SLUGS = {
    "admin-setup", "analytics",
    "amazon-bedrock", "google-vertex-ai", "microsoft-foundry",
    "network-config", "llm-gateway",
    "server-managed-settings",
    "third-party-integrations",
    "legal-and-compliance", "zero-data-retention",
    "champion-kit", "communications-kit",
}

V05_PREFIX = "agent-sdk/"

V06_SLUGS = {
    "changelog", "whats-new/index",
    "whats-new/2026-w13", "whats-new/2026-w14", "whats-new/2026-w15",
    "whats-new/2026-w16", "whats-new/2026-w17", "whats-new/2026-w18",
    "whats-new/2026-w19",
}

VOLUMES = {
    "00": {"name": "全量归档", "file": "00-claude-code-all-in-one.zh-CN.epub", "slugs": None},
    "01": {"name": "核心学习", "file": "01-claude-code-core-learning.zh-CN.epub", "slugs": V01_SLUGS},
    "02": {"name": "受控工作流", "file": "02-claude-code-controlled-workflow.zh-CN.epub", "slugs": V02_SLUGS},
    "03": {"name": "自动化与集成", "file": "03-claude-code-automation-integrations.zh-CN.epub", "slugs": V03_SLUGS},
    "04": {"name": "企业平台", "file": "04-claude-code-enterprise-platform.zh-CN.epub", "slugs": V04_SLUGS},
    "05": {"name": "Agent SDK", "file": "05-claude-code-agent-sdk.zh-CN.epub", "slugs": V05_PREFIX},
    "06": {"name": "最新动态", "file": "06-claude-code-whats-new.zh-CN.epub", "slugs": V06_SLUGS},
}

# Full page list parsed from llms.txt
# Built by make_inventory.py, used by fetch_docs.py
ALL_SLUGS = sorted(
    V01_SLUGS | V02_SLUGS | V03_SLUGS | V04_SLUGS | V06_SLUGS | {
        "agent-sdk/agent-loop", "agent-sdk/claude-code-features",
        "agent-sdk/cost-tracking", "agent-sdk/custom-tools",
        "agent-sdk/file-checkpointing", "agent-sdk/hooks",
        "agent-sdk/hosting", "agent-sdk/mcp",
        "agent-sdk/migration-guide", "agent-sdk/modifying-system-prompts",
        "agent-sdk/observability", "agent-sdk/overview",
        "agent-sdk/permissions", "agent-sdk/plugins",
        "agent-sdk/python", "agent-sdk/quickstart",
        "agent-sdk/secure-deployment", "agent-sdk/sessions",
        "agent-sdk/skills", "agent-sdk/slash-commands",
        "agent-sdk/streaming-output", "agent-sdk/streaming-vs-single-mode",
        "agent-sdk/structured-outputs", "agent-sdk/subagents",
        "agent-sdk/todo-tracking", "agent-sdk/tool-search",
        "agent-sdk/typescript", "agent-sdk/typescript-v2-preview",
        "agent-sdk/user-input",
    }
)

# Paths
CACHE_DIR    = "cache/raw-html"
MARKDOWN_DIR = "markdown"
OUTPUT_DIR   = "output"
STYLES_DIR   = "shared/css"
ASSETS_DIR   = "assets/images"
BUILD_REPORT = "build-report.md"

# Chinese title map extracted from cached HTML <title> tags
TITLE_MAP = {
    "admin-setup": "为您的组织设置 Claude Code",
    "agent-sdk/agent-loop": "代理循环如何工作",
    "agent-sdk/claude-code-features": "在 SDK 中使用 Claude Code 功能",
    "agent-sdk/cost-tracking": "跟踪成本和使用情况",
    "agent-sdk/custom-tools": "为 Claude 提供自定义工具",
    "agent-sdk/file-checkpointing": "Rewind file changes with checkpointing",
    "agent-sdk/hooks": "使用 hooks 拦截和控制代理行为",
    "agent-sdk/hosting": "托管 Agent SDK",
    "agent-sdk/mcp": "使用 MCP 连接外部工具",
    "agent-sdk/migration-guide": "迁移到 Claude Agent SDK",
    "agent-sdk/modifying-system-prompts": "Modifying system prompts",
    "agent-sdk/observability": "Observability with OpenTelemetry",
    "agent-sdk/overview": "Agent SDK 概览",
    "agent-sdk/permissions": "配置权限",
    "agent-sdk/plugins": "SDK 中的 Plugins",
    "agent-sdk/python": "Agent SDK 参考 - Python",
    "agent-sdk/quickstart": "快速开始",
    "agent-sdk/secure-deployment": "Securely deploying AI agents",
    "agent-sdk/sessions": "使用会话",
    "agent-sdk/skills": "SDK 中的 Agent Skills",
    "agent-sdk/slash-commands": "SDK 中的 slash commands",
    "agent-sdk/streaming-output": "实时流式传输响应",
    "agent-sdk/streaming-vs-single-mode": "Streaming Input",
    "agent-sdk/structured-outputs": "Get structured output from agents",
    "agent-sdk/subagents": "SDK 中的子代理",
    "agent-sdk/todo-tracking": "待办事项列表",
    "agent-sdk/tool-search": "Scale to many tools with tool search",
    "agent-sdk/typescript": "Agent SDK 参考 - TypeScript",
    "agent-sdk/typescript-v2-preview": "TypeScript SDK V2 session API（已弃用）",
    "agent-sdk/user-input": "处理批准和用户输入",
    "agent-teams": "协调 Claude Code 会话团队",
    "amazon-bedrock": "Amazon Bedrock 上的 Claude Code",
    "analytics": "使用分析跟踪团队使用情况",
    "authentication": "身份验证",
    "auto-mode-config": "配置自动模式",
    "best-practices": "Claude Code 最佳实践",
    "champion-kit": "Champion kit",
    "changelog": "更新日志",
    "channels": "使用 channels 将事件推送到运行中的会话",
    "channels-reference": "Channels 参考",
    "checkpointing": "文件快照与回退",
    "chrome": "在 Chrome 中使用 Claude Code（测试版）",
    "claude-code-on-the-web": "在网络上使用 Claude Code",
    "claude-directory": "探索 .claude 目录",
    "cli-reference": "CLI 参考",
    "code-review": "Code Review",
    "commands": "命令",
    "common-workflows": "常见工作流程",
    "communications-kit": "通信工具包",
    "computer-use": "让 Claude 从 CLI 使用您的计算机",
    "context-window": "Explore the context window",
    "costs": "有效管理成本",
    "data-usage": "数据使用",
    "debug-your-config": "调试你的配置",
    "deep-links": "从链接启动会话",
    "desktop": "使用 Claude Code Desktop",
    "desktop-quickstart": "开始使用桌面应用",
    "desktop-scheduled-tasks": "Schedule recurring tasks in Claude Code Desktop",
    "devcontainer": "开发容器",
    "discover-plugins": "通过市场发现和安装预构建插件",
    "env-vars": "环境变量",
    "errors": "错误参考",
    "fast-mode": "使用快速模式加快响应速度",
    "features-overview": "扩展 Claude Code",
    "fullscreen": "全屏渲染",
    "github-actions": "Claude Code GitHub Actions",
    "github-enterprise-server": "Claude Code with GitHub Enterprise Server",
    "gitlab-ci-cd": "Claude Code GitLab CI/CD",
    "glossary": "术语表",
    "google-vertex-ai": "Google Vertex AI 上的 Claude Code",
    "headless": "以编程方式运行 Claude Code",
    "hooks": "Hooks 参考",
    "hooks-guide": "使用 hooks 自动化工作流",
    "how-claude-code-works": "Claude Code 如何工作",
    "interactive-mode": "交互模式",
    "jetbrains": "JetBrains IDEs",
    "keybindings": "自定义快捷键",
    "legal-and-compliance": "法律和合规",
    "llm-gateway": "LLM gateway 配置",
    "mcp": "通过 MCP 将 Claude Code 连接到工具",
    "memory": "Claude 如何记住你的项目",
    "microsoft-foundry": "Microsoft Foundry 上的 Claude Code",
    "model-config": "模型配置",
    "monitoring-usage": "监控",
    "network-config": "企业网络配置",
    "output-styles": "输出样式",
    "overview": "Claude Code 概述",
    "permission-modes": "选择权限模式",
    "permissions": "配置权限",
    "platforms": "平台和集成",
    "plugin-dependencies": "约束插件依赖版本",
    "plugin-marketplaces": "创建和分发 plugin marketplace",
    "plugins": "创建插件",
    "plugins-reference": "Plugins 参考",
    "quickstart": "快速开始",
    "remote-control": "使用 Remote Control 从任何设备继续本地会话",
    "routines": "使用例程自动化工作",
    "sandboxing": "Sandboxing",
    "scheduled-tasks": "按计划运行提示词",
    "security": "安全性",
    "server-managed-settings": "配置服务器管理的设置",
    "settings": "Claude Code 设置",
    "setup": "高级设置",
    "skills": "使用 skills 扩展 Claude",
    "slack": "Slack 中的 Claude Code",
    "statusline": "自定义你的状态行",
    "sub-agents": "创建自定义 subagents",
    "terminal-config": "为 Claude Code 配置您的终端",
    "third-party-integrations": "企业部署概览",
    "tools-reference": "工具参考",
    "troubleshoot-install": "排查安装和登录问题",
    "troubleshooting": "故障排除",
    "ultraplan": "使用 ultraplan 在云端规划",
    "ultrareview": "使用 Ultrareview 查找错误",
    "voice-dictation": "语音听写",
    "vs-code": "在 VS Code 中使用 Claude Code",
    "web-quickstart": "在网络上开始使用 Claude Code",
    "whats-new/2026-w13": "Week 13 · March 23–27, 2026",
    "whats-new/2026-w14": "Week 14 · March 30 – April 3, 2026",
    "whats-new/2026-w15": "Week 15 · April 6–10, 2026",
    "whats-new/2026-w16": "第 16 周 · 2026 年 4 月 13–17 日",
    "whats-new/2026-w17": "第17周 · 2026年4月20–24日",
    "whats-new/2026-w18": "第 18 周 · 2026 年 4 月 27 日 – 5 月 1 日",
    "whats-new/2026-w19": "第19周 · 2026年5月4–8日",
    "whats-new/index": "最新动态",
    "zero-data-retention": "零数据保留",
}

# Slugs that fell back to English (no zh-CN version available)
FALLBACK_EN_SLUGS = {
    "agent-sdk/file-checkpointing", "agent-sdk/modifying-system-prompts",
    "agent-sdk/observability", "agent-sdk/secure-deployment",
    "agent-sdk/streaming-vs-single-mode", "agent-sdk/structured-outputs",
    "agent-sdk/tool-search",
    "context-window", "desktop-scheduled-tasks",
    "github-enterprise-server",
    "whats-new/2026-w13", "whats-new/2026-w14", "whats-new/2026-w15",
}

# Legacy alias
MVP_PAGES = [{"slug": s, "title": s, "order": i} for i, s in enumerate(V01_SLUGS)]
PAGES = MVP_PAGES

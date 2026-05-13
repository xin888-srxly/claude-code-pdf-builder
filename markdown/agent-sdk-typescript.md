# agent-sdk/typescript

> 来源: https://code.claude.com/docs/zh-CN/agent-sdk/typescript  
> 抓取日期: 2026-05-10 15:50 UTC  
> 语言: zh-CN

## 安装

SDK 为您的平台捆绑了一个本地 Claude Code 二进制文件，作为可选依赖项，例如 `@anthropic-ai/claude-agent-sdk-darwin-arm64`。您无需单独安装 Claude Code。如果您的包管理器跳过可选依赖项，SDK 会抛出 `Native CLI binary for <platform> not found`；改为将 [`pathToClaudeCodeExecutable`](#options) 设置为单独安装的 `claude` 二进制文件。

## 函数

### `query()`

与 Claude Code 交互的主要函数。创建一个异步生成器，在消息到达时流式传输消息。

#### 参数

| 参数 | 类型 | 描述 |
| --- | --- | --- |
| `prompt` | `string | AsyncIterable<`[`SDKUserMessage`](#sdkusermessage)`>` | 输入提示，可以是字符串或异步可迭代对象（用于流式模式） |
| `options` | [`Options`](#options) | 可选配置对象（请参阅下面的 Options 类型） |

#### 返回值

返回一个 [`Query`](#query-object) 对象，该对象扩展 `AsyncGenerator<`[`SDKMessage`](#sdkmessage)`, void>`，并具有其他方法。

### `startup()`

通过生成 CLI 子进程并在提示可用之前完成初始化握手来预热 CLI 子进程。返回的 [`WarmQuery`](#warmquery) 句柄稍后接受提示并将其写入已准备好的进程，因此第一个 `query()` 调用解析时无需支付子进程生成和初始化成本。

#### 参数

| 参数 | 类型 | 描述 |
| --- | --- | --- |
| `options` | [`Options`](#options) | 可选配置对象。与 `query()` 的 `options` 参数相同 |
| `initializeTimeoutMs` | `number` | 等待子进程初始化的最长时间（毫秒）。默认为 `60000`。如果初始化未在规定时间内完成，promise 将以超时错误拒绝 |

#### 返回值

返回一个 `Promise<`[`WarmQuery`](#warmquery)`>`，在子进程生成并完成其初始化握手后解析。

#### 示例

早期调用 `startup()`，例如在应用程序启动时，然后在提示准备好后在返回的句柄上调用 `.query()`。这会将子进程生成和初始化移出关键路径。

### `tool()`

为与 SDK MCP 服务器一起使用创建类型安全的 MCP 工具定义。

#### 参数

| 参数 | 类型 | 描述 |
| --- | --- | --- |
| `name` | `string` | 工具的名称 |
| `description` | `string` | 工具功能的描述 |
| `inputSchema` | `Schema extends AnyZodRawShape` | 定义工具输入参数的 Zod 架构（支持 Zod 3 和 Zod 4） |
| `handler` | `(args, extra) => Promise<`[`CallToolResult`](#calltoolresult)`>` | 执行工具逻辑的异步函数 |
| `extras` | `{ annotations?:` [`ToolAnnotations`](#toolannotations) `}` | 可选的 MCP 工具注释，为客户端提供行为提示 |

#### `ToolAnnotations`

从 `@modelcontextprotocol/sdk/types.js` 重新导出。所有字段都是可选提示；客户端不应依赖它们做出安全决策。

| 字段 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `title` | `string` | `undefined` | 工具的人类可读标题 |
| `readOnlyHint` | `boolean` | `false` | 如果为 `true`，工具不会修改其环境 |
| `destructiveHint` | `boolean` | `true` | 如果为 `true`，工具可能执行破坏性更新（仅在 `readOnlyHint` 为 `false` 时有意义） |
| `idempotentHint` | `boolean` | `false` | 如果为 `true`，使用相同参数的重复调用没有额外效果（仅在 `readOnlyHint` 为 `false` 时有意义） |
| `openWorldHint` | `boolean` | `true` | 如果为 `true`，工具与外部实体交互（例如，网络搜索）。如果为 `false`，工具的域是封闭的（例如，内存工具） |

### `createSdkMcpServer()`

创建在与应用程序相同的进程中运行的 MCP 服务器实例。

#### 参数

| 参数 | 类型 | 描述 |
| --- | --- | --- |
| `options.name` | `string` | MCP 服务器的名称 |
| `options.version` | `string` | 可选版本字符串 |
| `options.tools` | `Array<SdkMcpToolDefinition>` | 使用 [`tool()`](#tool) 创建的工具定义数组 |

### `listSessions()`

发现并列出具有轻量级元数据的过去会话。按项目目录筛选或列出所有项目中的会话。

#### 参数

| 参数 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `options.dir` | `string` | `undefined` | 列出会话的目录。省略时，返回所有项目中的会话 |
| `options.limit` | `number` | `undefined` | 要返回的最大会话数 |
| `options.includeWorktrees` | `boolean` | `true` | 当 `dir` 在 git 存储库内时，包括来自所有 worktree 路径的会话 |

#### 返回类型：`SDKSessionInfo`

| 属性 | 类型 | 描述 |
| --- | --- | --- |
| `sessionId` | `string` | 唯一会话标识符 (UUID) |
| `summary` | `string` | 显示标题：自定义标题、自动生成的摘要或第一个提示 |
| `lastModified` | `number` | 上次修改时间（自纪元以来的毫秒数） |
| `fileSize` | `number | undefined` | 会话文件大小（字节）。仅对本地 JSONL 存储进行填充 |
| `customTitle` | `string | undefined` | 用户设置的会话标题（通过 `/rename`） |
| `firstPrompt` | `string | undefined` | 会话中的第一个有意义的用户提示 |
| `gitBranch` | `string | undefined` | 会话结束时的 git 分支 |
| `cwd` | `string | undefined` | 会话的工作目录 |
| `tag` | `string | undefined` | 用户设置的会话标签（请参阅 [`tagSession()`](#tagsession)） |
| `createdAt` | `number | undefined` | 创建时间（自纪元以来的毫秒数），来自第一个条目的时间戳 |

#### 示例

打印项目的 10 个最近会话。结果按 `lastModified` 降序排序，因此第一项是最新的。省略 `dir` 以搜索所有项目。

### `getSessionMessages()`

从过去的会话记录中读取用户和助手消息。

#### 参数

| 参数 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `sessionId` | `string` | 必需 | 要读取的会话 UUID（请参阅 `listSessions()`） |
| `options.dir` | `string` | `undefined` | 查找会话的项目目录。省略时，搜索所有项目 |
| `options.limit` | `number` | `undefined` | 要返回的最大消息数 |
| `options.offset` | `number` | `undefined` | 从开始跳过的消息数 |

#### 返回类型：`SessionMessage`

| 属性 | 类型 | 描述 |
| --- | --- | --- |
| `type` | `"user" | "assistant"` | 消息角色 |
| `uuid` | `string` | 唯一消息标识符 |
| `session_id` | `string` | 此消息所属的会话 |
| `message` | `unknown` | 来自记录的原始消息有效负载 |
| `parent_tool_use_id` | `null` | 保留 |

#### 示例

### `getSessionInfo()`

按 ID 读取单个会话的元数据，无需扫描完整项目目录。

#### 参数

| 参数 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `sessionId` | `string` | 必需 | 要查找的会话 UUID |
| `options.dir` | `string` | `undefined` | 项目目录路径。省略时，搜索所有项目目录 |

返回 [`SDKSessionInfo`](#return-type-sdksessioninfo)，如果找不到会话，则返回 `undefined`。

### `renameSession()`

通过附加自定义标题条目来重命名会话。重复调用是安全的；最新的标题获胜。

#### 参数

| 参数 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `sessionId` | `string` | 必需 | 要重命名的会话 UUID |
| `title` | `string` | 必需 | 新标题。修剪空格后必须非空 |
| `options.dir` | `string` | `undefined` | 项目目录路径。省略时，搜索所有项目目录 |

### `tagSession()`

标记会话。传递 `null` 以清除标签。重复调用是安全的；最新的标签获胜。

#### 参数

| 参数 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `sessionId` | `string` | 必需 | 要标记的会话 UUID |
| `tag` | `string | null` | 必需 | 标签字符串，或 `null` 以清除 |
| `options.dir` | `string` | `undefined` | 项目目录路径。省略时，搜索所有项目目录 |

### `resolveSettings()`

使用与 CLI 相同的合并引擎为给定目录解析有效的 Claude Code 设置，无需生成 Claude CLI。在调用 `query()` 之前使用它来检查 `query()` 调用将看到的配置。

此函数处于 alpha 阶段，其 API 在稳定之前可能会更改。它读取 MDM 源，包括 macOS plist 和 Windows HKLM/HKCU，以与 CLI 启动保持一致，但不执行管理员配置的 `policyHelper` 子进程。`permissions.defaultMode` 字段从所有层级（包括项目设置）按原样返回。CLI 在遵守升级权限模式之前应用的信任过滤器不被应用。

#### 参数

`resolveSettings()` 接受单个选项对象。所有字段都是可选的。

| 参数 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `options.cwd` | `string` | `process.cwd()` | 用于解析项目和本地设置的相对目录 |
| `options.settingSources` | [`SettingSource`](#settingsource)`[]` | 所有源 | 要加载的文件系统源。传递 `[]` 以跳过用户、项目和本地设置。托管策略设置在所有情况下都会加载 |
| `options.managedSettings` | `Settings` | `undefined` | 在托管策略优先级别合并的限制性策略层设置。非限制性密钥（如 `model`）会被静默删除 |
| `options.serverManagedSettings` | `Settings` | `undefined` | 来自 `/api/claude_code/settings` 的服务器托管设置有效负载。非限制性密钥不经过滤地通过 |

#### 返回类型：`ResolvedSettings`

`resolveSettings()` 返回一个对象，描述合并的设置和为每个密钥提供的源。

| 属性 | 类型 | 描述 |
| --- | --- | --- |
| `effective` | `Settings` | 在按优先级顺序应用所有启用的源后合并的设置 |
| `provenance` | `Partial<Record<keyof Settings, ProvenanceEntry>>` | 对于 `effective` 中的每个顶级密钥，哪个源提供了该值 |
| `sources` | `Array<{ source, settings, path?, policyOrigin? }>` | 每个源的原始设置，按从最低到最高优先级排序 |

#### 示例

下面的示例为项目目录解析设置，并打印控制清理周期的源。

## 类型

### `Options`

`query()` 函数的配置对象。

| 属性 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `abortController` | `AbortController` | `new AbortController()` | 用于取消操作的控制器 |
| `additionalDirectories` | `string[]` | `[]` | Claude 可以访问的其他目录 |
| `agent` | `string` | `undefined` | 主线程的代理名称。代理必须在 `agents` 选项或设置中定义 |
| `agents` | `Record<string, [`AgentDefinition`](#agentdefinition)>` | `undefined` | 以编程方式定义子代理 |
| `allowDangerouslySkipPermissions` | `boolean` | `false` | 启用绕过权限。使用 `permissionMode: 'bypassPermissions'` 时需要 |
| `allowedTools` | `string[]` | `[]` | 无需提示即可自动批准的工具。这不会将 Claude 限制为仅这些工具；未列出的工具会通过 `permissionMode` 和 `canUseTool` 进行处理。使用 `disallowedTools` 阻止工具。请参阅[权限](/docs/zh-CN/agent-sdk/permissions#allow-and-deny-rules) |
| `betas` | [`SdkBeta`](#sdkbeta)`[]` | `[]` | 启用测试功能 |
| `canUseTool` | [`CanUseTool`](#canusetool) | `undefined` | 工具使用的自定义权限函数 |
| `continue` | `boolean` | `false` | 继续最近的对话 |
| `cwd` | `string` | `process.cwd()` | 当前工作目录 |
| `debug` | `boolean` | `false` | 为 Claude Code 进程启用调试模式 |
| `debugFile` | `string` | `undefined` | 将调试日志写入特定文件路径。隐式启用调试模式 |
| `disallowedTools` | `string[]` | `[]` | 始终拒绝的工具。拒绝规则首先检查并覆盖 `allowedTools` 和 `permissionMode`（包括 `bypassPermissions`） |
| `effort` | `'low' | 'medium' | 'high' | 'xhigh' | 'max'` | `'high'` | 控制 Claude 在其响应中投入的努力程度。与自适应思考一起工作以指导思考深度 |
| `enableFileCheckpointing` | `boolean` | `false` | 启用文件更改跟踪以进行回滚。请参阅[文件检查点](/docs/zh-CN/agent-sdk/file-checkpointing) |
| `env` | `Record<string, string | undefined>` | `process.env` | 环境变量。请参阅[环境变量](/docs/zh-CN/env-vars)了解底层 CLI 读取的变量，以及[处理缓慢或停滞的 API 响应](#handle-slow-or-stalled-api-responses)了解与超时相关的变量。设置 `CLAUDE_AGENT_SDK_CLIENT_APP` 以在 User-Agent 标头中标识您的应用 |
| `executable` | `'bun' | 'deno' | 'node'` | 自动检测 | 要使用的 JavaScript 运行时 |
| `executableArgs` | `string[]` | `[]` | 传递给可执行文件的参数 |
| `extraArgs` | `Record<string, string | null>` | `{}` | 其他参数 |
| `fallbackModel` | `string` | `undefined` | 主模型失败时使用的模型 |
| `forkSession` | `boolean` | `false` | 使用 `resume` 恢复时，分叉到新会话 ID 而不是继续原始会话 |
| `hooks` | `Partial<Record<`[`HookEvent`](#hookevent)`,` [`HookCallbackMatcher`](#hookcallbackmatcher)`[]>>` | `{}` | 事件的 Hook 回调 |
| `includePartialMessages` | `boolean` | `false` | 包括部分消息事件 |
| `maxBudgetUsd` | `number` | `undefined` | 当客户端成本估计达到此 USD 值时停止查询。与 `total_cost_usd` 的相同估计进行比较；请参阅[跟踪成本和使用情况](/docs/zh-CN/agent-sdk/cost-tracking)了解准确性注意事项 |
| `maxThinkingTokens` | `number` | `undefined` | *已弃用：* 改用 `thinking`。思考过程的最大令牌数 |
| `maxTurns` | `number` | `undefined` | 最大代理轮次（工具使用往返） |
| `mcpServers` | `Record<string, [`McpServerConfig`](#mcpserverconfig)>` | `{}` | MCP 服务器配置 |
| `model` | `string` | CLI 的默认值 | 要使用的 Claude 模型 |
| `outputFormat` | `{ type: 'json_schema', schema: JSONSchema }` | `undefined` | 为代理结果定义输出格式。请参阅[结构化输出](/docs/zh-CN/agent-sdk/structured-outputs)了解详情 |
| `pathToClaudeCodeExecutable` | `string` | 从捆绑的本地二进制文件自动解析 | Claude Code 可执行文件的路径。仅在安装期间跳过可选依赖项或您的平台不在支持的集合中时需要 |
| `permissionMode` | [`PermissionMode`](#permissionmode) | `'default'` | 会话的权限模式 |
| `permissionPromptToolName` | `string` | `undefined` | 权限提示的 MCP 工具名称 |
| `persistSession` | `boolean` | `true` | 当为 `false` 时，禁用会话持久化到磁盘。会话之后无法恢复 |
| `plugins` | [`SdkPluginConfig`](#sdkpluginconfig)`[]` | `[]` | 从本地路径加载自定义插件。请参阅[plugins](/docs/zh-CN/agent-sdk/plugins)了解详情 |
| `promptSuggestions` | `boolean` | `false` | 启用提示建议。在每个轮次后发出 `prompt_suggestion` 消息，包含预测的下一个用户提示 |
| `resume` | `string` | `undefined` | 要恢复的会话 ID |
| `resumeSessionAt` | `string` | `undefined` | 在特定消息 UUID 处恢复会话 |
| `sandbox` | [`SandboxSettings`](#sandboxsettings) | `undefined` | 以编程方式配置沙箱行为。请参阅[沙箱设置](#sandboxsettings)了解详情 |
| `sessionId` | `string` | 自动生成 | 为会话使用特定的 UUID 而不是自动生成一个 |
| `sessionStore` | [`SessionStore`](/docs/zh-CN/agent-sdk/session-storage#the-sessionstore-interface) | `undefined` | 将会话记录镜像到外部后端，以便任何主机都可以恢复它们。请参阅[将会话持久化到外部存储](/docs/zh-CN/agent-sdk/session-storage) |
| `settings` | `string | Settings` | `undefined` | 内联[设置](/docs/zh-CN/settings)对象或设置文件的路径。填充[优先级顺序](/docs/zh-CN/settings#settings-precedence)中的标志设置层。使用 [`applyFlagSettings()`](#applyflagsettings) 在运行时更改 |
| `settingSources` | [`SettingSource`](#settingsource)`[]` | CLI 默认值（所有源） | 控制加载哪些文件系统设置。传递 `[]` 以禁用用户、项目和本地设置。无论如何都会加载托管策略设置。请参阅[使用 Claude Code 功能](/docs/zh-CN/agent-sdk/claude-code-features#what-settingsources-does-not-control) |
| `skills` | `string[] | 'all'` | `undefined` | 会话可用的技能。传递 `'all'` 以启用每个发现的技能，或传递技能名称列表。设置后，SDK 会自动启用 Skill 工具，无需在 `allowedTools` 中列出。请参阅[Skills](/docs/zh-CN/agent-sdk/skills) |
| `spawnClaudeCodeProcess` | `(options: SpawnOptions) => SpawnedProcess` | `undefined` | 用于生成 Claude Code 进程的自定义函数。用于在 VM、容器或远程环境中运行 Claude Code |
| `stderr` | `(data: string) => void` | `undefined` | stderr 输出的回调 |
| `strictMcpConfig` | `boolean` | `false` | 强制执行严格的 MCP 验证 |
| `systemPrompt` | `string | { type: 'preset'; preset: 'claude_code'; append?: string; excludeDynamicSections?: boolean }` | `undefined`（最小提示） | 系统提示配置。传递字符串以获取自定义提示，或 `{ type: 'preset', preset: 'claude_code' }` 以使用 Claude Code 的系统提示。使用预设对象形式时，添加 `append` 以使用其他说明扩展它，并设置 `excludeDynamicSections: true` 以将每个会话上下文移到第一条用户消息中，以便[更好地跨机器重用提示缓存](/docs/zh-CN/agent-sdk/modifying-system-prompts#improve-prompt-caching-across-users-and-machines) |
| `thinking` | [`ThinkingConfig`](#thinkingconfig) | 支持的模型为 `{ type: 'adaptive' }` | 控制 Claude 的思考/推理行为。请参阅 [`ThinkingConfig`](#thinkingconfig) 了解选项 |
| `toolConfig` | [`ToolConfig`](#toolconfig) | `undefined` | 内置工具行为的配置。请参阅 [`ToolConfig`](#toolconfig) 了解详情 |
| `tools` | `string[] | { type: 'preset'; preset: 'claude_code' }` | `undefined` | 工具配置。传递工具名称数组或使用预设获取 Claude Code 的默认工具 |

#### 处理缓慢或停滞的 API 响应

CLI 子进程读取多个环境变量，这些变量控制 API 超时和停滞检测。通过 `env` 选项传递它们：

- `API_TIMEOUT_MS`：Anthropic 客户端上的每个请求超时，以毫秒为单位。默认 `600000`。适用于主循环和所有子代理。
- `CLAUDE_CODE_MAX_RETRIES`：最大 API 重试次数。默认 `10`。每次重试都有自己的 `API_TIMEOUT_MS` 窗口，因此最坏情况下的实际时间大约是 `API_TIMEOUT_MS × (CLAUDE_CODE_MAX_RETRIES + 1)` 加上退避。
- `CLAUDE_ASYNC_AGENT_STALL_TIMEOUT_MS`：使用 `run_in_background` 启动的子代理的停滞监视程序。默认 `600000`。在每个流事件上重置；在停滞时中止子代理，将任务标记为失败，并将错误与任何部分结果一起呈现给父级。不适用于同步子代理。
- `CLAUDE_ENABLE_STREAM_WATCHDOG=1` 与 `CLAUDE_STREAM_IDLE_TIMEOUT_MS`：当标头已到达但响应正文停止流式传输时中止请求。默认关闭。`CLAUDE_STREAM_IDLE_TIMEOUT_MS` 默认为 `300000` 并被限制为该最小值。中止的请求通过正常重试路径进行。

### `Query` 对象

由 `query()` 函数返回的接口。

#### 方法

| 方法 | 描述 |
| --- | --- |
| `interrupt()` | 中断查询（仅在流式输入模式下可用） |
| `rewindFiles(userMessageId, options?)` | 将文件恢复到指定用户消息时的状态。传递 `{ dryRun: true }` 以预览更改。需要 `enableFileCheckpointing: true`。请参阅[文件检查点](/docs/zh-CN/agent-sdk/file-checkpointing) |
| `setPermissionMode()` | 更改权限模式（仅在流式输入模式下可用） |
| `setModel()` | 更改模型（仅在流式输入模式下可用） |
| `setMaxThinkingTokens()` | *已弃用：* 改用 `thinking` 选项。更改最大思考令牌数 |
| `applyFlagSettings(settings)` | 在运行时将设置合并到会话的标志设置层中（仅在流式输入模式下可用）。请参阅 [`applyFlagSettings()`](#applyflagsettings) |
| `initializationResult()` | 返回完整的初始化结果，包括支持的命令、模型、帐户信息和输出样式配置 |
| `supportedCommands()` | 返回可用的 slash commands |
| `supportedModels()` | 返回具有显示信息的可用模型 |
| `supportedAgents()` | 返回可用的子代理作为 [`AgentInfo`](#agentinfo)`[]` |
| `mcpServerStatus()` | 返回连接的 MCP 服务器的状态 |
| `accountInfo()` | 返回帐户信息 |
| `reconnectMcpServer(serverName)` | 按名称重新连接 MCP 服务器 |
| `toggleMcpServer(serverName, enabled)` | 按名称启用或禁用 MCP 服务器 |
| `setMcpServers(servers)` | 动态替换此会话的 MCP 服务器集。返回有关添加、删除的服务器和任何错误的信息 |
| `streamInput(stream)` | 将输入消息流式传输到查询以进行多轮对话 |
| `stopTask(taskId)` | 按 ID 停止运行的后台任务 |
| `close()` | 关闭查询并终止底层进程。强制结束查询并清理所有资源 |

#### `applyFlagSettings()`

在运行的会话上更改任何[设置](/docs/zh-CN/settings)而无需重新启动查询。当没有专用设置器的设置需要在会话中期更改时使用它，例如在代理读取不受信任的输入后收紧 `permissions`。`setModel()` 和 `setPermissionMode()` 是这两个键的专用设置器；`applyFlagSettings()` 是接受任何设置键子集的通用形式，在此处传递 `model` 的行为与 `setModel()` 相同。
这些值被写入标志设置层，这是内联 `query()` 的 `settings` 选项在启动时填充的同一层。标志设置位于[设置优先级顺序](/docs/zh-CN/settings#settings-precedence)的顶部附近：它们覆盖用户、项目和本地设置，只有托管策略设置可以覆盖它们。这与[优先级部分](#settings-precedence)称为编程选项的层相同。
连续调用浅合并顶级键。第二次调用 `{ permissions: {...} }` 会替换先前调用中的整个 `permissions` 对象，而不是深度合并到其中。要从标志层清除键并回退到较低优先级源，请为该键传递 `null`。传递 `undefined` 无效，因为 JSON 序列化会将其删除。
仅在流式输入模式下可用，与 `setModel()` 和 `setPermissionMode()` 的约束相同。
下面的示例在会话中期切换活动模型，然后清除覆盖，以便模型回退到用户或项目设置指定的任何内容。

`applyFlagSettings()` 仅适用于 TypeScript。Python SDK 不公开等效方法。

### `WarmQuery`

由 [`startup()`](#startup) 返回的句柄。子进程已生成并初始化，因此在此句柄上调用 `query()` 会直接将提示写入准备好的进程，无需启动延迟。

#### 方法

| 方法 | 描述 |
| --- | --- |
| `query(prompt)` | 向预热的子进程发送提示并返回 [`Query`](#query-object)。每个 `WarmQuery` 只能调用一次 |
| `close()` | 关闭子进程而不发送提示。使用此方法丢弃不再需要的预热查询 |

`WarmQuery` 实现 `AsyncDisposable`，因此可以与 `await using` 一起使用以进行自动清理。

### `SDKControlInitializeResponse`

`initializationResult()` 的返回类型。包含会话初始化数据。

### `AgentDefinition`

以编程方式定义的子代理的配置。

| 字段 | 必需 | 描述 |
| --- | --- | --- |
| `description` | 是 | 何时使用此代理的自然语言描述 |
| `tools` | 否 | 允许的工具名称数组。如果省略，继承父级的所有工具。要将 Skills 预加载到代理的上下文中，请使用 `skills` 字段而不是在此处列出 `'Skill'` |
| `disallowedTools` | 否 | 要为此代理明确禁止的工具名称数组 |
| `prompt` | 是 | 代理的系统提示 |
| `model` | 否 | 此代理的模型覆盖。接受别名，如 `'sonnet'`、`'opus'`、`'haiku'`、`'inherit'`，或完整的模型 ID。如果省略或 `'inherit'`，使用主模型 |
| `mcpServers` | 否 | 此代理的 MCP 服务器规范 |
| `skills` | 否 | 要预加载到代理上下文中的技能名称数组 |
| `initialPrompt` | 否 | 当此代理作为主线程代理运行时，自动提交为第一个用户轮次 |
| `maxTurns` | 否 | 停止前的最大代理轮次数（API 往返） |
| `background` | 否 | 调用时将此代理作为非阻塞后台任务运行 |
| `memory` | 否 | 此代理的内存源：`'user'`、`'project'` 或 `'local'` |
| `effort` | 否 | 此代理的推理努力级别。接受命名级别或整数 |
| `permissionMode` | 否 | 此代理内工具执行的权限模式。请参阅 [`PermissionMode`](#permissionmode) |
| `criticalSystemReminder_EXPERIMENTAL` | 否 | 实验性：添加到系统提示的关键提醒 |

### `AgentMcpServerSpec`

指定子代理可用的 MCP 服务器。可以是服务器名称（字符串，引用父级 `mcpServers` 配置中的服务器）或内联服务器配置记录，将服务器名称映射到配置。
其中 `McpServerConfigForProcessTransport` 是 `McpStdioServerConfig | McpSSEServerConfig | McpHttpServerConfig | McpSdkServerConfig`。

### `SettingSource`

控制 SDK 从哪些基于文件系统的配置源加载设置。

| 值 | 描述 | 位置 |
| --- | --- | --- |
| `'user'` | 全局用户设置 | `~/.claude/settings.json` |
| `'project'` | 共享项目设置（版本控制） | `.claude/settings.json` |
| `'local'` | 本地项目设置（gitignored） | `.claude/settings.local.json` |

#### 默认行为

当 `settingSources` 被省略或 `undefined` 时，`query()` 加载与 Claude Code CLI 相同的文件系统设置：用户、项目和本地。在所有情况下都会加载托管策略设置。请参阅[settingSources 不控制的内容](/docs/zh-CN/agent-sdk/claude-code-features#what-settingsources-does-not-control)了解无论此选项如何都会读取的输入，以及如何禁用它们。

#### 为什么使用 settingSources

**禁用文件系统设置：**
**显式加载所有文件系统设置：**
**仅加载特定设置源：**
**测试和 CI 环境：**
**仅 SDK 应用程序：**
**加载 CLAUDE.md 项目说明：**

#### 设置优先级

加载多个源时，设置按此优先级合并（从高到低）：

1. 本地设置（`.claude/settings.local.json`）
2. 项目设置（`.claude/settings.json`）
3. 用户设置（`~/.claude/settings.json`）

编程选项（如 `agents`、`allowedTools` 和 `settings`）覆盖用户、项目和本地文件系统设置。托管策略设置优先于编程选项。

### `PermissionMode`

### `CanUseTool`

用于控制工具使用的自定义权限函数类型。

| 选项 | 类型 | 描述 |
| --- | --- | --- |
| `signal` | `AbortSignal` | 如果应中止操作，则发出信号 |
| `suggestions` | [`PermissionUpdate`](#permissionupdate)`[]` | 建议的权限更新，以便用户不会再次被提示此工具。Bash 提示包括一个建议，其中包含 `localSettings` [目标](#permissionupdatedestination)，因此在 `updatedPermissions` 中返回它会将规则写入 `.claude/settings.local.json` 并在会话中持久化。 |
| `blockedPath` | `string` | 触发权限请求的文件路径（如果适用） |
| `decisionReason` | `string` | 解释为什么触发此权限请求 |
| `toolUseID` | `string` | 此特定工具调用在助手消息中的唯一标识符 |
| `agentID` | `string` | 如果在子代理中运行，子代理的 ID |

### `PermissionResult`

权限检查的结果。

### `ToolConfig`

内置工具行为的配置。

| 字段 | 类型 | 描述 |
| --- | --- | --- |
| `askUserQuestion.previewFormat` | `'markdown' | 'html'` | 选择加入 [`AskUserQuestion`](/docs/zh-CN/agent-sdk/user-input#question-format) 选项上的 `preview` 字段并设置其内容格式。未设置时，Claude 不发出预览 |

### `McpServerConfig`

MCP 服务器的配置。

#### `McpStdioServerConfig`

#### `McpSSEServerConfig`

#### `McpHttpServerConfig`

#### `McpSdkServerConfigWithInstance`

#### `McpClaudeAIProxyServerConfig`

### `SdkPluginConfig`

SDK 中加载插件的配置。

| 字段 | 类型 | 描述 |
| --- | --- | --- |
| `type` | `'local'` | 必须为 `'local'`（目前仅支持本地插件） |
| `path` | `string` | 插件目录的绝对或相对路径 |

**示例：**
有关创建和使用插件的完整信息，请参阅[plugins](/docs/zh-CN/agent-sdk/plugins)。

## 消息类型

### `SDKMessage`

查询返回的所有可能消息的联合类型。

### `SDKAssistantMessage`

助手响应消息。
`message` 字段是来自 Anthropic SDK 的 [`BetaMessage`](https://platform.claude.com/docs/zh-CN/api/messages/create)。它包括 `id`、`content`、`model`、`stop_reason` 和 `usage` 等字段。
`SDKAssistantMessageError` 是以下之一：`'authentication_failed'`、`'oauth_org_not_allowed'`、`'billing_error'`、`'rate_limit'`、`'invalid_request'`、`'server_error'`、`'max_output_tokens'` 或 `'unknown'`。

### `SDKUserMessage`

用户输入消息。
将 `shouldQuery` 设置为 `false` 以将消息附加到记录中而不触发助手轮次。消息被保留并合并到下一个触发轮次的用户消息中。使用此方法注入上下文，例如您在带外运行的命令的输出，而无需在其上花费模型调用。

### `SDKUserMessageReplay`

具有必需 UUID 的重放用户消息。

### `SDKResultMessage`

最终结果消息。
`origin` 字段转发触发此结果的用户消息的 [`SDKMessageOrigin`](#sdkmessageorigin)。当后台任务完成且 SDK 注入合成后续轮次时，生成的 `SDKResultMessage` 携带 `origin: { kind: "task-notification" }`。检查此字段以区分回答您的提示的结果与为后台任务后续操作发出的结果，以便您可以路由或抑制后者。对于在任何用户轮次之前发出的结果（例如启动错误），该字段不存在。
当 `PreToolUse` hook 返回 `permissionDecision: "defer"` 时，结果具有 `stop_reason: "tool_deferred"` 和 `deferred_tool_use` 携带待处理工具的 `id`、`name` 和 `input`。读取此字段以在您自己的 UI 中显示请求，然后使用相同的 `session_id` 恢复以继续。有关完整的往返过程，请参阅[稍后延迟工具调用](/docs/zh-CN/hooks#defer-a-tool-call-for-later)。

### `SDKSystemMessage`

系统初始化消息。

### `SDKPartialAssistantMessage`

流式部分消息（仅当 `includePartialMessages` 为 true 时）。

### `SDKCompactBoundaryMessage`

指示对话压缩边界的消息。

### `SDKPluginInstallMessage`

插件安装进度事件。当设置 [`CLAUDE_CODE_SYNC_PLUGIN_INSTALL`](/docs/zh-CN/env-vars) 时发出，以便您的 Agent SDK 应用程序可以在第一个轮次之前跟踪市场插件安装。`started` 和 `completed` 状态括起整体安装。`installed` 和 `failed` 状态报告单个市场并包括 `name`。

### `SDKPermissionDeniedMessage`

当权限系统自动拒绝工具调用而不显示交互式提示时发出的流事件。使用它在发生时在您的 UI 中呈现拒绝，而不仅仅观察随后的 `is_error` 工具结果。交互式询问路径通过 [`canUseTool`](#canusetool) 回调单独到达您的应用程序。由 `PreToolUse` hook 发出的拒绝不会通过此事件报告。
此事件需要 Claude Code v2.1.136 或更高版本。

| 字段 | 类型 | 描述 |
| --- | --- | --- |
| `tool_name` | `string` | 被拒绝的工具的名称 |
| `tool_use_id` | `string` | 此拒绝回答的 `tool_use` 块的 ID |
| `agent_id` | `string` | 当拒绝的调用源自子代理内部时的子代理 ID。镜像 `can_use_tool` 上的字段以进行主机端路由 |
| `decision_reason_type` | `string` | 决定组件的鉴别器，例如 `"rule"`、`"mode"`、`"classifier"` 或 `"asyncAgent"` |
| `decision_reason` | `string` | 来自决定组件的人类可读原因（如果可用） |
| `message` | `string` | 在 `tool_result` 中返回给模型的拒绝消息 |

### `SDKPermissionDenial`

有关被拒绝的工具使用的信息。

### `SDKMessageOrigin`

用户角色消息的来源。这在 [`SDKUserMessage`](#sdkusermessage) 上显示为 `origin`，并转发到相应的 [`SDKResultMessage`](#sdkresultmessage)，以便您可以判断给定轮次的触发因素。

| `kind` | 含义 |
| --- | --- |
| `human` | 来自最终用户的直接输入。在用户消息上，缺少的 `origin` 也表示人工输入。 |
| `channel` | 消息到达[频道](/docs/zh-CN/channels)。`server` 是源 MCP 服务器名称。 |
| `peer` | 来自另一个代理会话的消息，通过 `SendMessage`。`from` 是发送者地址；`name` 是发送者的显示名称（如果可用）。 |
| `task-notification` | 后台任务完成后注入的合成轮次。请参阅 [`SDKTaskNotificationMessage`](#sdktasknotificationmessage)。 |
| `coordinator` | 来自[代理团队](/docs/zh-CN/agent-teams)中的团队协调员的消息。 |

## Hook 类型

有关使用 hooks 的综合指南，包括示例和常见模式，请参阅 [Hooks 指南](/docs/zh-CN/agent-sdk/hooks)。

### `HookEvent`

可用的 hook 事件。

### `HookCallback`

Hook 回调函数类型。

### `HookCallbackMatcher`

带有可选匹配器的 Hook 配置。

### `HookInput`

所有 hook 输入类型的联合类型。

### `BaseHookInput`

所有 hook 输入类型扩展的基本接口。

#### `PreToolUseHookInput`

#### `PostToolUseHookInput`

#### `PostToolUseFailureHookInput`

#### `PostToolBatchHookInput`

在批处理中的每个工具调用都已解决后触发一次，在下一个模型请求之前。`tool_response` 携带序列化的 `tool_result` 内容，模型会看到该内容；其形状与 `PostToolUseHookInput` 的结构化 `Output` 对象不同。

#### `NotificationHookInput`

#### `UserPromptSubmitHookInput`

#### `SessionStartHookInput`

#### `SessionEndHookInput`

#### `StopHookInput`

#### `SubagentStartHookInput`

#### `SubagentStopHookInput`

#### `PreCompactHookInput`

#### `PermissionRequestHookInput`

#### `SetupHookInput`

#### `TeammateIdleHookInput`

#### `TaskCompletedHookInput`

#### `ConfigChangeHookInput`

#### `WorktreeCreateHookInput`

#### `WorktreeRemoveHookInput`

### `HookJSONOutput`

Hook 返回值。

#### `AsyncHookJSONOutput`

#### `SyncHookJSONOutput`

## 工具输入类型

所有内置 Claude Code 工具的输入架构文档。这些类型从 `@anthropic-ai/claude-agent-sdk` 导出，可用于类型安全的工具交互。

### `ToolInputSchemas`

所有工具输入类型的联合，从 `@anthropic-ai/claude-agent-sdk` 导出。

### Agent

**工具名称：** `Agent`（之前为 `Task`，仍然接受作为别名）
启动新代理以自主处理复杂的多步骤任务。

### AskUserQuestion

**工具名称：** `AskUserQuestion`
在执行期间向用户提出澄清问题。请参阅[处理批准和用户输入](/docs/zh-CN/agent-sdk/user-input#handle-clarifying-questions)了解使用详情。

### Bash

**工具名称：** `Bash`
在持久 shell 会话中执行 bash 命令，支持可选超时和后台执行。

### Monitor

**工具名称：** `Monitor`
运行后台脚本并将每个 stdout 行作为事件传递给 Claude，以便它可以做出反应而无需轮询。为会话长度的监视（如日志尾部）设置 `persistent: true`。Monitor 遵循与 Bash 相同的权限规则。请参阅 [Monitor 工具参考](/docs/zh-CN/tools-reference#monitor-tool)了解行为和提供商可用性。

### TaskOutput

**工具名称：** `TaskOutput`
从运行中或已完成的后台任务检索输出。

### Edit

**工具名称：** `Edit`
在文件中执行精确字符串替换。

### Read

**工具名称：** `Read`
从本地文件系统读取文件，包括文本、图像、PDF 和 Jupyter 笔记本。对 PDF 页面范围使用 `pages`（例如，`"1-5"`）。

### Write

**工具名称：** `Write`
将文件写入本地文件系统，如果存在则覆盖。

### Glob

**工具名称：** `Glob`
快速文件模式匹配，适用于任何代码库大小。

### Grep

**工具名称：** `Grep`
基于 ripgrep 的强大搜索工具，支持正则表达式。

### TaskStop

**工具名称：** `TaskStop`
按 ID 停止运行的后台任务或 shell。

### NotebookEdit

**工具名称：** `NotebookEdit`
编辑 Jupyter 笔记本文件中的单元格。

### WebFetch

**工具名称：** `WebFetch`
从 URL 获取内容并使用 AI 模型处理它。

### WebSearch

**工具名称：** `WebSearch`
搜索网络并返回格式化的结果。

### TodoWrite

**工具名称：** `TodoWrite`
创建和管理结构化任务列表以跟踪进度。

### ExitPlanMode

**工具名称：** `ExitPlanMode`
退出规划模式。可选地指定实现计划所需的基于提示的权限。

### ListMcpResources

**工具名称：** `ListMcpResources`
列出来自连接服务器的可用 MCP 资源。

### ReadMcpResource

**工具名称：** `ReadMcpResource`
从服务器读取特定的 MCP 资源。

### EnterWorktree

**工具名称：** `EnterWorktree`
创建并进入临时 git worktree 以进行隔离工作。传递 `path` 以切换到当前存储库的现有 worktree 而不是创建新的。`name` 和 `path` 互斥。

## 工具输出类型

所有内置 Claude Code 工具的输出架构文档。这些类型从 `@anthropic-ai/claude-agent-sdk` 导出，代表每个工具返回的实际响应数据。

### `ToolOutputSchemas`

所有工具输出类型的联合。

### Agent

**工具名称：** `Agent`（之前为 `Task`，仍然接受作为别名）
返回来自子代理的结果。在 `status` 字段上进行区分：`"completed"` 表示已完成的任务，`"async_launched"` 表示后台任务，`"sub_agent_entered"` 表示交互式子代理。

### AskUserQuestion

**工具名称：** `AskUserQuestion`
返回提出的问题和用户的答案。

### Bash

**工具名称：** `Bash`
返回命令输出，stdout/stderr 分开。后台命令包括 `backgroundTaskId`。

### Monitor

**工具名称：** `Monitor`
返回运行监视器的后台任务 ID。使用此 ID 与 `TaskStop` 一起提前取消监视。

### Edit

**工具名称：** `Edit`
返回编辑操作的结构化差异。

### Read

**工具名称：** `Read`
返回适合文件类型的格式的文件内容。在 `type` 字段上进行区分。

### Write

**工具名称：** `Write`
返回写入结果，包含结构化差异信息。

### Glob

**工具名称：** `Glob`
返回与 glob 模式匹配的文件路径，按修改时间排序。

### Grep

**工具名称：** `Grep`
返回搜索结果。形状因 `mode` 而异：文件列表、带匹配的内容或匹配计数。

### TaskStop

**工具名称：** `TaskStop`
停止后台任务后返回确认。

### NotebookEdit

**工具名称：** `NotebookEdit`
返回笔记本编辑的结果，包含原始和更新的文件内容。

### WebFetch

**工具名称：** `WebFetch`
返回获取的内容，包含 HTTP 状态和元数据。

### WebSearch

**工具名称：** `WebSearch`
返回来自网络的搜索结果。

### TodoWrite

**工具名称：** `TodoWrite`
返回之前和更新的任务列表。

### ExitPlanMode

**工具名称：** `ExitPlanMode`
返回退出规划模式后的计划状态。

### ListMcpResources

**工具名称：** `ListMcpResources`
返回可用 MCP 资源的数组。

### ReadMcpResource

**工具名称：** `ReadMcpResource`
返回请求的 MCP 资源的内容。

### EnterWorktree

**工具名称：** `EnterWorktree`
返回有关 git worktree 的信息。

## 权限类型

### `PermissionUpdate`

用于更新权限的操作。

### `PermissionBehavior`

### `PermissionUpdateDestination`

### `PermissionRuleValue`

## 其他类型

### `ApiKeySource`

### `SdkBeta`

可通过 `betas` 选项启用的可用测试功能。请参阅 [Beta 标头](https://platform.claude.com/docs/zh-CN/api/beta-headers)了解更多信息。

`context-1m-2025-08-07` beta 自 2026 年 4 月 30 日起已停用。使用 Claude Sonnet 4.5 或 Sonnet 4 传递此值无效，超过标准 200k 令牌上下文窗口的请求返回错误。要使用 1M 令牌上下文窗口，请迁移到 [Claude Sonnet 4.6、Claude Opus 4.6 或 Claude Opus 4.7](https://platform.claude.com/docs/zh-CN/about-claude/models/overview)，它们以标准定价包括 1M 上下文，无需 beta 标头。

### `SlashCommand`

有关可用 slash command 的信息。

### `ModelInfo`

有关可用模型的信息。

### `AgentInfo`

有关可通过 Agent 工具调用的可用子代理的信息。

| 字段 | 类型 | 描述 |
| --- | --- | --- |
| `name` | `string` | 代理类型标识符（例如，`"Explore"`、`"general-purpose"`） |
| `description` | `string` | 何时使用此代理的描述 |
| `model` | `string | undefined` | 此代理使用的模型别名。如果省略，继承父级的模型 |

### `McpServerStatus`

连接的 MCP 服务器的状态。

### `McpServerStatusConfig`

由 `mcpServerStatus()` 报告的 MCP 服务器的配置。这是所有 MCP 服务器传输类型的联合。
请参阅 [`McpServerConfig`](#mcpserverconfig)了解每种传输类型的详情。

### `AccountInfo`

经过身份验证的用户的帐户信息。

### `ModelUsage`

结果消息中返回的每个模型使用统计。`costUSD` 值是客户端估计。请参阅[跟踪成本和使用情况](/docs/zh-CN/agent-sdk/cost-tracking)了解计费注意事项。

### `ConfigScope`

### `NonNullableUsage`

[`Usage`](#usage) 的版本，所有可空字段都变为非可空。

### `Usage`

令牌使用统计（来自 `@anthropic-ai/sdk`）。

### `CallToolResult`

MCP 工具结果类型（来自 `@modelcontextprotocol/sdk/types.js`）。`structuredContent` 是一个 JSON 对象，可以与 `content` 一起返回，包括图像块。请参阅[返回结构化数据](/docs/zh-CN/agent-sdk/custom-tools#return-structured-data)。

### `ThinkingConfig`

控制 Claude 的思考/推理行为。优先于已弃用的 `maxThinkingTokens`。

### `SpawnedProcess`

自定义进程生成的接口（与 `spawnClaudeCodeProcess` 选项一起使用）。`ChildProcess` 已满足此接口。

### `SpawnOptions`

传递给自定义生成函数的选项。

### `McpSetServersResult`

`setMcpServers()` 操作的结果。

### `RewindFilesResult`

`rewindFiles()` 操作的结果。

### `SDKStatusMessage`

状态更新消息（例如，压缩）。

### `SDKTaskNotificationMessage`

后台任务完成、失败或停止时的通知。后台任务包括 `run_in_background` Bash 命令、[Monitor](#monitor) 监视和后台子代理。

### `SDKToolUseSummaryMessage`

对话中工具使用的摘要。

### `SDKHookStartedMessage`

当 hook 开始执行时发出。

### `SDKHookProgressMessage`

在 hook 运行时发出，包含 stdout/stderr 输出。

### `SDKHookResponseMessage`

当 hook 完成执行时发出。

### `SDKToolProgressMessage`

在工具执行时定期发出，以指示进度。

### `SDKAuthStatusMessage`

在身份验证流程中发出。

### `SDKTaskStartedMessage`

当后台任务开始时发出。`task_type` 字段对于后台 Bash 命令和 [Monitor](#monitor) 监视为 `"local_bash"`，对于子代理为 `"local_agent"`，或 `"remote_agent"`。

### `SDKTaskProgressMessage`

在后台任务运行时定期发出。

### `SDKTaskUpdatedMessage`

当后台任务的状态发生变化时发出，例如当它从 `running` 转换为 `completed` 时。将 `patch` 合并到按 `task_id` 键入的本地任务映射中。`end_time` 字段是 Unix 纪元时间戳（以毫秒为单位），可与 `Date.now()` 比较。

### `SDKFilesPersistedEvent`

当文件检查点持久化到磁盘时发出。

### `SDKRateLimitEvent`

当会话遇到速率限制时发出。

### `SDKLocalCommandOutputMessage`

来自本地 slash command 的输出（例如，`/voice` 或 `/usage`）。在记录中显示为助手样式的文本。

### `SDKPromptSuggestionMessage`

当启用 `promptSuggestions` 时在每个轮次后发出。包含预测的下一个用户提示。

### `AbortError`

用于中止操作的自定义错误类。

## 沙箱配置

### `SandboxSettings`

沙箱行为的配置。使用此选项以编程方式启用命令沙箱和配置网络限制。

| 属性 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `enabled` | `boolean` | `false` | 为命令执行启用沙箱模式 |
| `autoAllowBashIfSandboxed` | `boolean` | `true` | 启用沙箱时自动批准 bash 命令 |
| `excludedCommands` | `string[]` | `[]` | 始终绕过沙箱限制的命令（例如，`['docker']`）。这些自动运行在沙箱外，无需模型参与 |
| `allowUnsandboxedCommands` | `boolean` | `true` | 允许模型请求在沙箱外运行命令。当为 `true` 时，模型可以在工具输入中设置 `dangerouslyDisableSandbox`，这会回退到[权限系统](#permissions-fallback-for-unsandboxed-commands) |
| `network` | [`SandboxNetworkConfig`](#sandboxnetworkconfig) | `undefined` | 网络特定的沙箱配置 |
| `filesystem` | [`SandboxFilesystemConfig`](#sandboxfilesystemconfig) | `undefined` | 用于读/写限制的文件系统特定沙箱配置 |
| `ignoreViolations` | `Record<string, string[]>` | `undefined` | 违规类别到要忽略的模式的映射（例如，`{ file: ['/tmp/*'], network: ['localhost'] }`） |
| `enableWeakerNestedSandbox` | `boolean` | `false` | 为兼容性启用较弱的嵌套沙箱 |
| `ripgrep` | `{ command: string; args?: string[] }` | `undefined` | 沙箱环境中的自定义 ripgrep 二进制配置 |

#### 示例用法

**Unix socket 安全性：** `allowUnixSockets` 选项可以授予对强大系统服务的访问权限。例如，允许 `/var/run/docker.sock` 实际上通过 Docker API 授予对主机系统的完全访问权限，绕过沙箱隔离。仅允许严格必要的 Unix sockets 并了解每个的安全含义。

### `SandboxNetworkConfig`

沙箱模式的网络特定配置。

| 属性 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `allowedDomains` | `string[]` | `[]` | 沙箱进程可以访问的域名 |
| `deniedDomains` | `string[]` | `[]` | 沙箱进程无法访问的域名。优先于 `allowedDomains` |
| `allowManagedDomainsOnly` | `boolean` | `false` | 将网络访问限制为仅 `allowedDomains` 中的域 |
| `allowLocalBinding` | `boolean` | `false` | 允许进程绑定到本地端口（例如，用于开发服务器） |
| `allowUnixSockets` | `string[]` | `[]` | 进程可以访问的 Unix socket 路径（例如，Docker socket） |
| `allowAllUnixSockets` | `boolean` | `false` | 允许访问所有 Unix sockets |
| `httpProxyPort` | `number` | `undefined` | 网络请求的 HTTP 代理端口 |
| `socksProxyPort` | `number` | `undefined` | 网络请求的 SOCKS 代理端口 |

内置沙箱代理基于请求的主机名强制执行 `allowedDomains`，不会终止或检查 TLS 流量，因此[域前置](https://en.wikipedia.org/wiki/Domain_fronting)等技术可能会绕过它。有关详细信息，请参阅[沙箱安全限制](/docs/zh-CN/sandboxing#security-limitations)，以及[安全部署](/docs/zh-CN/agent-sdk/secure-deployment#traffic-forwarding)以配置 TLS 终止代理。

### `SandboxFilesystemConfig`

沙箱模式的文件系统特定配置。

| 属性 | 类型 | 默认值 | 描述 |
| --- | --- | --- | --- |
| `allowWrite` | `string[]` | `[]` | 允许写入访问的文件路径模式 |
| `denyWrite` | `string[]` | `[]` | 拒绝写入访问的文件路径模式 |
| `denyRead` | `string[]` | `[]` | 拒绝读取访问的文件路径模式 |

### 沙箱外命令的权限回退

启用 `allowUnsandboxedCommands` 时，模型可以通过在工具输入中设置 `dangerouslyDisableSandbox: true` 来请求在沙箱外运行命令。这些请求回退到现有权限系统，意味着您的 `canUseTool` 处理程序被调用，允许您实现自定义授权逻辑。

**`excludedCommands` vs `allowUnsandboxedCommands`：**

- `excludedCommands`：始终自动绕过沙箱的命令的静态列表（例如，`['docker']`）。模型对此无法控制。
- `allowUnsandboxedCommands`：让模型在运行时通过在工具输入中设置 `dangerouslyDisableSandbox: true` 来决定是否请求沙箱外执行。

此模式使您能够：

- **审计模型请求：** 记录模型何时请求沙箱外执行
- **实现允许列表：** 仅允许特定命令在沙箱外运行
- **添加批准工作流：** 需要对特权操作进行明确授权

使用 `dangerouslyDisableSandbox: true` 运行的命令具有完整的系统访问权限。确保您的 `canUseTool` 处理程序仔细验证这些请求。如果 `permissionMode` 设置为 `bypassPermissions` 且 `allowUnsandboxedCommands` 启用，模型可以自主执行沙箱外的命令，无需任何批准提示。此组合实际上允许模型以静默方式逃离沙箱隔离。

## 另请参阅

- [SDK 概述](/docs/zh-CN/agent-sdk/overview) - 常规 SDK 概念
- [Python SDK 参考](/docs/zh-CN/agent-sdk/python) - Python SDK 文档
- [CLI 参考](/docs/zh-CN/cli-reference) - 命令行界面
- [常见工作流](/docs/zh-CN/common-workflows) - 分步指南
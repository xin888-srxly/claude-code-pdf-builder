# agent-sdk/streaming-output

> 来源: https://code.claude.com/docs/zh-CN/agent-sdk/streaming-output  
> 抓取日期: 2026-05-10 15:50 UTC  
> 语言: zh-CN

默认情况下，Agent SDK 在 Claude 完成生成每个响应后会产生完整的 `AssistantMessage` 对象。要在文本和工具调用生成时接收增量更新，请通过在选项中将 `include_partial_messages`（Python）或 `includePartialMessages`（TypeScript）设置为 `true` 来启用部分消息流式传输。

本页面涵盖输出流式传输（实时接收令牌）。有关输入模式（如何发送消息），请参阅[向代理发送消息](/docs/zh-CN/agent-sdk/streaming-vs-single-mode)。您也可以[通过 CLI 使用 Agent SDK 流式传输响应](/docs/zh-CN/headless)。

## 启用流式输出

要启用流式传输，请在选项中将 `include_partial_messages`（Python）或 `includePartialMessages`（TypeScript）设置为 `true`。这会导致 SDK 产生包含原始 API 事件的 `StreamEvent` 消息，这些事件在到达时产生，除了通常的 `AssistantMessage` 和 `ResultMessage` 之外。
您的代码需要：

1. 检查每条消息的类型以区分 `StreamEvent` 和其他消息类型
2. 对于 `StreamEvent`，提取 `event` 字段并检查其 `type`
3. 查找 `content_block_delta` 事件，其中 `delta.type` 是 `text_delta`，这些事件包含实际的文本块

下面的示例启用流式传输并在文本块到达时打印它们。注意嵌套的类型检查：首先是 `StreamEvent`，然后是 `content_block_delta`，最后是 `text_delta`：

## StreamEvent 参考

启用部分消息后，您会收到包装在对象中的原始 Claude API 流式事件。该类型在每个 SDK 中有不同的名称：

- **Python**: `StreamEvent`（从 `claude_agent_sdk.types` 导入）
- **TypeScript**: `SDKPartialAssistantMessage`，其中 `type: 'stream_event'`

两者都包含原始 Claude API 事件，而不是累积的文本。您需要自己提取和累积文本增量。以下是每种类型的结构：
`event` 字段包含来自 [Claude API](https://platform.claude.com/docs/en/build-with-claude/streaming#event-types) 的原始流事件。常见的事件类型包括：

| 事件类型 | 描述 |
| --- | --- |
| `message_start` | 新消息的开始 |
| `content_block_start` | 新内容块的开始（文本或工具使用） |
| `content_block_delta` | 内容的增量更新 |
| `content_block_stop` | 内容块的结束 |
| `message_delta` | 消息级别的更新（停止原因、使用情况） |
| `message_stop` | 消息的结束 |

## 消息流

启用部分消息后，您会按以下顺序接收消息：
未启用部分消息（Python 中的 `include_partial_messages`，TypeScript 中的 `includePartialMessages`）时，您会收到除 `StreamEvent` 之外的所有消息类型。常见类型包括 `SystemMessage`（会话初始化）、`AssistantMessage`（完整响应）、`ResultMessage`（最终结果）和指示何时压缩对话历史的紧凑边界消息（TypeScript 中的 `SDKCompactBoundaryMessage`；Python 中的 `SystemMessage`，子类型为 `"compact_boundary"`）。

## 流式传输文本响应

要在生成文本时显示它，请查找 `content_block_delta` 事件，其中 `delta.type` 是 `text_delta`。这些包含增量文本块。下面的示例在每个块到达时打印它：

## 流式传输工具调用

工具调用也会增量流式传输。您可以跟踪工具何时开始、在生成时接收其输入，以及查看它们何时完成。下面的示例跟踪当前被调用的工具并在流式传输时累积 JSON 输入。它使用三种事件类型：

- `content_block_start`：工具开始
- `content_block_delta`，带有 `input_json_delta`：输入块到达
- `content_block_stop`：工具调用完成

## 构建流式 UI

此示例将文本和工具流式传输结合到一个有凝聚力的 UI 中。它跟踪代理当前是否正在执行工具（使用 `in_tool` 标志）以显示状态指示器，如 `[Using Read...]`，同时工具运行。当不在工具中时文本正常流式传输，工具完成会触发”完成”消息。此模式对于需要在多步骤代理任务期间显示进度的聊天界面很有用。

## 已知限制

某些 SDK 功能与流式传输不兼容：

- **扩展思考**：当您显式设置 `max_thinking_tokens`（Python）或 `maxThinkingTokens`（TypeScript）时，不会发出 `StreamEvent` 消息。您只会在每个轮次后收到完整消息。请注意，思考在 SDK 中默认禁用，因此流式传输有效，除非您启用它。
- **结构化输出**：JSON 结果仅出现在最终 `ResultMessage.structured_output` 中，而不是作为流式增量。有关详细信息，请参阅[结构化输出](/docs/zh-CN/agent-sdk/structured-outputs)。

## 后续步骤

现在您可以实时流式传输文本和工具调用，请探索这些相关主题：

- [交互式与一次性查询](/docs/zh-CN/agent-sdk/streaming-vs-single-mode)：为您的用例选择输入模式
- [结构化输出](/docs/zh-CN/agent-sdk/structured-outputs)：从代理获取类型化的 JSON 响应
- [权限](/docs/zh-CN/agent-sdk/permissions)：控制代理可以使用哪些工具
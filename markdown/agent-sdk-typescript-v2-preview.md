# agent-sdk/typescript-v2-preview

> 来源: https://code.claude.com/docs/zh-CN/agent-sdk/typescript-v2-preview  
> 抓取日期: 2026-05-10 15:50 UTC  
> 语言: zh-CN

V2 session API 函数 `unstable_v2_createSession`、`unstable_v2_resumeSession` 和 `unstable_v2_prompt` 已弃用，将在未来版本中删除。请改用 [V1 `query()` API](/docs/zh-CN/agent-sdk/typescript)。

V2 是一个实验性的 session API，消除了对异步生成器和 yield 协调的需求。与其在各轮之间管理生成器状态，每一轮都是一个单独的 `send()`/`stream()` 周期。API 表面简化为三个概念：

- `createSession()` / `resumeSession()`：启动或继续对话
- `session.send()`：发送消息
- `session.stream()`：获取响应

## 安装

V2 interface 包含在现有的 SDK 包中：

SDK 为您的平台捆绑了一个本地 Claude Code 二进制文件作为可选依赖项，因此您无需单独安装 Claude Code。

## 快速开始

### 单次提示

对于不需要维护会话的简单单轮查询，使用 `unstable_v2_prompt()`。此示例发送一个数学问题并记录答案：

### 基本会话

对于超出单个提示的交互，创建一个会话。V2 将发送和流式传输分为不同的步骤：

- `send()` 分派您的消息
- `stream()` 流式传输响应

这种明确的分离使得在轮次之间添加逻辑变得更容易（例如在发送后续消息之前处理响应）。
下面的示例创建一个会话，向 Claude 发送”Hello!”，并打印文本响应。它使用 [`await using`](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-5-2.html#using-declarations-and-explicit-resource-management)（TypeScript 5.2+）在块退出时自动关闭会话。您也可以手动调用 `session.close()`。

### 多轮对话

会话在多个交换中保持上下文。要继续对话，请在同一会话上再次调用 `send()`。Claude 会记住之前的轮次。
此示例提出一个数学问题，然后提出一个引用前一个答案的后续问题：

### 会话恢复

如果您有来自之前交互的会话 ID，您可以稍后恢复它。这对于长时间运行的工作流或当您需要在应用程序重新启动时保持对话时很有用。
此示例创建一个会话，存储其 ID，关闭它，然后恢复对话：

### 清理

会话可以手动关闭或使用 [`await using`](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-5-2.html#using-declarations-and-explicit-resource-management)（TypeScript 5.2+ 功能用于自动资源清理）自动关闭。如果您使用的是较旧的 TypeScript 版本或遇到兼容性问题，请改用手动清理。
**自动清理（TypeScript 5.2+）：**
**手动清理：**

## API 参考

### `unstable_v2_createSession()`

为多轮对话创建新会话。

### `unstable_v2_resumeSession()`

按 ID 恢复现有会话。

### `unstable_v2_prompt()`

用于单轮查询的单次便利函数。

### SDKSession interface

## 功能可用性

V2 session API 不支持所有 V1 功能。以下功能需要使用 [V1 SDK](/docs/zh-CN/agent-sdk/typescript)：

- 会话分叉（`forkSession` 选项）
- 某些高级流式输入模式

## 另请参阅

- [TypeScript SDK 参考（V1）](/docs/zh-CN/agent-sdk/typescript) - 完整的 V1 SDK 文档
- [SDK 概述](/docs/zh-CN/agent-sdk/overview) - 常规 SDK 概念
- [GitHub 上的 V2 示例](https://github.com/anthropics/claude-agent-sdk-demos/tree/main/hello-world-v2) - 工作代码示例
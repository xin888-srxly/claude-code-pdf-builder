# agent-sdk/todo-tracking

> 来源: https://code.claude.com/docs/zh-CN/agent-sdk/todo-tracking  
> 抓取日期: 2026-05-10 15:50 UTC  
> 语言: zh-CN

待办事项跟踪提供了一种结构化的方式来管理任务并向用户显示进度。Claude Agent SDK 包含内置的待办事项功能，可帮助组织复杂的工作流程并让用户了解任务进度。

### 待办事项生命周期

待办事项遵循可预测的生命周期：

1. **创建**为 `pending` 状态，当任务被识别时
2. **激活**为 `in_progress` 状态，当工作开始时
3. **完成**当任务成功完成时
4. **移除**当组中的所有任务都完成时

### 何时使用待办事项

SDK 会自动为以下情况创建待办事项：

- **复杂的多步骤任务**需要 3 个或更多不同的操作
- **用户提供的任务列表**当提到多个项目时
- **非平凡的操作**受益于进度跟踪
- **明确的请求**当用户要求组织待办事项时

## 示例

### 监控待办事项变化

### 实时进度显示

## 相关文档

- [TypeScript SDK 参考](/docs/zh-CN/agent-sdk/typescript)
- [Python SDK 参考](/docs/zh-CN/agent-sdk/python)
- [流式模式与单一模式](/docs/zh-CN/agent-sdk/streaming-vs-single-mode)
- [自定义工具](/docs/zh-CN/agent-sdk/custom-tools)
# agent-sdk/streaming-vs-single-mode

> 来源: https://code.claude.com/docs/en/agent-sdk/streaming-vs-single-mode  
> 抓取日期: 2026-05-10 15:50 UTC  
> 语言: en

## Overview

The Claude Agent SDK supports two distinct input modes for interacting with agents:

- **Streaming Input Mode** (Default & Recommended) - A persistent, interactive session
- **Single Message Input** - One-shot queries that use session state and resuming

This guide explains the differences, benefits, and use cases for each mode to help you choose the right approach for your application.

## Streaming Input Mode (Recommended)

Streaming input mode is the **preferred** way to use the Claude Agent SDK. It provides full access to the agent’s capabilities and enables rich, interactive experiences.
It allows the agent to operate as a long lived process that takes in user input, handles interruptions, surfaces permission requests, and handles session management.

### How It Works

### Benefits

Attach images directly to messages for visual analysis and understanding

Send multiple messages that process sequentially, with ability to interrupt

Full access to all tools and custom MCP servers during the session

Use lifecycle hooks to customize behavior at various points

See responses as they’re generated, not just final results

Maintain conversation context across multiple turns naturally

### Implementation Example

## Single Message Input

Single message input is simpler but more limited.

### When to Use Single Message Input

Use single message input when:

- You need a one-shot response
- You do not need image attachments, hooks, etc.
- You need to operate in a stateless environment, such as a lambda function

### Limitations

Single message input mode does **not** support:

- Direct image attachments in messages
- Dynamic message queueing
- Real-time interruption
- Hook integration
- Natural multi-turn conversations

### Implementation Example
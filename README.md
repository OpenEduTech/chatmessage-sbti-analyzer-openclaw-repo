# ChatMessage SBTI Analyzer for OpenClaw

Installable OpenClaw / Codex skill for exporting WeChat or Feishu chats and generating Chinese SBTI reports with:

- a fixed 27-role SBTI catalog
- role avatar insertion in final reports
- reusable prompts, templates, and polishing workflow

## Quick Install

Copy this folder into your local skills directory as:

```text
wechat-sbti-analyzer
```

Recommended Windows path:

```text
C:\Users\yanbi\.codex\skills\wechat-sbti-analyzer
```

Key install files:

- `SKILL.md`
- `OPENCLAW.md`
- `agents/openai.yaml`
- `scripts/`
- `references/`

## 中文

### 项目简介

`chatmessage-sbti-analyzer-openclaw-skill` 是一个面向 OpenClaw 的可安装技能目录，用于导出和分析聊天消息，并将其整理为中文 SBTI 风格的人格分析、关系分析与团队协作报告。

当前支持的数据来源：

- 微信聊天记录
- 飞书单聊与群聊消息

### 这个仓库会生成什么

一次完整流程通常会生成：

- `all-messages.txt`
- `metadata.json`
- `sbti-role-catalog.md`
- `sbti-analysis-prompt.md`
- `formal-report-template.md`
- `formal-report-draft.md`
- `formal-report-polish-prompt.md`

### 固定角色库

当前产品内置固定的 27 个 SBTI 角色，分为 4 大组：

- 摆烂躺平组
- 情绪内耗组
- 人间清醒组
- 社交 / 个性组

生成报告时必须：

- 只从这 27 个角色中选择主角色与备选角色
- 明确写出分组 / 中文名 / 代号
- 不允许自创额外角色名

固定角色定义见：

- `references/sbti-role-catalog.md`

### 快速开始

安装后，可以直接这样调用：

```text
Use $wechat-sbti-analyzer to analyze the WeChat chat "Hu Tao" and generate a Chinese formal SBTI report.
```

微信聊天报告：

```bash
python3 ./scripts/wechat_sbti_common.py draft --chat-name "<chat name>"
```

Windows：

```powershell
python .\scripts\wechat_sbti_common.py draft --chat-name "<chat name>"
```

飞书聊天报告：

```bash
python3 ./scripts/feishu_chat_pipeline.py draft --chat-id "<chat-id>" --chat-name "<chat name>"
```

如果明确是群聊：

```bash
python3 ./scripts/feishu_chat_pipeline.py draft --chat-id "<chat-id>" --chat-name "<group name>" --chat-type group
```

### 输出原则

- SBTI 在本仓库中属于基于聊天行为模式的推断，不是正式心理测评。
- 报告应优先使用聊天证据，而不是只给抽象标签。
- 在给出最终角色之前，应先定义本次报告使用的 SBTI 评价框架。
- 每个人都应输出 1 个主角色和 2 个备选角色。
- 群聊分析应先看工作模式和角色分工，再看成员的 SBTI 角色倾向。

### 如何直接润色成正式报告

执行 `draft` 后，目录里会额外生成一个 `formal-report-polish-prompt.md`。

这个文件用于：

- 直接把草稿推进成完整正式稿
- 删除所有“待补充”“初判”“候选”等模板痕迹
- 强制引用固定的 27 个角色库
- 输出可直接交付的完整中文报告

默认使用方式：

1. 把 `all-messages.txt`、`sbti-role-catalog.md`、`formal-report-draft.md` 和 `formal-report-polish-prompt.md` 一起交给模型
2. 让模型按 `formal-report-polish-prompt.md` 的要求直接输出最终正式报告
3. 将输出保存为你自己的正式稿文件，例如 `formal-report-final.md`

### 发布到飞书

发布文档：

```bash
python3 ./scripts/publish_to_feishu.py doc --file ./exports/wechat-sbti/<run>/formal-report-final.md --title "SBTI Report"
```

发送通知：

```bash
python3 ./scripts/publish_to_feishu.py notify --chat-id "<chat-id>" --text "The SBTI report has been generated."
```

## English

### Overview

`chatmessage-sbti-analyzer-openclaw-skill` is an installable OpenClaw skill for exporting and analyzing chat messages, then turning them into Chinese SBTI-style personality, relationship, and team-workflow reports.

### Generated artifacts

- `all-messages.txt`
- `metadata.json`
- `sbti-role-catalog.md`
- `sbti-analysis-prompt.md`
- `formal-report-template.md`
- `formal-report-draft.md`
- `formal-report-polish-prompt.md`

### Role system

This workflow uses a fixed 27-role SBTI catalog grouped into 4 categories. Final reports must choose roles only from that catalog and print group, Chinese role name, and code together.

### Quick start

WeChat:

```bash
python3 ./scripts/wechat_sbti_common.py draft --chat-name "<chat name>"
```

Feishu:

```bash
python3 ./scripts/feishu_chat_pipeline.py draft --chat-id "<chat-id>" --chat-name "<chat name>"
```

### Principles

- SBTI in this repo is a behavior-based inference, not a formal diagnosis.
- Ground every role choice in transcript evidence.
- Define the SBTI rubric used in the report before assigning final roles.
- For group analysis, focus first on operating model and role split, then on SBTI roles.

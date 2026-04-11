---
name: wechat-sbti-analyzer
description: Export WeChat personal or group chats with wechat-cli, organize transcript artifacts, and write Chinese SBTI-style personality, collaboration, and team-workflow reports with the fixed 27-role SBTI catalog. Use when OpenClaw, Codex, or another local agent needs to analyze WeChat conversations and produce formal Chinese reports.
---

# WeChat SBTI Analyzer

## Overview

Use this skill to turn local WeChat chats into reusable analysis artifacts and formal Chinese reports.

This skill is best for:

- one-to-one personality and interaction analysis
- founder or cofounder collaboration analysis
- small-group workflow analysis
- side-by-side role comparison across multiple chats

Do not present SBTI as a clinical truth. Frame it as a behavior-based inference from chat records.

This installable folder is intended to work as an OpenClaw skill/workflow directory.

## Fixed Role System

Always use the built-in 27-role SBTI catalog in:

- `references/sbti-role-catalog.md`

When writing a final report:

- choose `1` main role and `2` backup roles
- print `group / Chinese role name / code` together
- use the matching avatar from `assets/role-avatars/` or the copied `role-avatars/` output directory
- avoid inventing new role names outside the fixed catalog

## Workflow

### 1. Confirm the chat target

Use `wechat-cli contacts --query "<name>"` when the exact chat name is uncertain.

For groups, prefer the exact group name from `wechat-cli sessions`.

### 2. Export the full chat

Cross-platform:

```bash
python3 ./scripts/wechat_sbti_common.py export --chat-name "<chat name>"
```

Windows:

```powershell
python .\scripts\wechat_sbti_common.py export --chat-name "<chat name>"
```

The export step writes:

- merged transcript text
- paged raw JSON
- metadata
- a reusable SBTI analysis prompt

### 3. Generate a report template

```bash
python3 ./scripts/wechat_sbti_common.py template --chat-name "<chat name>"
```

### 4. Generate a Chinese formal draft

```bash
python3 ./scripts/wechat_sbti_common.py draft --chat-name "<chat name>"
```

Optional time slicing:

```bash
python3 ./scripts/wechat_sbti_common.py draft --chat-name "<chat name>" --start-time "2026-01-01" --end-time "2026-04-09 23:59:59"
```

### 5. Report guidance

- Define the SBTI rubric used in the report before assigning labels.
- Ground every label in repeated chat behavior.
- For group analysis, focus first on working model and roles, then on SBTI.
- Keep the final report in Chinese unless the user asks otherwise.

## OpenClaw Entry Notes

- Main cross-platform entry: `scripts/wechat_sbti_common.py`
- Feishu pipeline entry: `scripts/feishu_chat_pipeline.py`
- One-click shell wrappers are included in `scripts/*.cmd` and `scripts/*.sh`
- The OpenClaw-facing quick-start is documented in `OPENCLAW.md`

## Key Outputs

- `all-messages.txt`
- `metadata.json`
- `sbti-role-catalog.md`
- `sbti-role-avatar-manifest.md`
- `sbti-analysis-prompt.md`
- `formal-report-template.md`
- `formal-report-draft.md`
- `formal-report-polish-prompt.md`

## Resources

- `references/sbti-role-catalog.md`
- `references/sbti-role-avatar-manifest.md`
- `references/report-patterns.md`
- `SYSTEM_PROMPT.md`
- `TASK_TEMPLATES.md`

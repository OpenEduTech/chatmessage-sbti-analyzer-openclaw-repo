# ChatMessage SBTI Analyzer for OpenClaw

Use this repository as an installable OpenClaw workflow for:

- exporting WeChat personal chats
- exporting WeChat group chats
- exporting Feishu chats
- generating Chinese SBTI report templates
- generating Chinese SBTI report drafts and final-report prompts

## What OpenClaw Should Do

1. Confirm the exact chat target with `wechat-cli contacts --query "<name>"`, `wechat-cli sessions`, or the corresponding Feishu chat id.
2. Export the full transcript or reuse an existing export with `--skip-export`.
3. Read `all-messages.txt`, `metadata.json`, and `sbti-role-catalog.md`.
4. Infer SBTI tendencies as behavior-based guesses, not formal diagnosis.
5. Write the final report in Chinese and choose roles only from the fixed 27-role catalog.
6. Insert the matching role avatar near the main role heading when producing a final report.

## Cross-Platform Entry Points

### WeChat

Windows:

```powershell
python .\scripts\wechat_sbti_common.py draft --chat-name "<chat name>"
```

or:

```cmd
.\scripts\generate_chinese_report_draft.cmd --chat-name "<chat name>"
```

macOS / Linux:

```bash
python3 ./scripts/wechat_sbti_common.py draft --chat-name "<chat name>"
```

or:

```bash
bash ./scripts/generate_chinese_report_draft.sh --chat-name "<chat name>"
```

### Feishu

```bash
python3 ./scripts/feishu_chat_pipeline.py draft --chat-id "<chat-id>" --chat-name "<chat name>"
```

## Recommended OpenClaw Prompt

Install the skill from `https://github.com/OpenEduTech/chatmessage-sbti-analyzer-openclaw-skill`, then use `$wechat-sbti-analyzer` to export the target chat, read the transcript artifacts, and write a Chinese SBTI report grounded in transcript evidence. Keep SBTI as a behavior-based inference, choose roles only from the fixed 27-role catalog, and insert the matching avatar near the main role heading.

## Command Variants

Export only:

```bash
python3 ./scripts/wechat_sbti_common.py export --chat-name "<chat name>"
```

Template only:

```bash
python3 ./scripts/wechat_sbti_common.py template --chat-name "<chat name>"
```

Draft report:

```bash
python3 ./scripts/wechat_sbti_common.py draft --chat-name "<chat name>"
```

Optional time slicing:

```bash
python3 ./scripts/wechat_sbti_common.py draft --chat-name "<chat name>" --start-time "2026-04-01" --end-time "2026-04-09 23:59:59"
```

## Output Files

- `all-messages.txt`
- `metadata.json`
- `sbti-role-catalog.md`
- `sbti-role-avatar-manifest.md`
- `sbti-analysis-prompt.md`
- `formal-report-template.md`
- `formal-report-draft.md`
- `formal-report-polish-prompt.md`

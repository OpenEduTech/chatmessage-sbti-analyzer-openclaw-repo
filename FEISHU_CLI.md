# Feishu CLI Notes

Publish a generated report to Feishu Docs:

```bash
python3 ./scripts/publish_to_feishu.py doc --file ./exports/wechat-sbti/<run>/formal-report-draft.md --title "SBTI Report"
```

Windows:

```powershell
python .\scripts\publish_to_feishu.py doc --file .\exports\wechat-sbti\<run>\formal-report-draft.md --title "SBTI Report"
```

Send a notification:

```bash
python3 ./scripts/publish_to_feishu.py notify --chat-id "<chat-id>" --text "The SBTI report has been generated and published."
```

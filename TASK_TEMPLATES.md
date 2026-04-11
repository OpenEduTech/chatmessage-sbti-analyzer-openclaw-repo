# OpenClaw Task Templates

Use the following templates as ready-to-paste OpenClaw task prompts.

## 1. Single Chat SBTI Report

```text
Use the workflow files in this folder to analyze the WeChat chat "<chat name>".

Requirements:
1. Export the full chat first.
2. Read `all-messages.txt`, `metadata.json`, and `sbti-role-catalog.md`.
3. Generate or refine `formal-report-draft.md`.
4. Write the final report in Chinese.
5. Treat SBTI as a behavior-based inference, not a diagnosis.
6. Define the SBTI rubric used in the report before assigning roles.
7. Give one most likely SBTI role and two backup roles.
8. All roles must be chosen from `sbti-role-catalog.md`.
9. For each final role, print group / Chinese role name / code.
10. If the workspace contains `formal-report-polish-prompt.md`, use it to turn the draft into a directly deliverable final report.
```

## 2. Founder / Work Partner Report

```text
Use the workflow files in this folder to analyze the WeChat chat "<chat name>" as a founder or work-partner relationship.

Requirements:
1. Export the full chat first.
2. Read `sbti-role-catalog.md` before assigning any roles.
3. Generate a Chinese formal report draft.
4. Focus on:
   - each person's likely SBTI role
   - decision style
   - pressure response
   - complementarity
   - conflict pattern
   - role boundaries
5. Keep SBTI as a behavior-based inference.
6. The final report must be in Chinese and directly usable without extra cleanup.
7. If `formal-report-polish-prompt.md` exists, follow it to produce the final formal version.
```

## 3. Family / Relationship Report

```text
Use the workflow files in this folder to analyze the WeChat chat "<chat name>" as a family or intimate relationship.

Requirements:
1. Export the full chat first.
2. Read `sbti-role-catalog.md` before assigning any roles.
3. Generate a Chinese formal report draft.
4. Focus on:
   - emotional needs
   - communication style
   - relationship expectations
   - recurring friction points
   - stress response
5. Distinguish relationship stress from baseline personality.
6. Keep the tone analytical and respectful.
7. Use only the fixed 27 SBTI roles.
8. If `formal-report-polish-prompt.md` exists, use it to polish the draft into a finished report.
```

## 4. Group Workflow Report

```text
Use the workflow files in this folder to analyze the WeChat group "<group name>".

Requirements:
1. Export the full group chat first.
2. Read `sbti-role-catalog.md`.
3. Generate a Chinese formal report draft.
4. Analyze:
   - the group's working model
   - hidden hierarchy
   - role split
   - team strengths
   - team risks
   - likely SBTI roles for key members
5. Focus on workflow and team structure before SBTI.
6. Use transcript evidence whenever possible.
7. For each key member, output 1 main role and 2 backup roles from the fixed catalog.
8. If `formal-report-polish-prompt.md` exists, use it to produce a final formal version rather than leaving placeholders.
```

## 5. Compare Two People Across Multiple Chats

```text
Use the workflow files in this folder to analyze two WeChat chats: "<chat A>" and "<chat B>".

Requirements:
1. Export both chats first.
2. Read the shared `sbti-role-catalog.md` role definitions.
3. Compare the user's interaction style across the two relationships.
4. Write a Chinese comparison report.
5. Focus on:
   - how the user's behavior changes across the two chats
   - the likely SBTI role of each counterpart
   - different complementarity and conflict patterns
   - what this reveals about role expectations and communication style
6. Keep SBTI as a behavior-based inference.
```

## 6. Time-Sliced Report

```text
Use the workflow files in this folder to analyze the WeChat chat "<chat name>" only for the period from "<start time>" to "<end time>".

Requirements:
1. Export only the selected time range.
2. Generate a Chinese formal report draft.
3. Make clear that the conclusion is based only on the selected time window.
4. Highlight what may be biased by short-term events or temporary pressure.
5. Keep final role selection within `sbti-role-catalog.md`.
```

## 7. Publish Report to Feishu Docs

```text
Use the workflow files in this folder to generate the Chinese report for "<chat name>", then publish the final markdown report to Feishu Docs.

Requirements:
1. Export the chat first.
2. Generate or refine `formal-report-draft.md`.
3. Use `sbti-role-catalog.md` when choosing roles.
4. Publish the markdown report to Feishu Docs.
5. If available, return the document link or CLI output.
6. Keep SBTI as a behavior-based inference, not a diagnosis.
```

## 8. Publish and Notify in Feishu

```text
Use the workflow files in this folder to generate the Chinese report for "<chat name>", publish it to Feishu Docs, and then send a Feishu chat notification.

Requirements:
1. Export the chat first.
2. Generate or refine `formal-report-draft.md`.
3. Use `sbti-role-catalog.md` when choosing roles.
4. Publish the markdown report to Feishu Docs.
5. Send a short Feishu message to the target chat with the result.
6. Return the publish result and notification result.
```

## 9. Feishu Chat SBTI Report

```text
Use the workflow files in this folder to export the Feishu chat "<chat name>" with chat id "<chat-id>", then generate a Chinese SBTI report.

Requirements:
1. Use Feishu CLI raw API access through the Feishu chat pipeline.
2. Export the chat history first.
3. Read `sbti-role-catalog.md`.
4. Generate or refine `formal-report-draft.md`.
5. Treat SBTI as a behavior-based inference, not a diagnosis.
6. Use only the fixed 27 roles.
7. Use transcript evidence whenever possible.
```

## 10. Feishu Group Workflow Report

```text
Use the workflow files in this folder to export the Feishu group "<group name>" with chat id "<chat-id>", then generate a Chinese team workflow and SBTI report.

Requirements:
1. Export the Feishu group history first.
2. Force group mode if needed.
3. Read `sbti-role-catalog.md`.
4. Analyze team structure, hidden hierarchy, role split, and likely SBTI roles of key members.
5. Generate a Chinese formal report draft.
6. Focus on workflow and role split before SBTI.
7. Choose all roles only from the fixed 27-role catalog.
```

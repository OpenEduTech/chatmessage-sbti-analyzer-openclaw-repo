# ChatMessage SBTI Analyzer for OpenClaw

Installable OpenClaw / Codex skill for exporting WeChat or Feishu chats and generating Chinese SBTI reports with:

- a fixed 27-role SBTI catalog
- role avatar insertion in final reports
- reusable prompts, templates, and polishing workflow

## 中文版

### 项目简介

`chatmessage-sbti-analyzer-openclaw-skill` 是一个面向 OpenClaw 的可安装技能目录，用于导出和分析聊天消息，并将其整理为中文 SBTI 风格的人格分析、关系分析与团队协作报告。

当前支持的数据来源：

- 微信聊天记录
- 飞书单聊与群聊消息

适用场景包括：

- 单聊人格分析
- 合伙人 / 工作搭档分析
- 家庭 / 亲密关系分析
- 群聊工作模式分析
- 时间切片聊天分析
- 多消息源的协作关系分析

### 重要前置条件

这个仓库不会自动帮用户安装消息导出 CLI。

在使用本仓库之前，请先按数据来源准备对应工具：

1. 如果分析微信聊天，请先安装并初始化 `wechat-cli`
2. 如果分析飞书聊天，请先安装并登录 `lark-cli`
3. 确认本地有可用的 Python 3 环境
4. 确认本地或账号侧已经具备访问聊天数据的权限

相关项目：

- 微信 CLI: https://github.com/freestylefly/wechat-cli
- 飞书 / Lark CLI: 请参考飞书开放平台或 Lark CLI 官方安装说明

### 微信使用前置

#### Windows

请确保：

- 已安装并登录微信
- 已安装可用的 Python
- 已安装并可调用的 `wechat-cli`

检查：

```powershell
python --version
wechat-cli --help
wechat-cli init
wechat-cli sessions
```

#### macOS / Linux

请确保：

- 已安装并登录微信
- 已安装可用的 Python 3
- 已安装并可调用的 `wechat-cli`

检查：

```bash
python3 --version
wechat-cli --help
wechat-cli init
wechat-cli sessions
```

### 飞书使用前置

请确保：

- 已安装并登录 `lark-cli`
- 已完成 CLI 初始化
- 已安装可用的 Python 3
- 当前账号具备访问飞书消息接口的权限

检查：

```bash
python3 --version
lark-cli auth status
```

如需直接访问消息接口，可再验证：

```bash
lark-cli api GET /open-apis/im/v1/chats
```

### 安装方式

推荐把这个仓库地址直接交给 OpenClaw 进行安装：

```text
https://github.com/OpenEduTech/chatmessage-sbti-analyzer-openclaw-skill
```

安装时建议让 OpenClaw 使用技能名：

```text
wechat-sbti-analyzer
```

例如可以直接告诉 OpenClaw：

```text
Install the skill from https://github.com/OpenEduTech/chatmessage-sbti-analyzer-openclaw-skill
```

安装完成后，OpenClaw 至少应能看到这些关键文件：

- `SKILL.md`
- `OPENCLAW.md`
- `agents/openai.yaml`
- `scripts/`
- `references/`

### 这个仓库做什么

本仓库在消息导出 CLI 之上增加了一层更高阶的分析流程：

1. 导出目标聊天或群聊
2. 生成统一的聊天文本与元数据
3. 生成固定 27 角色的 SBTI 角色库与头像清单
4. 生成正式报告模板
5. 生成中文正式报告初稿
6. 生成最终润色提示词
7. 可选地通过飞书 CLI 把报告发布到飞书文档或发送通知

### SBTI 性格测试是什么

在这个仓库里，`SBTI` 指的是一种基于聊天行为模式的角色化人格分析框架。

你可以把它理解为：

- 通过聊天中的表达方式、推进方式、情绪反应和社交风格来判断一个人的行为倾向
- 最终不是输出抽象维度缩写，而是落到更容易理解的角色标签
- 更适合做聊天画像、关系分析和团队协作分析

需要注意：

- 这里的 SBTI 不是临床诊断
- 也不是严格意义上的标准心理测评量表
- 它更像是一套用于聊天分析的固定角色系统

### 27 个角色简表

#### 摆烂躺平组

- `DEAD` 死者：彻底躺平，低反应、低投入、虚无感强
- `ZZZZ` 装死者：常年困倦或掉线，存在感低
- `MALO` 吗喽：佛系摆烂型打工人，能混则混
- `IMFW` 废物：强自嘲和低自我评价，容易先否定自己
- `OJBK` 无所谓人：很少较真，主打都行、可以、没关系

#### 情绪内耗组

- `IMSB` 自我攻击者：遇事容易先怪自己，内耗重
- `OH-NO` 哦不人：焦虑敏感，习惯先想坏结果
- `THAN-K` 感恩者：老好人倾向，容易过度感谢和讨好
- `ATM-er` 送钱者：容易为别人付出时间、精力和资源
- `LOVE-R` 多情者：情绪感受深，容易被关系牵动
- `JOKE-R` 小丑：用搞笑和扮丑来活跃气氛或缓冲压力
- `HHHH` 傻乐者：表面轻松搞笑，内里可能更敏感

#### 人间清醒组

- `BOSS` 领导者：定方向、控节奏、天然想带队
- `CTRL` 拿捏者：理性控场，擅长判断和拿捏局面
- `GOGO` 行者：执行力强，少空谈，想到就做
- `THIN-K` 思考者：偏理性分析，先想清楚再行动
- `SHIT` 狗屎人：嘴上吐槽、心里清醒，常收拾残局
- `MONK` 僧人：佛系抽离，重安静、重边界、重内在稳定

#### 社交 / 个性组

- `MUM` 妈妈：爱照顾人，操心、补位、维系关系
- `FAKE` 伪人：社交切换感强，不轻易暴露真实想法
- `SEXY` 尤物：自信张扬，天然容易成为焦点
- `SOLO` 孤儿：独处偏好强，边界感强，社交耗能
- `FUCK` 草者：反骨、叛逆、不服管，压不住
- `WOC!` 握草人：直率暴躁，情绪反应快
- `DRUN-K` 酒鬼：习惯借酒表达情绪或释放压力
- `POOR` 贫穷者：强打工人生存感，经常围绕资源和钱
- `Dior-s` 屌丝：犬儒、自嘲、对成功学和主流叙事有距离感

### 固定角色库

当前产品内置固定的 27 个 SBTI 角色，分为 4 大组：

- 摆烂躺平组
- 情绪内耗组
- 人间清醒组
- 社交 / 个性组

生成报告时必须：

- 只从这 27 个角色中选择 `1` 个主角色和 `2` 个备选角色
- 明确写出 `分组 / 中文名 / 代号`
- 不允许自创额外角色名
- 最终正式稿应尽量插入对应角色头像

固定角色定义见：

- `references/sbti-role-catalog.md`
- `references/sbti-role-avatar-manifest.md`

### 微信流水线

安装后，也可以直接这样调用：

```text
Use $wechat-sbti-analyzer to analyze a WeChat chat and generate a Chinese formal SBTI report.
```

生成微信报告初稿：

```bash
python3 ./scripts/wechat_sbti_common.py draft --chat-name "<chat name>"
```

指定日期范围：

```bash
python3 ./scripts/wechat_sbti_common.py draft --chat-name "<chat name>" --start-date "2026-04-01" --end-date "2026-04-09"
```

如果不指定日期范围，则默认分析全部聊天记录。

Windows：

```powershell
python .\scripts\wechat_sbti_common.py draft --chat-name "<chat name>"
```

### 飞书流水线

生成飞书聊天报告初稿：

```bash
python3 ./scripts/feishu_chat_pipeline.py draft --chat-id "<chat-id>" --chat-name "<chat name>"
```

指定日期范围：

```bash
python3 ./scripts/feishu_chat_pipeline.py draft --chat-id "<chat-id>" --chat-name "<chat name>" --start-date "2026-04-01" --end-date "2026-04-09"
```

如果不指定日期范围，则默认分析全部聊天记录。

如果明确是群聊：

```bash
python3 ./scripts/feishu_chat_pipeline.py draft --chat-id "<chat-id>" --chat-name "<group name>" --chat-type group
```

Windows：

```powershell
python .\scripts\feishu_chat_pipeline.py draft --chat-id "<chat-id>" --chat-name "<chat name>"
```

### 飞书发布能力

本仓库还支持把生成好的 Markdown 报告发布到飞书文档，或者向飞书聊天发送通知。

发布文档：

```bash
python3 ./scripts/publish_to_feishu.py doc --file ./exports/wechat-sbti/<run>/formal-report-final.md --title "SBTI Report"
```

发送通知：

```bash
python3 ./scripts/publish_to_feishu.py notify --chat-id "<chat-id>" --text "The SBTI report has been generated."
```

### 输出文件

一次成功运行通常会生成：

- `all-messages.txt`
- `metadata.json`
- `sbti-role-catalog.md`
- `sbti-role-avatar-manifest.md`
- `sbti-analysis-prompt.md`
- `formal-report-template.md`
- `formal-report-draft.md`
- `formal-report-polish-prompt.md`

### 输出原则

- SBTI 在本仓库中属于基于聊天行为模式的推断，不是正式心理测评
- 报告应优先使用聊天证据，而不是只给抽象标签
- 在给出最终角色之前，应先定义本次报告使用的 SBTI 评价框架
- 每个人都应输出 `1` 个主角色和 `2` 个备选角色
- 群聊分析应先看工作模式和角色分工，再看成员的 SBTI 角色倾向

### 如何直接润色成正式报告

执行 `draft` 后，目录里会额外生成一个 `formal-report-polish-prompt.md`。

这个文件用于：

- 直接把草稿推进成完整正式稿
- 删除所有“待补充”“初判”“候选”等模板痕迹
- 强制引用固定的 27 个角色库
- 尽量在主角色标题附近插入对应头像
- 输出可直接交付的完整中文报告

默认使用方式：

1. 把 `all-messages.txt`、`sbti-role-catalog.md`、`formal-report-draft.md` 和 `formal-report-polish-prompt.md` 一起交给模型
2. 让模型按 `formal-report-polish-prompt.md` 的要求直接输出最终正式报告
3. 将输出保存为你自己的正式稿文件，例如 `formal-report-final.md`

## English

### Overview

`chatmessage-sbti-analyzer-openclaw-skill` is an installable OpenClaw skill for exporting and analyzing chat messages, then turning them into Chinese SBTI-style personality, relationship, and team-workflow reports.

Supported data sources:

- WeChat chats
- Feishu one-to-one and group chats

Typical use cases:

- one-to-one personality analysis
- founder or work-partner analysis
- family or intimate relationship analysis
- group workflow analysis
- time-sliced chat analysis
- multi-source collaboration analysis

### Important Prerequisites

This repository does not install chat-export CLIs for the user.

Before using this skill, prepare the corresponding tools for your data source:

1. For WeChat analysis, install and initialize `wechat-cli`
2. For Feishu analysis, install and sign in to `lark-cli`
3. Make sure Python 3 is available locally
4. Make sure your local machine or account already has permission to access the relevant chat data

Related tools:

- WeChat CLI: https://github.com/freestylefly/wechat-cli
- Feishu / Lark CLI: please follow the official Feishu platform or official Lark CLI installation guide

### WeChat Prerequisites

#### Windows

Make sure you have:

- WeChat installed and signed in
- a working Python installation
- `wechat-cli` installed and callable

Checks:

```powershell
python --version
wechat-cli --help
wechat-cli init
wechat-cli sessions
```

#### macOS / Linux

Make sure you have:

- WeChat installed and signed in
- a working Python 3 installation
- `wechat-cli` installed and callable

Checks:

```bash
python3 --version
wechat-cli --help
wechat-cli init
wechat-cli sessions
```

### Feishu Prerequisites

Make sure you have:

- `lark-cli` installed and signed in
- CLI initialization completed
- a working Python 3 installation
- permission to access the relevant Feishu chat APIs

Checks:

```bash
python3 --version
lark-cli auth status
```

If you want to verify message API access directly:

```bash
lark-cli api GET /open-apis/im/v1/chats
```

### Installation

The recommended installation flow is to give OpenClaw this repository URL directly:

```text
https://github.com/OpenEduTech/chatmessage-sbti-analyzer-openclaw-skill
```

Ask OpenClaw to install it using the skill name:

```text
wechat-sbti-analyzer
```

For example:

```text
Install the skill from https://github.com/OpenEduTech/chatmessage-sbti-analyzer-openclaw-skill
```

After installation, OpenClaw should at minimum see these files:

- `SKILL.md`
- `OPENCLAW.md`
- `agents/openai.yaml`
- `scripts/`
- `references/`

### What This Repository Does

This skill adds a higher-level analysis workflow on top of chat-export CLIs:

1. export the target chat
2. generate unified transcript text and metadata
3. generate the fixed 27-role SBTI catalog and avatar manifest
4. generate a formal report template
5. generate a Chinese draft report
6. generate a final polishing prompt
7. optionally publish the report to Feishu Docs or send a Feishu notification

### What SBTI Means in This Repository

In this repository, `SBTI` is a role-based personality reading framework inferred from chat behavior.

You can think of it as:

- reading behavioral tendencies from expression style, execution style, emotional reaction, and social style in chats
- mapping those tendencies to concrete role labels instead of only abstract dimensions
- using the result for chat profiling, relationship reading, and team-collaboration analysis

Important caveats:

- this is not a clinical diagnosis
- this is not a formal standardized psychological test
- it is a fixed-role system designed for transcript-based analysis

### Quick Guide to the 27 Roles

#### Laid-Back / Shutdown Roles

- `DEAD`: fully checked out, low-reactivity, low-engagement
- `ZZZZ`: sleepy, absent, or chronically low-presence
- `MALO`: laid-back worker, low-intensity and anti-hustle
- `IMFW`: self-deprecating and quick to dismiss self-worth
- `OJBK`: easy-going, rarely wants conflict or friction

#### Emotional-Overload Roles

- `IMSB`: self-blaming, highly prone to internal attack
- `OH-NO`: anxious, sensitive, and quick to expect bad outcomes
- `THAN-K`: over-grateful people-pleaser type
- `ATM-er`: tends to over-give time, energy, or resources
- `LOVE-R`: emotionally driven and easily moved by relationships
- `JOKE-R`: keeps the room light through humor or self-mockery
- `HHHH`: playful and funny on the surface, softer underneath

#### Clear-Headed Roles

- `BOSS`: directional, leading, and naturally takes charge
- `CTRL`: controlled, strategic, and good at reading the room
- `GOGO`: action-oriented, strong executor, low drag
- `THIN-K`: analytical and reflective before acting
- `SHIT`: cynical but clear-eyed, often ends up cleaning messes
- `MONK`: detached, calm, boundary-aware, and inwardly stable

#### Social / Personality Roles

- `MUM`: caring, nurturing, and always filling gaps for others
- `FAKE`: socially adaptive, guarded, and not easy to read
- `SEXY`: confident, expressive, and naturally attention-grabbing
- `SOLO`: highly independent, private, and low-social-energy
- `FUCK`: rebellious, anti-control, and hard to suppress
- `WOC!`: blunt, explosive, and fast-reacting
- `DRUN-K`: tends to use drinking as expression or release
- `POOR`: strongly shaped by survival pressure and scarcity
- `Dior-s`: cynical, self-mocking, and distant from mainstream success narratives

### Fixed Role System

This workflow uses a fixed 27-role SBTI catalog grouped into 4 categories:

- laid-back / shutdown roles
- emotional-overload roles
- clear-headed roles
- social / personality roles

Final reports must:

- choose exactly `1` main role and `2` backup roles from the fixed catalog
- print `group / Chinese role name / code` together
- avoid inventing extra role names
- preferably insert the matching role avatar near the main role heading

Role references:

- `references/sbti-role-catalog.md`
- `references/sbti-role-avatar-manifest.md`

### WeChat Pipeline

You can also invoke it directly after installation with:

```text
Use $wechat-sbti-analyzer to analyze a WeChat chat and generate a Chinese formal SBTI report.
```

Generate a WeChat draft report:

```bash
python3 ./scripts/wechat_sbti_common.py draft --chat-name "<chat name>"
```

Limit analysis to a date range:

```bash
python3 ./scripts/wechat_sbti_common.py draft --chat-name "<chat name>" --start-date "2026-04-01" --end-date "2026-04-09"
```

If no date range is provided, the workflow analyzes the full chat history.

Windows:

```powershell
python .\scripts\wechat_sbti_common.py draft --chat-name "<chat name>"
```

### Feishu Pipeline

Generate a Feishu draft report:

```bash
python3 ./scripts/feishu_chat_pipeline.py draft --chat-id "<chat-id>" --chat-name "<chat name>"
```

Limit analysis to a date range:

```bash
python3 ./scripts/feishu_chat_pipeline.py draft --chat-id "<chat-id>" --chat-name "<chat name>" --start-date "2026-04-01" --end-date "2026-04-09"
```

If no date range is provided, the workflow analyzes the full chat history.

If the target is explicitly a group chat:

```bash
python3 ./scripts/feishu_chat_pipeline.py draft --chat-id "<chat-id>" --chat-name "<group name>" --chat-type group
```

Windows:

```powershell
python .\scripts\feishu_chat_pipeline.py draft --chat-id "<chat-id>" --chat-name "<chat name>"
```

### Feishu Publishing

This repository also supports publishing generated Markdown reports to Feishu Docs or sending a Feishu chat notification.

Publish a document:

```bash
python3 ./scripts/publish_to_feishu.py doc --file ./exports/wechat-sbti/<run>/formal-report-final.md --title "SBTI Report"
```

Send a notification:

```bash
python3 ./scripts/publish_to_feishu.py notify --chat-id "<chat-id>" --text "The SBTI report has been generated."
```

### Generated Artifacts

A successful run usually creates:

- `all-messages.txt`
- `metadata.json`
- `sbti-role-catalog.md`
- `sbti-role-avatar-manifest.md`
- `sbti-analysis-prompt.md`
- `formal-report-template.md`
- `formal-report-draft.md`
- `formal-report-polish-prompt.md`

### Output Principles

- SBTI in this repository is a behavior-based inference, not a formal diagnosis
- reports should prioritize transcript evidence rather than abstract labels alone
- define the SBTI rubric used in the report before assigning final roles
- each subject should receive `1` main role and `2` backup roles
- for group analysis, focus first on operating model and role split, then on SBTI role tendency

### How to Polish into a Final Report

After running `draft`, the output directory also includes `formal-report-polish-prompt.md`.

It is meant to:

- turn the draft into a complete formal report
- remove template traces such as placeholders or tentative wording
- force the use of the fixed 27-role catalog
- insert the matching avatar near the main role when possible
- produce a deliverable Chinese final report

Recommended usage:

1. give the model `all-messages.txt`, `sbti-role-catalog.md`, `formal-report-draft.md`, and `formal-report-polish-prompt.md`
2. ask it to output the final formal report directly according to `formal-report-polish-prompt.md`
3. save the result as your own final file, for example `formal-report-final.md`

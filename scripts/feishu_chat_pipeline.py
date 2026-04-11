import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from shutil import copy2, which
from urllib.parse import urlencode

ROLE_CATALOG_MD = """# SBTI Fixed Role Catalog

本产品使用固定的 27 个角色作为 SBTI 人格库，不允许在报告中自创额外角色。

## 摆烂躺平组

- DEAD 死者
- ZZZZ 装死者
- MALO 吗喽
- IMFW 废物
- OJBK 无所谓人

## 情绪内耗组

- IMSB 自我攻击者
- OH-NO 哦不人
- THAN-K 感恩者
- ATM-er 送钱者
- LOVE-R 多情者
- JOKE-R 小丑
- HHHH 傻乐者

## 人间清醒组

- BOSS 领导者
- CTRL 拿捏者
- GOGO 行者
- THIN-K 思考者
- SHIT 狗屎人
- MONK 僧人

## 社交 / 个性组

- MUM 妈妈
- FAKE 伪人
- SEXY 尤物
- SOLO 孤儿
- FUCK 草者
- WOC! 握草人
- DRUN-K 酒鬼
- POOR 贫穷者
- Dior-s 屌丝

## 使用规则

- 每个人必须从这 27 个角色中选择 1 个主角色。
- 每个人必须给出 2 个备选角色。
- 报告中必须明确写出分组、中文名和代号。
- SBTI 是基于聊天行为的角色推断，不是临床诊断或正式心理测评。
"""


def get_default_output_root():
    if sys.platform == "darwin":
        return Path.home() / "feishu-sbti-exports"
    if sys.platform == "win32":
        return Path("D:/code_folder/exports/feishu-sbti")
    return Path.cwd() / "exports" / "feishu-sbti"


DEFAULT_OUTPUT_ROOT = get_default_output_root()

ROLE_AVATAR_MANIFEST_MD = """# SBTI Role Avatar Manifest

Use the avatar images in `role-avatars/` when writing final reports.

## Output rule

- When a final report assigns a main SBTI role, add the matching avatar near that role heading.
- Prefer standard Markdown image syntax.
- Suggested format:

```md
![BOSS avatar](role-avatars/BOSS.jpg)
```

- In final prose, print the role as `分组 / 中文名 / 代号`.
- The image file name always matches the role code.
"""

ASSET_ROOT = Path(__file__).resolve().parent.parent / "assets"
ROLE_AVATAR_SOURCE_DIR = ASSET_ROOT / "role-avatars"
ROLE_AVATAR_MANIFEST_SOURCE = Path(__file__).resolve().parent.parent / "references" / "sbti-role-avatar-manifest.md"


def find_lark_cli():
    candidates = [
        "lark-cli",
        "feishu-cli",
        str(Path.home() / ".npm-global/bin/lark-cli"),
        str(Path.home() / ".local/bin/lark-cli"),
        "/opt/homebrew/bin/lark-cli",
        "/usr/local/bin/lark-cli",
    ]
    for candidate in candidates:
        if Path(candidate).name == candidate:
            resolved = which(candidate)
            if resolved:
                return resolved
        elif Path(candidate).exists():
            return candidate
    return None


def run_lark_cli(args):
    cli = find_lark_cli()
    if not cli:
        raise RuntimeError(
            "Could not find lark-cli. Install it first, then run `lark-cli config init` and `lark-cli auth login --recommend`."
        )

    completed = subprocess.run(
        [cli, *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or completed.stdout.strip())
    return completed


def sanitize_name(value):
    return "".join("_" if ch in '<>:"/\\|?*' else ch for ch in value)


def normalize_time_range(start_time=None, end_time=None, start_date=None, end_date=None):
    resolved_start = start_time
    resolved_end = end_time
    if start_date:
        resolved_start = f"{start_date} 00:00:00"
    if end_date:
        resolved_end = f"{end_date} 23:59:59"
    if resolved_start and resolved_end:
        start_dt = datetime.fromisoformat(resolved_start.replace(" ", "T"))
        end_dt = datetime.fromisoformat(resolved_end.replace(" ", "T"))
        if start_dt > end_dt:
            raise ValueError("Start time must be earlier than or equal to end time.")
    return resolved_start, resolved_end


def parse_time(value):
    if not value:
        return ""
    try:
        ivalue = int(str(value))
    except ValueError:
        return str(value)

    if ivalue > 10_000_000_000:
        ivalue = ivalue / 1000
    return datetime.fromtimestamp(ivalue).strftime("%Y-%m-%d %H:%M:%S")


def parse_message_content(message):
    message_type = message.get("msg_type") or message.get("message_type") or "unknown"
    body = message.get("body") or {}
    raw_content = body.get("content") or message.get("content") or ""

    if isinstance(raw_content, str):
        try:
            content_obj = json.loads(raw_content)
        except Exception:
            content_obj = {"text": raw_content}
    elif isinstance(raw_content, dict):
        content_obj = raw_content
    else:
        content_obj = {}

    if message_type == "text":
        return content_obj.get("text") or str(raw_content)

    if message_type == "post":
        parts = []
        for locale in content_obj.values():
            rows = locale.get("content", []) if isinstance(locale, dict) else []
            for row in rows:
                for item in row:
                    text = item.get("text")
                    if text:
                        parts.append(text)
        return " ".join(parts) or "[post]"

    placeholders = {
        "file": "[file]",
        "image": "[image]",
        "audio": "[audio]",
        "media": "[media]",
        "sticker": "[sticker]",
        "interactive": "[card]",
        "share_chat": "[shared chat]",
        "share_user": "[shared user]",
        "location": "[location]",
    }
    if message_type in placeholders:
        return placeholders[message_type]

    text = content_obj.get("text") or str(raw_content)
    return text[:500] if text else f"[{message_type}]"


def parse_sender_name(message):
    sender = message.get("sender") or {}
    for key in ("name", "sender_name"):
        if sender.get(key):
            return sender[key]

    sender_id = sender.get("sender_id") or {}
    for key in ("user_id", "union_id", "open_id"):
        if sender_id.get(key):
            return sender_id[key]
    return "unknown"


def format_transcript_line(message):
    timestamp = parse_time(message.get("create_time") or message.get("update_time"))
    sender = parse_sender_name(message)
    content = parse_message_content(message).replace("\n", " ").strip()
    return f"[{timestamp}] {sender}: {content}"


def get_messages_page(chat_id, page_size, page_token=None, start_time=None, end_time=None):
    params = {
        "container_id_type": "chat",
        "container_id": chat_id,
        "page_size": page_size,
    }
    if page_token:
        params["page_token"] = page_token
    if start_time:
        params["start_time"] = start_time
    if end_time:
        params["end_time"] = end_time

    path = "/open-apis/im/v1/messages?" + urlencode(params)
    completed = run_lark_cli(["api", "GET", path])
    return json.loads(completed.stdout)


def build_analysis_prompt(chat_id, chat_name):
    return "\n".join(
        [
            "# SBTI Analysis Prompt",
            "",
            "Use the attached transcript file `all-messages.txt` to analyze the people in the Feishu conversation.",
            "",
            f"- Chat name: {chat_name}",
            f"- Chat id: {chat_id}",
            "",
            "Requirements:",
            "",
            "1. Infer likely SBTI roles as behavior-based inference, not diagnosis.",
            "2. Use the fixed role library in `sbti-role-catalog.md` as the only allowed role source.",
            "3. Define the SBTI rubric used in this report before assigning roles.",
            "4. Keep the rubric grounded in repeated wording, interaction patterns, and observable behavior.",
            "5. For each key person, summarize role style, communication style, decision style, and pressure response.",
            "6. Give one main SBTI role and two backup roles.",
            "7. Print group / Chinese role name / code together for each final role.",
            "8. When writing a final report, insert the matching avatar image from `role-avatars/` near the main role heading.",
            "9. Analyze interaction structure, conflict pattern, and complementarity.",
        ]
    )


def export_feishu_chat(chat_id, chat_name, output_root, page_size, start_time, end_time):
    run_dir = output_root / f"{sanitize_name(chat_name)}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    run_dir.mkdir(parents=True, exist_ok=True)

    all_lines = []
    page_index = 0
    page_token = None

    while True:
        page = get_messages_page(chat_id, page_size, page_token=page_token, start_time=start_time, end_time=end_time)
        page_path = run_dir / f"history-page-{page_index:04d}.json"
        page_path.write_text(json.dumps(page, ensure_ascii=False, indent=2), encoding="utf-8")

        data = page.get("data") or {}
        items = data.get("items") or []
        all_lines.extend(format_transcript_line(item) for item in items)
        print(f"Fetched page {page_index} with {len(items)} messages")

        if not data.get("has_more"):
            break
        page_index += 1
        page_token = data.get("page_token")
        if not page_token:
            break

    messages_path = run_dir / "all-messages.txt"
    messages_path.write_text("\n".join(all_lines), encoding="utf-8")

    metadata = {
        "framework": "SBTI",
        "source": "feishu",
        "exported_at": datetime.now().isoformat(timespec="seconds"),
        "chat_id": chat_id,
        "chat_name": chat_name,
        "output_dir": str(run_dir),
        "page_size": page_size,
        "message_count": len(all_lines),
        "start_time": start_time,
        "end_time": end_time,
    }
    metadata_path = run_dir / "metadata.json"
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    role_catalog_path = run_dir / "sbti-role-catalog.md"
    role_catalog_path.write_text(ROLE_CATALOG_MD, encoding="utf-8")

    prompt_path = run_dir / "sbti-analysis-prompt.md"
    prompt_path.write_text(build_analysis_prompt(chat_id, chat_name), encoding="utf-8")

    return {
        "run_dir": run_dir,
        "messages_path": messages_path,
        "metadata_path": metadata_path,
        "prompt_path": prompt_path,
        "message_count": len(all_lines),
    }


def read_metadata(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def get_transcript_lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def get_speaker_stats(lines):
    counter = Counter()
    for line in lines:
        match = re.match(r"^\[[^\]]+\] ([^:]+):", line)
        if match:
            counter[match.group(1).strip()] += 1
    return sorted(counter.items(), key=lambda item: item[1], reverse=True)


def get_speaker_samples(lines, speaker, limit=3):
    pattern = re.compile(r"^\[[^\]]+\] ([^:]+):\s*(.*)$")
    samples = []
    for line in lines:
        match = pattern.match(line)
        if match and match.group(1).strip() == speaker:
            content = match.group(2).strip()
            if content:
                samples.append(content)
        if len(samples) >= limit:
            break
    return samples


def detect_group_chat(chat_type, speaker_stats):
    if chat_type == "group":
        return True
    if chat_type == "personal":
        return False
    return len(speaker_stats) > 2


def get_time_range_text(metadata):
    if metadata.get("start_time") or metadata.get("end_time"):
        return f"{metadata.get('start_time') or ''} ~ {metadata.get('end_time') or ''}".strip()
    return "全量导出"


def build_personal_template(chat_name, metadata, speaker_stats, transcript_path):
    speaker_lines = [f"- {name}: {count} messages" for name, count in speaker_stats]
    return "\n".join(
        [
            "# Formal Feishu SBTI and Relationship Report",
            "",
            "Write the final prose in Chinese.",
            "",
            "## Scope",
            "",
            f"- Transcript: `{transcript_path}`",
            f"- Chat target: {chat_name}",
            f"- Exported at: {metadata.get('exported_at')}",
            f"- Message count: {metadata.get('message_count')}",
            f"- Time range: {get_time_range_text(metadata)}",
            "",
            "## Speaker Stats",
            "",
            *speaker_lines,
            "",
            "## Executive Summary",
            "",
            "- Most likely SBTI role for the other person:",
            "- Backup roles:",
            "- Core interaction pattern:",
            "- Main complementarity:",
            "- Main conflict risk:",
            "",
            "## SBTI Rubric",
            "",
            "- Define the SBTI dimensions used in this report before giving the final role call.",
            "- Keep the dimension wording behavior-based and specific to chat evidence.",
            "- Choose the final role only from `sbti-role-catalog.md`.",
            "- Output format: group + Chinese role name + code, plus two backup roles.",
        ]
    )


def build_group_template(chat_name, metadata, speaker_stats, transcript_path):
    speaker_lines = [f"- {name}: {count} messages" for name, count in speaker_stats[:10]]
    member_sections = []
    for name, _count in speaker_stats[:8]:
        member_sections.extend(
            [
                f"## Member: {name}",
                "",
                "### Most Likely SBTI Role",
                "",
                "### Backup Roles",
                "",
                "### Functional Role",
                "",
                "### Communication Pattern",
                "",
                "### Pressure Response",
                "",
                "### Key Evidence",
                "",
            ]
        )
    return "\n".join(
        [
            "# Formal Feishu Group Workflow and SBTI Report",
            "",
            "Write the final prose in Chinese.",
            "",
            f"- Transcript: `{transcript_path}`",
            f"- Group name: {chat_name}",
            f"- Exported at: {metadata.get('exported_at')}",
            f"- Message count: {metadata.get('message_count')}",
            f"- Time range: {get_time_range_text(metadata)}",
            "",
            "## Core Speaker Stats",
            "",
            *speaker_lines,
            "",
            "## Executive Summary",
            "",
            "- What kind of work group is this:",
            "- Who is the core driver:",
            "- What are the main layers or roles:",
            "- Main team strength:",
            "- Main structural risk:",
            "",
            "## Group Working Model",
            "",
            "### Operating Logic",
            "",
            "### Hidden Hierarchy and Role Split",
            "",
            "### Sources of Efficiency",
            "",
            "### Bottlenecks",
            "",
            "## SBTI Rubric",
            "",
            "- Define the SBTI dimensions used in this report before assigning member roles.",
            "- Keep the rubric tied to work behavior and collaboration style.",
            "- Choose each member's final role only from `sbti-role-catalog.md`.",
            "- Output format: group + Chinese role name + code, plus two backup roles.",
            "",
            *member_sections,
        ]
    )


def build_personal_draft(chat_name, metadata, speaker_stats, lines, transcript_path):
    speaker_summary = [f"- {name}: {count} 条" for name, count in speaker_stats]
    if len(speaker_stats) > 1:
        sample_speaker = speaker_stats[1][0] if speaker_stats[0][0] == "me" else speaker_stats[0][0]
    elif speaker_stats:
        sample_speaker = speaker_stats[0][0]
    else:
        sample_speaker = chat_name
    sample_bullets = [f"- {sample}" for sample in get_speaker_samples(lines, sample_speaker, 3)] or ["- 待从聊天原文中补充代表性表达"]
    return "\n".join(
        [
            "# 性格与互动关系分析报告",
            "",
            "## 一、分析范围与方法说明",
            "",
            "本报告基于以下飞书聊天导出文件进行分析：",
            "",
            f"- `{transcript_path}`",
            "",
            "这是一份基于聊天行为的 SBTI 角色推断，不是正式心理测评。",
            "",
            "样本信息：",
            "",
            f"- 聊天对象：{chat_name}",
            f"- 导出时间：{metadata.get('exported_at')}",
            f"- 消息总数：{metadata.get('message_count')}",
            f"- 时间范围：{get_time_range_text(metadata)}",
            "",
            "发言量分布：",
            "",
            *speaker_summary,
            "",
            "## 二、结论摘要",
            "",
            "从这份飞书聊天记录看，双方互动并不是完全对称的，而是存在比较稳定的角色分化。",
            "- 一方更像推动者、节奏定义者或问题定义者。",
            "- 另一方更像承接者、回应者或执行稳定器。",
            "- 双方在压力下的表达方式和协作方式可能明显不同。",
            "",
            "## 三、SBTI 评价框架",
            "",
            "- 先定义本报告使用的 SBTI 维度或判断规则。",
            "- 维度说明尽量用行为语言表达。",
            "- 每个维度都要能在聊天证据中找到支撑。",
            "- 最终角色必须从 `sbti-role-catalog.md` 的 27 个固定角色中选择。",
            "",
            "## 四、SBTI 角色初步分析",
            "",
            "- 最可能 SBTI 角色（分组 / 中文名 / 代号）：待补充",
            "- 备选角色：待补充",
            "- 关键证据：待补充",
            "- 置信度说明：待补充",
            "",
            "## 五、互动模式初判",
            "",
            "- 可以重点分析谁在定义目标、谁在承接细节。",
            "- 可以分析双方谁更重视效率与结果，谁更重视体验与关系。",
            "- 可以分析双方在压力时是更倾向强化控制，还是更倾向表达感受。",
            "",
            "## 六、可直接引用的原始表达",
            "",
            *sample_bullets,
        ]
    )


def build_group_draft(chat_name, metadata, speaker_stats, lines, transcript_path):
    speaker_summary = [f"- {name}: {count} 条" for name, count in speaker_stats]
    member_sections = []
    for name, count in speaker_stats[:6]:
        samples = get_speaker_samples(lines, name, 2) or ["待补充"]
        member_sections.extend(
            [
                f"## 成员：{name}",
                "",
                f"- 发言量：{count} 条",
                "- 群内功能角色初判：待补充",
                "- 最可能 SBTI 角色（分组 / 中文名 / 代号）：待补充",
                "- 备选角色：待补充",
                "- 沟通模式：待补充",
                "- 压力反应：待补充",
                "- 代表性表达候选：",
                *[f"  - {sample}" for sample in samples],
                "",
            ]
        )
    return "\n".join(
        [
            "# 工作群工作模式与成员 SBTI 分析报告",
            "",
            "## 一、分析范围与方法说明",
            "",
            "本报告基于以下飞书群聊导出文件进行分析：",
            "",
            f"- `{transcript_path}`",
            "",
            "这是一份基于工作对话的 SBTI 倾向和协作模式分析，不是正式心理测评。",
            "",
            f"- 群名：{chat_name}",
            f"- 导出时间：{metadata.get('exported_at')}",
            f"- 消息总数：{metadata.get('message_count')}",
            f"- 时间范围：{get_time_range_text(metadata)}",
            f"- 发言人数：{len(speaker_stats)}",
            "",
            "发言量分布：",
            "",
            *speaker_summary,
            "",
            "## 二、结论摘要",
            "",
            "这个飞书群更像一个围绕核心任务运转的小型协作群，而不是平均分布式讨论群。",
            "- 头部发言者很可能承担了更多方向、节奏或评审责任。",
            "- 中间层成员更可能承接方案、流程、版本或交付。",
            "- 低频成员可能负责局部输入、执行或外部信息补充。",
            "",
            "## 三、群组工作模式初判",
            "",
            "- 核对谁在定义目标、截止时间和优先级。",
            "- 核对谁在把目标翻译成文档、方案、产品或交付。",
            "- 核对谁在提供外部机会、商业判断或行业信号。",
            "",
            "## 四、SBTI 评价框架",
            "",
            "- 先定义本报告使用的 SBTI 维度或判断规则。",
            "- 框架必须与团队协作行为相关，而不是停留在抽象标签上。",
            "- 每位成员的角色判断都要回到聊天证据。",
            "- 每位成员的最终角色必须从 `sbti-role-catalog.md` 的 27 个固定角色中选择。",
            "",
            "## 五、成员逐一分析",
            "",
            *member_sections,
        ]
    )


def build_polish_prompt(chat_name, metadata, speaker_stats, transcript_path, draft_path, is_group):
    speaker_lines = [f"- {name}: {count} 条" for name, count in speaker_stats[:10]]
    report_kind = "飞书群组工作模式与成员 SBTI 正式报告" if is_group else "飞书人物关系与 SBTI 正式报告"
    focus_lines = [
        "- 保留现有草稿中的结构优点，但删除所有“待补充”“初判”“候选”等占位表达。",
        "- 最终输出必须是可直接交付的完整中文报告，而不是提纲或半成品。",
        "- 先简要定义本报告使用的 SBTI 评价框架，再进入人物或成员分析。",
        "- 最终角色必须从 `sbti-role-catalog.md` 的 27 个固定角色中选择，不得自创角色。",
        "- 每个重要判断都要尽量引用聊天中的具体表达、重复行为或互动模式作为证据。",
        "- 报告中的角色写法统一为：分组 / 中文名 / 代号。",
        "- 为每个主角色插入对应头像，头像文件来自 `role-avatars/`，可参考 `sbti-role-avatar-manifest.md`。",
        "- 语气保持正式、克制、可信，避免把 SBTI 写成临床诊断。",
    ]
    if is_group:
        focus_lines.extend(
            [
                "- 先写清群组的工作模式、隐性层级、角色分工，再给核心成员做 SBTI 画像。",
                "- 对每位核心成员至少写清：功能角色、沟通方式、压力反应、最可能 SBTI 角色、备选角色、证据依据。",
                "- 最后给出团队优势、结构性风险和协作建议。",
            ]
        )
    else:
        focus_lines.extend(
            [
                "- 对双方至少写清：角色风格、沟通方式、决策方式、压力反应、最可能 SBTI 角色、备选角色、证据依据。",
                "- 写出双方的互补点、冲突点和关系建议。",
            ]
        )
    return "\n".join(
        [
            "# Formal SBTI Report Polish Prompt",
            "",
            "请基于以下材料，把现有草稿润色并补全成一版可直接交付的正式中文报告。",
            "",
            "## 使用材料",
            "",
            f"- 聊天对象 / 群名：{chat_name}",
            f"- 报告类型：{report_kind}",
            f"- 导出时间：{metadata.get('exported_at')}",
            f"- 消息总数：{metadata.get('message_count')}",
            f"- 时间范围：{get_time_range_text(metadata)}",
            f"- 聊天原文：`{transcript_path}`",
            f"- 当前草稿：`{draft_path}`",
            "- 固定角色库：`sbti-role-catalog.md`",
            "- 头像清单：`sbti-role-avatar-manifest.md`",
            "- 头像目录：`role-avatars/`",
            "",
            "## 说话人分布",
            "",
            *speaker_lines,
            "",
            "## 润色要求",
            "",
            *focus_lines,
            "",
            "## 输出要求",
            "",
            "- 直接输出完整正文，不要输出解释你将怎么做。",
            "- 不要保留占位符、待补充字样或模板痕迹。",
            "- 结尾补一个“结论与建议”小节。",
            "- 如果证据不足，明确写出不确定性来源，但仍要给出当前最稳妥的判断。",
        ]
    )


def ensure_role_catalog(run_dir):
    role_catalog_path = run_dir / "sbti-role-catalog.md"
    if not role_catalog_path.exists():
        role_catalog_path.write_text(ROLE_CATALOG_MD, encoding="utf-8")
    avatar_manifest_path = run_dir / "sbti-role-avatar-manifest.md"
    if ROLE_AVATAR_MANIFEST_SOURCE.exists():
        copy2(ROLE_AVATAR_MANIFEST_SOURCE, avatar_manifest_path)
    else:
        avatar_manifest_path.write_text(ROLE_AVATAR_MANIFEST_MD, encoding="utf-8")
    avatar_dir = run_dir / "role-avatars"
    if ROLE_AVATAR_SOURCE_DIR.exists():
        avatar_dir.mkdir(parents=True, exist_ok=True)
        for old_file in avatar_dir.iterdir():
            if old_file.is_file():
                old_file.unlink()
        for source_file in ROLE_AVATAR_SOURCE_DIR.iterdir():
            if source_file.is_file():
                copy2(source_file, avatar_dir / source_file.name)


def get_latest_export_dir(output_root, chat_name):
    matches = sorted(output_root.glob(f"{sanitize_name(chat_name)}-*"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not matches:
        raise RuntimeError(f"Could not locate an existing export directory for {chat_name}")
    return matches[0]


def write_template(chat_name, chat_type, run_dir):
    ensure_role_catalog(run_dir)
    metadata = read_metadata(run_dir / "metadata.json")
    transcript_path = run_dir / "all-messages.txt"
    lines = get_transcript_lines(transcript_path)
    speaker_stats = get_speaker_stats(lines)
    report_path = run_dir / "formal-report-template.md"
    report = build_group_template(chat_name, metadata, speaker_stats, transcript_path) if detect_group_chat(chat_type, speaker_stats) else build_personal_template(chat_name, metadata, speaker_stats, transcript_path)
    report_path.write_text(report, encoding="utf-8")
    return report_path


def write_draft(chat_name, chat_type, run_dir):
    ensure_role_catalog(run_dir)
    metadata = read_metadata(run_dir / "metadata.json")
    transcript_path = run_dir / "all-messages.txt"
    lines = get_transcript_lines(transcript_path)
    speaker_stats = get_speaker_stats(lines)
    draft_path = run_dir / "formal-report-draft.md"
    is_group = detect_group_chat(chat_type, speaker_stats)
    draft = build_group_draft(chat_name, metadata, speaker_stats, lines, transcript_path) if is_group else build_personal_draft(chat_name, metadata, speaker_stats, lines, transcript_path)
    draft_path.write_text(draft, encoding="utf-8")
    polish_prompt_path = run_dir / "formal-report-polish-prompt.md"
    polish_prompt = build_polish_prompt(chat_name, metadata, speaker_stats, transcript_path, draft_path, is_group)
    polish_prompt_path.write_text(polish_prompt, encoding="utf-8")
    prompt_path = run_dir / "sbti-analysis-prompt.md"
    if not prompt_path.exists():
        prompt_path.write_text(build_analysis_prompt(metadata.get("chat_id"), chat_name), encoding="utf-8")
    return draft_path


def build_parser():
    parser = argparse.ArgumentParser(description="Export Feishu chat history and generate SBTI-style reports.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("export", "template", "draft"):
        sub = subparsers.add_parser(command)
        sub.add_argument("--chat-id", required=True)
        sub.add_argument("--chat-name", required=True)
        sub.add_argument("--chat-type", choices=("auto", "personal", "group"), default="auto")
        sub.add_argument("--output-root", default=str(DEFAULT_OUTPUT_ROOT))
        sub.add_argument("--page-size", type=int, default=50)
        sub.add_argument("--start-time")
        sub.add_argument("--end-time")
        sub.add_argument("--start-date", help="Date in YYYY-MM-DD format. Expands to 00:00:00 on that day.")
        sub.add_argument("--end-date", help="Date in YYYY-MM-DD format. Expands to 23:59:59 on that day.")
        if command in ("template", "draft"):
            sub.add_argument("--skip-export", action="store_true")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    output_root = Path(args.output_root)
    output_root.mkdir(parents=True, exist_ok=True)
    start_time, end_time = normalize_time_range(args.start_time, args.end_time, args.start_date, args.end_date)

    if args.command == "export":
        result = export_feishu_chat(args.chat_id, args.chat_name, output_root, args.page_size, start_time, end_time)
        print("")
        print("Feishu export complete.")
        print(f"Output directory: {result['run_dir']}")
        print(f"Messages exported: {result['message_count']}")
        print(f"Merged text: {result['messages_path']}")
        print(f"Prompt file: {result['prompt_path']}")
        return 0

    run_dir = get_latest_export_dir(output_root, args.chat_name) if args.skip_export else export_feishu_chat(args.chat_id, args.chat_name, output_root, args.page_size, start_time, end_time)["run_dir"]

    if args.command == "template":
        report_path = write_template(args.chat_name, args.chat_type, run_dir)
        print("")
        print("Feishu report template complete.")
        print(f"Output directory: {run_dir}")
        print(f"Report template: {report_path}")
        return 0

    if args.command == "draft":
        write_template(args.chat_name, args.chat_type, run_dir)
        draft_path = write_draft(args.chat_name, args.chat_type, run_dir)
        print("")
        print("Feishu Chinese report draft complete.")
        print(f"Output directory: {run_dir}")
        print(f"Chinese report draft: {draft_path}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())

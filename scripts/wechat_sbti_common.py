import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from shutil import copy2, copytree, which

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
        return Path.home() / "wechat-sbti-exports"
    if os.name == "nt":
        return Path("D:/code_folder/exports/wechat-sbti")
    return Path.cwd() / "exports" / "wechat-sbti"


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


def ensure_utf8_env():
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    return env


def find_wechat_cli():
    candidates = [
        "wechat-cli",
        str(Path.home() / "AppData/Roaming/Python/Python314/Scripts/wechat-cli.exe"),
        str(Path.home() / ".local/bin/wechat-cli"),
        "/opt/homebrew/bin/wechat-cli",
        "/usr/local/bin/wechat-cli",
    ]
    for candidate in candidates:
        if os.path.basename(candidate) == candidate:
            resolved = which(candidate)
            if resolved:
                return resolved
        elif Path(candidate).exists():
            return candidate
    return "wechat-cli"


def run_wechat_cli(args, check=True, allow_nonzero=False):
    completed = subprocess.run(
        [find_wechat_cli(), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        env=ensure_utf8_env(),
    )
    if check and completed.returncode != 0 and not allow_nonzero:
        raise RuntimeError(f"wechat-cli failed: {' '.join(args)}\n{completed.stderr.strip()}")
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


def get_history_page(chat_name, limit, offset, start_time, end_time, include_media_paths):
    args = ["history", chat_name, "--limit", str(limit), "--offset", str(offset), "--format", "json"]
    if start_time:
        args.extend(["--start-time", start_time])
    if end_time:
        args.extend(["--end-time", end_time])
    if include_media_paths:
        args.append("--media")
    return json.loads(run_wechat_cli(args).stdout)


def build_analysis_prompt(chat_name):
    return "\n".join(
        [
            "# SBTI Analysis Prompt",
            "",
            "Use the attached chat transcript file `all-messages.txt` to analyze the people in the conversation.",
            "",
            "- Person A: me",
            f"- Person B: {chat_name}",
            "",
            "Requirements:",
            "",
            "1. Infer each person's likely SBTI role as a chat-based behavioral inference, not a formal assessment.",
            "2. Use the fixed role library in `sbti-role-catalog.md` as the only allowed SBTI role source.",
            "3. Before assigning a role, define the SBTI dimensions or rubric used in this report.",
            "4. Keep the rubric grounded in observable chat behavior rather than abstract theory.",
            "5. For each person, summarize role style, communication style, decision style, pressure response, and relationship stance.",
            "6. Cite concrete wording, repeated behaviors, and interaction patterns as evidence.",
            "7. Give one main SBTI role and two backup roles for each person, all chosen from the 27 fixed roles.",
            "8. For each final role, print group / Chinese role name / code together.",
            "9. When writing a final report, insert the matching avatar image from `role-avatars/` near the main role heading.",
            "10. Analyze the interaction pattern between the people, including complementarity and conflict risk.",
            "11. End with a confidence note about uncertainty and sample bias.",
        ]
    )


def export_chat(chat_name, output_root, page_size, start_time, end_time, include_media_paths):
    run_dir = output_root / f"{sanitize_name(chat_name)}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    run_dir.mkdir(parents=True, exist_ok=True)

    all_messages = []
    page_index = 0
    offset = 0

    while True:
        page = get_history_page(chat_name, page_size, offset, start_time, end_time, include_media_paths)
        page_path = run_dir / f"history-page-{page_index:04d}.json"
        page_path.write_text(json.dumps(page, ensure_ascii=False, indent=2), encoding="utf-8")
        messages = page.get("messages", [])
        all_messages.extend(str(message) for message in messages)
        print(f"Fetched page {page_index} with {len(messages)} messages")
        if len(messages) < page_size:
            break
        page_index += 1
        offset += page_size

    messages_path = run_dir / "all-messages.txt"
    messages_path.write_text("\n".join(all_messages), encoding="utf-8")

    metadata = {
        "framework": "SBTI",
        "source": "wechat",
        "exported_at": datetime.now().isoformat(timespec="seconds"),
        "chat_name": chat_name,
        "output_dir": str(run_dir),
        "page_size": page_size,
        "message_count": len(all_messages),
        "start_time": start_time,
        "end_time": end_time,
        "include_media_paths": include_media_paths,
    }
    metadata_path = run_dir / "metadata.json"
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    role_catalog_path = run_dir / "sbti-role-catalog.md"
    role_catalog_path.write_text(ROLE_CATALOG_MD, encoding="utf-8")

    prompt_path = run_dir / "sbti-analysis-prompt.md"
    prompt_path.write_text(build_analysis_prompt(chat_name), encoding="utf-8")

    return {
        "run_dir": run_dir,
        "messages_path": messages_path,
        "metadata_path": metadata_path,
        "prompt_path": prompt_path,
        "message_count": len(all_messages),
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


def detect_group_chat(chat_name, speaker_stats):
    if "群" in chat_name:
        return True
    if len(speaker_stats) > 2:
        return True
    try:
        completed = run_wechat_cli(["members", chat_name], check=False, allow_nonzero=True)
        return completed.returncode == 0 and bool(completed.stdout.strip())
    except Exception:
        return False


def get_time_range_text(metadata):
    if metadata.get("start_time") or metadata.get("end_time"):
        return f"{metadata.get('start_time') or ''} ~ {metadata.get('end_time') or ''}".strip()
    return "全量导出"


def build_personal_template(chat_name, metadata, speaker_stats, transcript_path):
    speaker_lines = [f"- {name}: {count} messages" for name, count in speaker_stats]
    return "\n".join(
        [
            "# Formal SBTI and Relationship Report",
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
            "# Formal Group Workflow and SBTI Report",
            "",
            "Write the final prose in Chinese.",
            "",
            "## Scope",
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
    if len(speaker_stats) > 1 and speaker_stats[0][0] == "me":
        sample_speaker = speaker_stats[1][0]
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
            "本报告基于以下聊天导出文件进行分析：",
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
            "从这份聊天记录看，双方互动并不是完全对称的，而是存在比较稳定的角色分化。",
            "- 一方更像推动者、定节奏者或问题定义者。",
            "- 另一方更像承接者、回应者或关系稳定器。",
            "- 双方在压力下的表达方式和决策方式可能明显不同。",
            "",
            "## 三、SBTI 评价框架",
            "",
            "- 先定义本报告使用的 SBTI 维度或判断规则。",
            "- 维度说明应尽量使用行为语言，而不是抽象理论术语。",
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
            "",
            "## 七、定稿待补项",
            "",
            "- 补充最可能 SBTI 角色与两个备选角色。",
            "- 补充 2 到 4 条代表性证据。",
            "- 补充双方的互补点、冲突点和关系建议。",
            "",
            "## 八、最终结论",
            "",
            "这份初稿已经生成了中文正式报告的基本结构、样本信息和论证入口，下一步只需要结合原始聊天记录补足证据与 SBTI 判断即可。",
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
            "本报告基于以下群聊导出文件进行分析：",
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
            "这个群更像一个围绕核心任务运转的小型协作群，而不是平均分布式讨论群。",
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
            "## 六、团队优势",
            "",
            "- 目标集中度可能较高。",
            "- 角色分层很可能已经自然形成。",
            "- 只要中间层承接稳定，推进效率通常不会低。",
            "",
            "## 七、团队风险",
            "",
            "- 过度依赖少数核心发言者。",
            "- 承接层较强，但不一定天然承担顶层设计。",
            "- 执行层如果缺少 owner，容易出现等指令现象。",
            "",
            "## 八、定稿待补项",
            "",
            "- 为每位成员补充主角色与两个备选角色。",
            "- 为每位成员明确写出分组 / 中文名 / 代号。",
            "- 为每位成员补充 2 到 4 条代表性证据。",
            "- 补充群内隐性层级、分工与瓶颈判断。",
        ]
    )


def build_polish_prompt(chat_name, metadata, speaker_stats, transcript_path, draft_path, is_group):
    speaker_lines = [f"- {name}: {count} 条" for name, count in speaker_stats[:10]]
    report_kind = "群组工作模式与成员 SBTI 正式报告" if is_group else "人物关系与 SBTI 正式报告"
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
        if avatar_dir.exists():
            for old_file in avatar_dir.iterdir():
                if old_file.is_file():
                    old_file.unlink()
        else:
            avatar_dir.mkdir(parents=True, exist_ok=True)
        for source_file in ROLE_AVATAR_SOURCE_DIR.iterdir():
            if source_file.is_file():
                copy2(source_file, avatar_dir / source_file.name)


def get_latest_export_dir(output_root, chat_name):
    matches = sorted(output_root.glob(f"{sanitize_name(chat_name)}-*"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not matches:
        raise RuntimeError(f"Could not locate an existing export directory for {chat_name}")
    return matches[0]


def write_template(chat_name, run_dir):
    ensure_role_catalog(run_dir)
    metadata = read_metadata(run_dir / "metadata.json")
    transcript_path = run_dir / "all-messages.txt"
    lines = get_transcript_lines(transcript_path)
    speaker_stats = get_speaker_stats(lines)
    report_path = run_dir / "formal-report-template.md"
    report = build_group_template(chat_name, metadata, speaker_stats, transcript_path) if detect_group_chat(chat_name, speaker_stats) else build_personal_template(chat_name, metadata, speaker_stats, transcript_path)
    report_path.write_text(report, encoding="utf-8")
    return report_path


def write_draft(chat_name, run_dir):
    ensure_role_catalog(run_dir)
    metadata = read_metadata(run_dir / "metadata.json")
    transcript_path = run_dir / "all-messages.txt"
    lines = get_transcript_lines(transcript_path)
    speaker_stats = get_speaker_stats(lines)
    draft_path = run_dir / "formal-report-draft.md"
    is_group = detect_group_chat(chat_name, speaker_stats)
    draft = build_group_draft(chat_name, metadata, speaker_stats, lines, transcript_path) if is_group else build_personal_draft(chat_name, metadata, speaker_stats, lines, transcript_path)
    draft_path.write_text(draft, encoding="utf-8")
    polish_prompt_path = run_dir / "formal-report-polish-prompt.md"
    polish_prompt = build_polish_prompt(chat_name, metadata, speaker_stats, transcript_path, draft_path, is_group)
    polish_prompt_path.write_text(polish_prompt, encoding="utf-8")
    prompt_path = run_dir / "sbti-analysis-prompt.md"
    if not prompt_path.exists():
        prompt_path.write_text(build_analysis_prompt(chat_name), encoding="utf-8")
    return draft_path


def build_parser():
    parser = argparse.ArgumentParser(description="Export WeChat chat history and generate SBTI-style reports.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("export", "template", "draft"):
        subparser = subparsers.add_parser(command)
        subparser.add_argument("--chat-name", required=True)
        subparser.add_argument("--output-root", default=str(DEFAULT_OUTPUT_ROOT))
        subparser.add_argument("--page-size", type=int, default=200)
        subparser.add_argument("--start-time")
        subparser.add_argument("--end-time")
        subparser.add_argument("--start-date", help="Date in YYYY-MM-DD format. Expands to 00:00:00 on that day.")
        subparser.add_argument("--end-date", help="Date in YYYY-MM-DD format. Expands to 23:59:59 on that day.")
        subparser.add_argument("--include-media-paths", action="store_true")
        if command in ("template", "draft"):
            subparser.add_argument("--skip-export", action="store_true")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    output_root = Path(args.output_root)
    output_root.mkdir(parents=True, exist_ok=True)
    start_time, end_time = normalize_time_range(args.start_time, args.end_time, args.start_date, args.end_date)

    if args.command == "export":
        result = export_chat(args.chat_name, output_root, args.page_size, start_time, end_time, args.include_media_paths)
        print("")
        print("Workflow complete.")
        print(f"Output directory: {result['run_dir']}")
        print(f"Messages exported: {result['message_count']}")
        print(f"Merged text: {result['messages_path']}")
        print(f"Prompt file: {result['prompt_path']}")
        return 0

    run_dir = get_latest_export_dir(output_root, args.chat_name) if args.skip_export else export_chat(args.chat_name, output_root, args.page_size, start_time, end_time, args.include_media_paths)["run_dir"]

    if args.command == "template":
        report_path = write_template(args.chat_name, run_dir)
        print("")
        print("Report template complete.")
        print(f"Output directory: {run_dir}")
        print(f"Report template: {report_path}")
        return 0

    if args.command == "draft":
        write_template(args.chat_name, run_dir)
        draft_path = write_draft(args.chat_name, run_dir)
        print("")
        print("Chinese report draft complete.")
        print(f"Output directory: {run_dir}")
        print(f"Chinese report draft: {draft_path}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())

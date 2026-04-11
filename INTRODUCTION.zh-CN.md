# WeChat SBTI Analyzer for OpenClaw 项目介绍

`chatmessage-sbti-analyzer-openclaw-repo` 是一个面向 OpenClaw 的本地工作流仓库，用来把聊天记录导出、整理，并进一步生成中文 SBTI 风格的人格分析、关系分析与团队协作报告。

适合的场景包括：

- 分析某一个人的 SBTI 倾向
- 分析两个人之间的协作和互动模式
- 分析小团队的工作结构、角色分层与协作风险

使用原则：

- 把 SBTI 当作行为推断，而不是人格诊断
- 在下结论之前先说明本次报告采用的 SBTI 评价框架
- 群聊优先分析工作模式，再分析成员的 SBTI 倾向

主要输出文件：

- `all-messages.txt`
- `metadata.json`
- `sbti-analysis-prompt.md`
- `formal-report-template.md`
- `formal-report-draft.md`

这是一个把“聊天导出 + SBTI 风格分析 + 中文正式报告生成”打包成可复用 OpenClaw 工作流的仓库。

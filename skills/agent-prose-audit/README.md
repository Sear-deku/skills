# Agent Prose Audit（智能体非结构化文本审计与盲法消融）

本技能整理并工程化自 **Lauren Tan**（`@poteto`，中文社区称「土豆姐」，前 React Compiler 核心成员、现 Grok Bot 工程师）于 2026 年 12 月在 X 上发布的爆火实践：将仓库中面向智能体的非结构化文本（`AGENTS.md`、`CLAUDE.md`、skills、Cursor 规则、架构与规格 Markdown）先尽可能替换为**可执行代码、类型、lint 与测试**，再对剩余文本通过 **3×3 盲法消融实验** 实证检验其是否真的值得占用上下文窗口。

---

## 原文出处

- **核心观点主推文**（2026-12-04 北京时间 · 114 万浏览）：
  https://x.com/poteto/status/2128593148456898836
- **完整 4 步审计 Prompt 回复**（2026-12-04 北京时间 · 322 万浏览 / 6 万+ 收藏）：
  https://x.com/poteto/status/2128595523787431957
- **作者方法论合集页**：
  https://poteto.fyi/en/

---

## 目录结构

```text
skills/agent-prose-audit/
├── SKILL.md                          # Agent 主指令：4 阶段审计、强制执行与消融清理流
├── README.md                         # 本说明文档（中文）
├── references/
│   └── ablation-protocol.md          # 预先登记、Rubric、3×3 运行、泄露审计、盲评与评分卡模板
└── scripts/
    ├── inventory_prose.py            # 零依赖 Python 脚本：扫描全仓面向智能体文本及精确字节数
    └── blind_diff.py                 # 零依赖 Python 脚本：剥离分支/SHA/条件标签并生成匿名盲评样本
```

---

## 核心四阶段流程

1. **阶段 1 · 全量盘点与三分类**：列出每份文档、规则与技能文件及其精确字节大小，将每条陈述归类为：
   - **重复代码或类型** → 直接删除
   - **可通过机制强制执行** → 转化为 linter、编译器检查、带类型的 API 或测试，然后删除文字
   - **无法再简化的判断性内容** → 暂列候选保留（须极简并通过阶段 3 实证）
2. **阶段 2 · 先强制执行，再精简文本**：先将可机械执行的规则移入 CI / lint / 测试并验证生效，再删除失效文字，将根目录指令压缩到仅保留自动化检查无法捕捉的内容。
3. **阶段 3 · 盲法消融评估（3×3 隔离实验）**：
   - 选 1–2 个真实代表性任务，制定客观 Rubric 并加入压力测试。
   - **运行前预先登记精简规则**（如：除非较大文本集的中位数得分至少比较小文本集高出 +2 分，否则丢弃较大文本集）。
   - 在仅待测文本不同的干净提交上，对 **A（完整指令/技能）**、**B（仅领域指令）**、**C（仅最简根指令，0 技能/额外文档）** 各运行 3 次全新隔离复现。
   - 审计对话记录排查信息泄露，核实哪些文件实际被打开、哪些只留在系统提示词中。
   - 仅对**盲化后的 diff 与构建产物**（剥离分支名、SHA 与备注），由独立评判模型 + 自动化探测测试评分。
4. **阶段 4 · 评分卡报告、严格清理与失败棘轮**：输出评分卡、零访问文件清单与帮倒忙/起帮助证据，删除未通过预登记规则的全部内容；**把反复出现的失败模式转化为测试或 lint 规则，而不是新增自然语言文字**。

---

## 使用方式

### 1. 作为 Agent Skill 调用

```bash
npx skills add Sear-deku/skills --skill agent-prose-audit
```

### 2. 直接运行配套工具脚本

```bash
# 阶段 1：扫描目标仓库所有面向智能体的非结构化文本及字节大小
python scripts/inventory_prose.py <repo-root> --format markdown

# 阶段 3：盲化 3×3 实验产物（生成 samples/ 与独立的 sealed-key.json）
python scripts/blind_diff.py --input-dir <runs-dir> --output-dir <blinded-dir> --seed 42
```

---

## 附：原版英文 Prompt（`@poteto`）

```text
Audit all unstructured agent-facing text in this repo (AGENTS.md, skills, cursor rules, architecture/spec markdown docs) and replace as much of it as possible with executable code, types, lints, and tests. Then prove empirically what text actually earns its context window.

1. Inventory: list every doc, rule, and skill file, its byte size, and classify each claim into:
   - Restates code or types (delete)
   - Mechanically enforceable (convert into a linter, compiler check, typed API, or test, then delete the prose)
   - Irreducible judgment call (candidate to keep, only if concise)

2. Prune and enforce: move enforceable rules into CI/lints/tests first, delete the dead prose, and shrink root instructions to only what automated checks cannot catch.

3. Run a blinded ablation eval before keeping any remaining instructions/skills:
   - Pick 1 to 2 representative real tasks from this repo with an objective rubric and stress tests.
   - Pre-register a prune rule before running (for example: drop the larger text set unless its median beats the smaller set by at least 2 points).
   - Run 3 fresh isolated replicates per condition on clean commits that differ ONLY in the text under test:
     - A: full current instructions/skills
     - B: domain-only instructions
     - C: minimal root instructions only (0 skills/extra docs)
   - Audit transcripts for leaks (verify which files were actually opened vs just sitting in the system prompt).
   - Grade blinded diffs + built artifacts only (strip branch names, SHAs, and notes) using a separate judge model + automated probe tests.

4. Report the scorecard, which docs/skills were never opened, where extra text hurt or helped, and delete everything that fails the pre-registered prune rule. Turn any recurring failure modes into tests or lints, not new prose.
```

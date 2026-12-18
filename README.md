# Agent Skills

公开收集、整理具有**实用价值**与**学习价值**的 Agent 使用技巧与工程工作流，按主题分门别类打包为标准 Skill，方便在任意项目中随时调用与复用。

---

## 技能分类索引

### 提示词与上下文治理（Prompting & Context Governance）

| Skill | 说明 | 入口 |
| :--- | :--- | :--- |
| `agent-prose-audit` | 审计仓库中面向智能体的非结构化文本（`AGENTS.md`、skills、Cursor 规则、架构/规格文档），先将可强制执行规则转化为代码/类型/lint/测试，再通过 3×3 盲法消融实验实证清理低价值上下文文本。 | [SKILL.md](./skills/agent-prose-audit/SKILL.md) · [中文说明](./skills/agent-prose-audit/README.md) |
| `gpt-6-3-prompting` | 通读整理自 OpenAI GPT-6.3 Astra 官方指南的提示词优化技能，涵盖单变量减法审计、官方 5 大 Codex 行为调优模板、Skills/`AGENTS.md` 重构、24h 持久推理与原生音视频提示词策略，附反模式与 API 迁移自动检测脚本。 | [SKILL.md](./skills/gpt-6-3-prompting/SKILL.md) · [中文说明](./skills/gpt-6-3-prompting/README.md) |

### 前端与界面设计（UI & Frontend Design）

| Skill | 说明 | 入口 |
| :--- | :--- | :--- |
| `ui-type-color` | 提炼自 Default Studio 创始人 Isaac Karimov 的 40 个设计知识点（字体排版 25 条 + 色彩体系与交互工程化 15 条）与 16 组 AI 设计提示词，附 WCAG 对比度、色阶生成与 CSS 规范自动扫描脚本。 | [SKILL.md](./skills/ui-type-color/SKILL.md) · [中文说明](./skills/ui-type-color/README.md) |

### 学习与辅导（Learning & Tutoring）

| Skill | 说明 | 入口 |
| :--- | :--- | :--- |
| `socratic-tutor` | 收录自 Jane Street 开源（MIT）的苏格拉底式私人导师技能：先摸底测验、构建 0–5 级 ASCII 技能图谱、一次一问追问推理、穿插间隔复习与综合考核，已补充中文触发词与快捷命令支持。 | [SKILL.md](./skills/socratic-tutor/SKILL.md) · [中文说明](./skills/socratic-tutor/README.md) |
| `zpd-daily-reading` | 灵感源自万维钢访谈与数字生命卡兹克分享的维果茨基「最近发展区（ZPD）」每日认知拓展技能：主动跨学科串联研究故事、搭建认知脚手架、以反问促内化，并支持 L1–L5 动态调难与跨会话续读状态块。 | [SKILL.md](./skills/zpd-daily-reading/SKILL.md) · [中文说明](./skills/zpd-daily-reading/README.md) |

> 后续新增技能将按主题持续归类（如：提示词与上下文治理、前端与界面设计、学习与辅导、开发与重构、测试与验证、调试与排障、研究与架构分析、工作流编排等）。

---

## 随时调用方式

### 方式 1：使用 Skills CLI 安装

```bash
npx skills add Sear-deku/skills
```

或按名称安装单个技能：

```bash
npx skills add Sear-deku/skills --skill agent-prose-audit
```

### 方式 2：直接引入到项目或全局目录

将 `skills/<skill-name>/` 复制或软链接到对应 Agent 的技能发现目录即可按需触发：

- **项目级**：`.agents/skills/<skill-name>/` 或 `.claude/skills/<skill-name>/`
- **全局级**：`~/.agents/skills/<skill-name>/`、`~/.claude/skills/<skill-name>/` 或 `~/.gemini/config/skills/<skill-name>/`

---

## 仓库打包约定

为兼容主流 Agent 工具的单层自动发现机制（`skills/*/SKILL.md`），物理目录统一保持扁平，分类关系由本 README 索引维护：

```text
skills/
└── <skill-name>/
    ├── SKILL.md          # 必需：frontmatter（name/description）+ 精炼执行步骤
    ├── scripts/          # 可选：确定性自动化脚本（零额外依赖优先）
    ├── references/       # 可选：按需读取的详细协议、模板与检查清单
    └── examples/         # 可选：最小参考示例
```

- **高信噪比**：`SKILL.md` 保持简洁可执行，长模板与参考文档下沉到 `references/` 实现渐进披露。
- **可机械化的尽量脚本化**：重复操作放入 `scripts/`，减少提示词歧义与上下文消耗。

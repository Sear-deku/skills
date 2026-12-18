# GPT-6 Astra 时代的 Skills 与 AGENTS.md 重构指南

来源：[Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)。

---

## 一、重构 Skills 的 4 条官方准则

### 1. 技能 `description` 越短越精准越好
- 每个 Skill 的 `name` 与 `description` 都会常驻上下文；仓库 Skill 增多后，Codex 等工具会**截断过长的描述**，导致模型看不全触发条件、选错技能。
- 避免彼此冲突或过度扩张的触发词，防止无关任务误加载冗余技能。

| 对比 | 示例 | 问题 / 优势 |
| :--- | :--- | :--- |
| **Bad** | `Create and validate Postgres schema migrations. Use when working with databases, queries, models, or persistence.` | 触及任何数据库查询或模型代码都会误触发迁移技能。 |
| **Good** | `Create and validate Postgres schema migrations. Use when adding or changing a migration, or reviewing its rollout.` | 精准锚定“新增/修改迁移或审查发布”场景，简短不截断。 |

### 2. 渐进披露：把根 `SKILL.md` 做成“最小路由器”
- 加载整个 Skill 会消耗上下文并加速触发 Compaction，同时引入当前步骤不需要的噪声指令。
- 对多分支工作流，让根 `SKILL.md` 只承担**简短路由与决策入口**，指向按需读取的 `references/` 与 `scripts/`。

### 3. 告别僵化的“旅游行程单式剧本”
- 旧模型需要手把手拆解每一个微小步骤；GPT-6 Astra 对隐含语境和歧义理解大幅增强，过度死板的剧本反而会束缚其发挥、拉低质量。
- 保留**目标、硬约束、不可违背的领域约定与验证方式**，把中间推理和实现路径交还给模型。

### 4. 兼顾多模型协作仓库
- 仓库内的 Skills 会被不同协作者的不同模型使用；对较弱或偏执行型模型（如 Sol / Luna）有效的细碎提示，可能对 GPT-6 Astra 构成过度约束。
- 评估面向哪类主力模型维护仓库指令，避免用最低配模型的补丁拖累旗舰模型。

---

## 二、重构 `AGENTS.md` 的 4 个关键动作

因为 `AGENTS.md` 在每次进入仓库工作时都会自动加载，必须随模型升级定期“大扫除”：

### 1. 取消“每次编辑前必读全家桶文档”
GPT-6 Astra 能自主判断该读什么文件；修复一个拼写错误没必要先强迫它读完整个架构文档。

| 对比 | 示例 |
| :--- | :--- |
| **Bad** | `Before every edit, read architecture.md, database.md, and deployment.md.` |
| **Good** | `Use architecture.md for service boundaries, database.md for schema changes, and deployment.md when preparing a deployment.` |

> 同时务必确保被指向的文档本身是最新有效的。

### 2. 删除过时的“记得跑测试 / 检查自己工作”提示
- GPT-6 Astra 默认就会自主运行测试并核查结果。
- 继续在 `AGENTS.md` 中反复催促“每次改完都要跑完整测试并反复检查”，反而容易诱发**多余的重复测试循环**。

### 3. 改用 `AGENTS.md` 授予明确的安全流权限
与其写一堆禁止项，不如清晰告知哪些本地流程是**无害且可自主闭环**的：
```text
The local tests use disposable fixtures and have no production access. Run them, fix failures caused by the requested change, and rerun affected tests without asking for approval at each step.
```

### 4. 用 GPT-6 Astra 自己审计历史规则
不必全靠人工逐行排查：可以直接把本指南的核心检查点交给 GPT-6 Astra，让它逐条审查现有 `AGENTS.md` 与 `skills/`，输出【保留 / 改为条件指向 / 精简合并 / 删除】清单后再结合 Eval 确认。

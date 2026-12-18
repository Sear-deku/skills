# GPT-6.3 Astra Prompt Optimization（官方提示词优化指南）

本技能通读并系统整理自 **OpenAI GPT-6.3 Astra 官方使用与开发文档**，聚焦**提示词优化、行为调优、`AGENTS.md` / `SKILL.md` 重构、持久推理（Persistent Reasoning）与原生音视频提示策略**，打包为符合 GPT-6 Astra 渐进披露（Progressive Disclosure）理念的标准 Skill，并配套零依赖自动扫描脚本。

---

## 官方原文出处

1. **Using GPT-6.3（官方主使用与迁移/提示词指南）**
   - https://developers.openai.com/api/docs/guides/latest-model
2. **Rethinking skills and prompts for GPT-6 Astra（OpenAI 官方博客：Skills、AGENTS.md、边界与持久性重构）**
   - https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra
3. **GPT-6.3 Astra Model Overview（模型能力、上下文、工具与参数规格）**
   - https://developers.openai.com/api/docs/models/gpt-6.3-astra
4. **Persistent reasoning（24 小时持久推理、自检约束与中途纠偏）**
   - https://developers.openai.com/api/docs/guides/persistent-reasoning
5. **Audio understanding（原生音频理解、切片时间戳与 Prompt Caching）**
   - https://developers.openai.com/api/docs/guides/audio-understanding
6. **Video understanding（`video_read` 智能体抽帧检索与旁白定位）**
   - https://developers.openai.com/api/docs/guides/tools-video-understanding
7. **GPT-6.3 Astra in ChatGPT, Codex, and the API（发布概览）**
   - https://learn.chatgpt.com/docs/whats-new/gpt-63-astra

---

## 目录结构

```text
skills/gpt-6-3-prompting/
├── SKILL.md                                   # 最小路由式主指令：做减法审计流与按需指针
├── README.md                                  # 本说明文档（中文）
├── references/
│   ├── codex-prompt-patterns.md               # 官方 5 大行为调优片段 + 边界/完成度校准模板
│   ├── skills-and-agents-md.md                # Skills 与 AGENTS.md 的 GPT-6 Astra 重构对照指南
│   └── persistent-and-multimodal.md           # 推理档位 vs 24h 持久推理、Mid-turn Steering 与音视频提示策略
└── scripts/
    └── check_gpt63_prompts.py                 # 零依赖 Python 脚本：检测提示词/SKILL/AGENTS/API 迁移反模式
```

---

## 核心提示词优化方向速览

1. **先做减法，再做单变量 Eval**：从现有提示词出发，逐条剥离宽泛的排版、代码风格、前端模板与废话式收尾规则；仅保留应用强依赖的契约、安全边界与输出格式，并用生产同档位 `reasoning.effort` 跑对照评估。
2. **用官方 Codex 片段做外科手术式行为调优**：仅针对实际暴露的问题按需加入——独立判断（防盲从）、自主绕障闭环、60 秒节奏进度播报、受众隔离对外写作、代码驱动动画的物理连续性自检。
3. **重塑 `AGENTS.md` 与 `SKILL.md`**：
   - Skill `description` 尽量简短精准，防止技能增多后被截断及跨领域误触发。
   - 主文档做最小路由器（Progressive Disclosure），放弃僵化的流水线剧本。
   - `AGENTS.md` 把“每次编辑前必读 N 份文档”改为**按场景条件指向**；删掉多余的“记得跑测试”，改为**显式授权安全本地测试闭环**。
4. **松绑旧边界、显式定义“彻底完成”**：GPT-6.3 Astra 对齐度高但更克制，沿用旧模型的强拦截措辞或“首版先停下审查”会导致过早停工；需要端到端推进时，提前写清验收与自检闭环。
5. **用好新能力对应的提示词技巧**：
   - 持久推理（`deadline: "24h"` + `clock`）：适合可自评进展的长任务，提示词应附带逐项约束验证要求，且不得同时设 `reasoning.effort`。
   - 原生音频：直问语调/打断/背景声；长通话切 15 分钟片段，要求相对时间戳 + 原话，并用 Prompt Caching 复用音频前缀。
   - 原生视频（`video_read`）：引导模型先听旁白定位时间窗，再高帧率局部检视画面，节省 Token 并提升精度。

---

## 使用方式

### 1. 作为 Agent Skill 调用

```bash
npx skills add Sear-deku/skills --skill gpt-6-3-prompting
```

### 2. 扫描现有提示词、AGENTS.md、Skills 或 API 配置

```bash
python scripts/check_gpt63_prompts.py <path-to-file-or-repo>
```

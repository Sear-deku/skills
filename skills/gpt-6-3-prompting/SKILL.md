---
name: gpt-6-3-prompting
description: >-
  按 OpenAI GPT-6.3 Astra 官方指南优化系统提示词、任务 Prompt、AGENTS.md、Skills 及多模态/持久推理配置。
  Use when writing, auditing, or migrating prompts, AGENTS.md, skills, or Responses API configs for gpt-6.3-astra.
---

# GPT-6.3 Astra Prompt Optimization（官方提示词优化指南）

> 核心范式转变：对更强、对齐度更高的 **GPT-6.3 Astra**，提示词优化的首要动作不是“加补丁”，而是**做减法、校准边界、明确完成定义，并用生产档位 Eval 验证每一步改动**。

---

## 按需路由（Progressive Disclosure）

根据当前任务仅读取对应参考文档，避免一次性加载无关上下文：

| 任务场景 | 查阅文档 |
| :--- | :--- |
| 调优独立判断、自主闭环、进度播报、对外写作、代码动画，或修复过度保守/过早停工 | [references/codex-prompt-patterns.md](./references/codex-prompt-patterns.md) |
| 重构仓库 `AGENTS.md` 或 `SKILL.md`（描述截断、误触发、强制全量读文档、授权安全流） | [references/skills-and-agents-md.md](./references/skills-and-agents-md.md) |
| 配置固定推理档位 vs 24h 持久推理（Persistent Mode）、中途纠偏，或编写原生音频/视频提示词 | [references/persistent-and-multimodal.md](./references/persistent-and-multimodal.md) |

---

## 标准优化工作流

### 1. 从现有提示词做“单变量减法”
1. **不要直接推倒重写**：保留现有提示词作为基线。
2. **逐条删减宽泛约束**：每次只移除一类宽泛的格式、代码风格或前端美化指令（例如删除“每次结尾都必须附总结与下一步”）。
3. **保留硬契约**：只留下应用强依赖的架构约定、安全边界、明确设计要求与下游解析所需的输出格式。
4. **同配置 Eval 对照**：在与生产一致的 `reasoning.effort` 档位下，用同一组代表性任务对照每次增删效果。

### 2. 校准边界与“完成定义”（防过早停工）
- **松绑过时的强拦截词**：旧模型需要严厉的“做任何事前先请示”，但 GPT-6.3 Astra 对齐度更高，强硬措辞会让它在安全范围内也频繁停下等待批准。
- **在 `AGENTS.md` 显式授权安全闭环**：对无生产影响的可复现操作（如本地 fixture 测试），明确允许“运行 → 修复因本次改动引发的失败 → 重跑受影响测试，无需逐步请示”。
- **把“做到彻底完成”写进请求**：Astra 可能在首版实现后主动停下求审查；需要端到端交付时，显式定义验收标准（运行、检查结果、修复失败项）及探索边界，移除不必要的“首版即停”门槛。

### 3. 精准调优五类高频行为
仅当 Eval 暴露具体行为偏差时，从 [codex-prompt-patterns.md](./references/codex-prompt-patterns.md) 引入对应官方 Codex 片段，而非堆砌通用模板：
- **独立判断**：面对用户质疑先按证据评估，对则坚持、存疑则核查、错则指出具体错误并修正。
- **自主绕障**：遇到非用户硬要求/策略/真实技术依赖导致的阻碍，在任务范围内主动换路继续；部分受阻时先完成其余部分并说明原因；禁止未经确认擅自替换交付目标。
- **进度播报**：明确节奏（如约每 60 秒在自然阶段节点简报）与内容（先报计划、及时报关键发现与转向），等待且无变化时跳过例行播报。
- **对外写作**：声明受众与目的，区分“辅助写作的内部上下文”与“可对外发送的内容”，剥离内部排障与讨论。
- **代码驱动动画**：描述“如何运动”而非死锁工具，把 WebGL/Blender 作为示例，要求跨帧检查物理连续性（如脚部落地稳固）并避免静态生图扁平变形。

### 4. 选对推理模式与原生多模态提示策略
- **推理档位 vs 持久推理**：明确目标/单轮深度分析用固定 `reasoning.effort`（`low`/`medium`/`high`/`xhigh`/`max`）；需要跨多轮自主试错与自检的复杂长任务，用 `Persistent Mode`（`deadline: "24h"` + `clock` 工具，且**省略** `reasoning.effort`），并在提示词中提供**可自检的约束清单**。
- **原生音视频**：直接基于音调、打断、背景声或画面动作提问，无需先转文字；长音频分 15 分钟切片并要求**相对切片时间戳 + 原话引用**（再利用 Prompt Caching 复用音频前缀）；长视频引导模型**先听旁白锁定时间段，再按需高帧率抽帧**。

### 5. 运行自动化扫描与迁移核查
在提交优化后的提示词、`AGENTS.md`、`SKILL.md` 或 `gpt-6.3-astra` API 配置前，运行检查脚本排查常见反模式与废弃参数：

```bash
python ./scripts/check_gpt63_prompts.py <file-or-dir>
```

---

## 迁移与配置速查（GPT-6.2 → GPT-6.3）

- 模型 ID 切换为 `gpt-6.3-astra`（优先使用 **Responses API**，而非旧版 Chat Completions）。
- **移除** `reasoning.mode: "pro"`（GPT-6.3 不支持 Pro mode，默认 standard）。
- **替换** `service_tier: "ultrafast"` 为 `"fast"` 或省略（Agents API 需在更换模型的同一请求中同步更新 `service_tier`）。
- 启用持久推理时**不可同时设置** `reasoning.effort`。

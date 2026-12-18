# GPT-6.3 Astra 行为调优官方模板（Codex Excerpts + 边界与持久性）

来源：[Using GPT-6.3](https://developers.openai.com/api/docs/guides/latest-model) & [Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)。

> 原则：不要把以下模板全部无脑塞进系统提示词；先用基线跑 Eval，**仅针对暴露出的具体行为问题按需引入对应片段**。

---

## 1. 独立判断（Independent judgment）

**适用问题**：用户提出质疑或新想法时，模型盲目顺从、轻易推翻正确结论，或固执己见不愿核查新证据。

**官方 Codex 提示词原版**：
```text
When the user challenges your work, evaluate the feedback on its merits. If your reasoning still holds, defend it. If you’re unsure, investigate further. If you were wrong, acknowledge the specific mistake and correct it.
```

**中文可用等价写法**：
```text
当用户质疑你的方案或结果时，基于证据客观评估反馈：若你的推理依然成立，清晰说明理由并坚持；若存疑，先进一步调查验证；若确实有误，明确承认具体错误并直接修正。
```

---

## 2. 自主闭环与绕障（Task completion）

**适用问题**：无人值守或长链路任务中，模型一遇到局部阻碍就停工，或未经确认擅自用替代方案交差。

**官方建议**：
- 事前明确**结果验证方式**，并给模型尝试不同路线的空间。
- 要求在**替换交付结果前**先与用户确认。
- 若阻塞只影响部分任务，要求先完成未受阻部分，并说明未完成项及原因。

**官方 Codex 提示词原版**：
```text
If your chosen approach creates an obstacle causing you to stop or pause work, change your approach within the task scope and continue unless the user's instructions, an applicable policy, or a genuine technical dependency independently requires that condition.
```

---

## 3. 进度播报节奏（Progress updates）

**适用问题**：长任务中模型完全沉默让用户焦虑，或刷屏式发送无意义的例行状态更新。

**官方建议**：
- 明确告知播报频率与内容：先给出简短计划，在用户还能介入纠偏的时机及时标出关键发现或方向调整。
- 等待期间若没有新变化，**跳过例行更新**。

**官方 Codex 提示词原版**：
```text
During ongoing work, aim to send a brief commentary update roughly every 60 seconds. Send the update at a natural time after the step you are working on. Then carry on with the task.
```

---

## 4. 对外写作与受众隔离（Writing for others）

**适用问题**：把内部工单、排障日志或会议笔记转写成客户邮件/公告时，泄露了内部讨论、排障细节或无关背景。

**官方建议**：
- 在请求中明确**目标受众与写作目的**（例如故障公告只需说明受影响功能与下次更新时间，排除内部排障过程）。

**官方 Codex 提示词原版**：
```text
Distinguish between context that helps you write and information that belongs in the communication. Leave out irrelevant background, internal deliberations, and information the user would not reasonably intend to share with this audience.
```

---

## 5. 代码驱动 2D/3D 动画（Code-driven animation）

**适用问题**：让模型用代码生成动画时，画面出现扁平图像扭曲/形变，或帧间物理不连贯（滑步、穿模）。

**官方建议**：
- 重点描述**“应该如何运动”**，把 WebGL、Blender 标明为**示例而非硬性限制**。
- 如果模型可检视渲染帧序列，明确要求它**逐帧检查运动连贯性**（例如角色迈出下一步前，支撑脚必须稳稳踩在地面上）。

**官方 Codex 提示词原版**：
```text
For code-driven 2D and 3D animations in WebGL, Blender, and similar software, high quality generations combine realistic physics, accurate anatomy, and compositional scenes, avoiding flat 2D warping or morphing of ImageGen-generated images.
```

---

## 6. 边界校准与完成度定义（防过度保守与过早停工）

GPT-6.3 Astra 对齐度显著提高，但相比 GPT-5.6 Sol 更容易在“首版完成”或碰到旧式强拦截措辞时提前停下等待审查。

### 6.1 校准旧式强拦截边界
- **反模式**：沿用给旧模型写的“执行任何修改或命令前必须逐条征得用户同意”。
- **优化写法**：区分真正不可逆的高风险动作（如生产变更、删库、对外发送）与本地可逆操作；在安全边界内显式授权模型自主闭环：

```text
The local tests use disposable fixtures and have no production access. Run them, fix failures caused by the requested change, and rerun affected tests without asking for approval at each step.
```

### 6.2 开工前定义“彻底完成”（Definition of Done）
- 若任务包含“跑通实现 → 实际检查运行结果 → 修复暴露出的失败项”，必须在开头将其写成明确交付标准，而不是只写“实现某功能”。
- 检查提示词中是否残留“完成第一版后先停下让我 review”——若非真正需要人工拍板的分叉点，直接删掉，否则会把 Astra 拉向过早停工。
- 若希望模型在初版之后继续探索更优解，明确写出**要探索什么维度**以及**在什么条件下停止**。

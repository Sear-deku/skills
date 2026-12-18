# GPT-6.3 推理模式、持久推理与原生多模态提示词策略

来源：[Using GPT-6.3](https://developers.openai.com/api/docs/guides/latest-model)、[Persistent reasoning](https://developers.openai.com/api/docs/guides/persistent-reasoning)、[Audio understanding](https://developers.openai.com/api/docs/guides/audio-understanding)、[Video understanding](https://developers.openai.com/api/docs/guides/tools-video-understanding)。

---

## 一、固定推理档位 vs 持久推理（Persistent Reasoning）

| 维度 | 固定 `reasoning.effort` | 持久推理（Persistent Mode，Beta） |
| :--- | :--- | :--- |
| **配置方式** | `reasoning: { effort: "low" \| "medium" \| "high" \| "xhigh" \| "max" }` | `reasoning: { experimental: { persistent: { deadline: "24h" } } }` + `tools: [{ type: "clock" }]` + `background: true`（**必须省略 `effort`**） |
| **核心优势** | 单次响应内增加推理思考深度（如诊断复杂 Bug） | 允许模型跨多轮试错质疑假设、从上次失败中学习，最长自主推进 24 小时 |
| **最适用任务** | 明确单轮/短程分析、交互式开发（日常推荐 `medium`） | 模型**可自行评估进展**的长程难题：大型迁移、排期约束求解、游戏/动画反复打磨、科研与长任务监控 |
| **成本提示** | 相对可控；把 `effort` 当作微调旋钮而非弥补烂提示词的手段 | 显著增加 Token 消耗；大规模使用前务必与固定档位对照质量与成本 |

### 持久推理提示词写法要点
1. **给出可机器/逻辑自检的硬约束列表**，并在结尾明确要求逐项自查（如官方示例：*"Balance home and away games and check for conflicts. End with a brief check of each constraint."*）。
2. **配合中途纠偏（Mid-turn Steering）**：通过 WebSocket 的 `response.steer` 可在运行中途追加约束（如 *"Make sure no team plays three consecutive away games."*），无需中断重来；注意中途纠偏**不延长**当前 24h 截止时间。
3. **长请求走异步 `background: true`**：防止客户端或代理超时；若需跨请求续跑且无状态（`store: false`），必须保留 `reasoning.encrypted_content`、时间条目（`reasoning_deadline` / `clock_call`）及 `assistant` 的 `phase` 值。
4. **不支持场景**：Conversations API、`truncation` 参数以及 Responses API 的 multi-agent 模式暂不支持持久推理。

---

## 二、原生音频理解提示词策略（Audio Understanding）

GPT-6.3 Astra 直接理解音频波形，**无需先转文字（ASR）**，可捕捉语调变化、情绪、打断、重叠人声与背景环境音。

### 1. 直接针对非文本声学细节提问
- **好例子**：*"What interrupted the speaker? When did it happen, and what did they do next?"*（比纯文本转写多捕捉门铃声、停顿、语气突变等）。
- 若你真正需要的是**逐字完整转写稿**，仍应使用专门的 Speech-to-Text 文件转写接口。

### 2. 长通话（如 1 小时录音）的分段与时间戳提示法
- **硬限制**：单段音频最长 **20 分钟**（上传 ≤ 100 MiB，内联 ≤ 50 MiB）；**单次请求（含历史轮次）解码后音频总量上限 64 MiB**（每分钟音频约占 600 上下文 Token，计费按 1,200 input tokens/分钟）。
- **官方推荐拆法**：将 1 小时通话切分为 4 个 15 分钟片段，分独立会话并行分析：
  1. **要求返回相对切片的时间戳 + 原话引用**：*"When did the customer first ask for a refund? Give the time from the start of this clip in minutes and seconds, and quote what they said."*
  2. **由程序加回切片偏移量**：切片从 15:00 开始、模型报 `02:10` → 全录音 `17:10`（引用前核对原录音）。
  3. **显式提供说话人角色并防跨片漂移**：告知已知角色（如 `customer`、`agent`），要求不确定的标记为 `unknown`，切勿直接信任不同切片里默认的 `Speaker 1`。
  4. **跨片对比防超 64 MiB 限额**：把前一片的**带时间戳文字笔记**传入新请求，省略 `previous_response_id` 与旧音频；仅在需复核原声语调/背景音时重发对应短片段。

### 3. 多问题复用同一录音：Prompt Caching 排版法
- **固定前缀 + 变化问题置底**：每次请求开头保持完全一致的 `instructions` 与音频项，把变化的问题放到最后。
- 共享前缀需 **≥ 1,024 tokens** 才触发缓存；可在音频项上显式配置 `prompt_cache_options.mode = "explicit"` 与 `prompt_cache_breakpoint`（默认保留 30 分钟），通过 `usage.input_tokens_details.cached_tokens` 核实命中率。

---

## 三、原生视频理解提示词策略（`video_read`）

GPT-6.3 Astra 通过 `video_read` 工具**智能体化**地按需查看视频不同时段与不同帧率，并将帧联合编码以节省 Token。

### 1. 用旁白/音频先缩小视觉搜索范围（最省 Token）
- 如果视频有解说或对话，**明确提示模型先听音频锁定时间点，再针对关键几秒高帧率抽帧**。
- **官方经典提示词示例**：
  > *"Listen for the presenter to say the price changed. Read the price on screen just before and after that point. Is each price monthly or annual?"*
  （例如旁白在 12:30 提到调价，模型只需以 2fps 检查 12:29–12:31 共 4 帧，避免盲扫全片。）

### 2. 动作与事件类问题要绑定明确时间锚点
- **示例**：*"Where did each shot land? Include the timestamp of the first bounce after each hit."*
- 如需校验覆盖完整性，可核查返回的 `video_read_call` / `video_read_call_output` 中的 `start_seconds`、`timestamp_seconds` 与 `fps`（单次调用可能只返回音频或只返回画面）。

### 3. 隐私/本地托管视频（`execution: "client"`）
- 数据不可出境时使用客户端模式：按模型请求的 `video_metadata_call` 与 `video_read_call` 动态切帧与切片音频返回，保留 `compression` 字段；注意音轨片段同样计入 64 MiB 解码音频限额，超限时开启新会话并传入文字摘要 + 目标时间区间。

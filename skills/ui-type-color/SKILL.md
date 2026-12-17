---
name: ui-type-color
description: >-
  前端、网页与后台界面的字体排版、色彩体系与交互状态工程化指南（提炼自 Default Studio 创始人 Isaac Karimov 的 40 个核心设计知识点与 16 组 AI 提示词）。
  Use when designing or building frontend UIs, web pages, SaaS landing pages, or admin dashboards, defining typography scales, semantic color tokens, dark mode surfaces, WCAG contrast, interactive states, or auditing CSS/Tailwind design quality.
---

# UI Type & Color Craft（字体排版、色彩体系与交互工程化）

## 核心原则

界面显得粗糙，多数不是因为缺少炫技动效，而是**排版失序、用色失控、交互状态残缺或对比度不达标**。本技能将 40 个设计知识点转化为可直接落地的 CSS / Tailwind Token 约束与校验脚本，让前端、官网与后台系统默认具备专业视觉一致性。

---

## 执行工作流

### 1. 建立字体排版系统（Typography）

在编写任何页面样式前，先定义排版 Token（完整 25 条细则见 [40-principles-zh.md](./references/40-principles-zh.md)）：

- **单家族 + 2–3 字重**：优先一套优质字体家族（如 `Regular 400` 正文、`Medium/Semibold 500–600` 标签、`Bold 700` 标题）；仅在需要明确风格反差时做双字体搭配（如 Serif + Sans-Serif）。
- **正文 ≥ 16px + 数学字阶**：禁止随手拍字号；基于 `16px` 按固定倍率（如 `1.25`：`16 / 20 / 25 / 31 / 39 / 49px`）生成字阶变量。
- **行高与行宽约束**：
  - 正文 `line-height: 1.4–1.6`，单行宽度限制在 `max-width: 45ch–75ch`，默认左对齐（禁止 Web 正文 `text-align: justify`）。
  - 大标题 `line-height: 1.1–1.2`，开启 `text-wrap: balance` 防孤字（widows）。
- **字距与大小写**：正文保持默认 `letter-spacing`；仅对短 `ALL CAPS` 标签增加正向 tracking；UI 文案默认 Sentence case。
- **工程微细节**：价格、表格、指标卡片、计时器必须启用 `font-variant-numeric: tabular-nums`；图标与文字对齐时关注 `cap-height` / `baseline` 与视觉对齐。

### 2. 建立色彩体系与语义 Token（Color System）

在写组件样式前，先建立三层色彩架构（完整 15 条细则见 [40-principles-zh.md](./references/40-principles-zh.md)）：

- **1 个品牌主色 + 大量低饱和中性色**：遵循 **60-30-10** 比例（60% 主导中性背景/表面、30% 次级表面与层级、10% 高饱和点缀/主 CTA）。
- **10 阶色板（50–900）**：从主色与中性色生成固定色阶，禁止在组件里临时发明新色值；结合人眼感知校准明度（相同数值下黄色比蓝色更亮，优先 OKLCH 或视觉微调）。
- **按职责命名（Semantic Tokens）**：组件层只引用语义变量（如 `--bg-canvas`、`--bg-surface`、`--text-primary`、`--text-secondary`、`--border-subtle`、`--action-primary`、`--status-error`、`--status-success`），不直接写 `--grey-500` 或 `--red`。红/绿状态色禁止挪作纯装饰。
- **着色中性灰与着色阴影**：在中性灰中掺入微量品牌色相（暖品牌配暖灰、冷品牌配冷灰）；阴影叠加环境色相，避免生硬纯黑 `rgba(0,0,0,0.25)`。

### 3. 落地交互工程化与无障碍门禁（Interaction & A11y）

- **单一可点击色**：约定一种专属交互主色表示“可点击”，绝不将其用于纯装饰性标题或静态图标。
- **完整五态覆盖**：所有按钮、输入框、可点击卡片必须显式定义 5 种状态：
  `default` / `:hover` / `:active`（pressed） / `:focus-visible` / `:disabled`（通常取色阶相邻 1 档明暗变化）。
- **暗黑模式（Dark Mode）不直接反色**：使用深灰基底（如 `#0B0D12` / `#111318`，避免大面积 `#000000`），通过逐级提亮的 Surface 表达卡片与浮层深度，并适度降低高亮主色饱和度。
- **硬性无障碍校验**：
  - 正文与背景对比度 **≥ 4.5:1**（大号标题 ≥ 3:1）。
  - **灰度测试**：整体去色后，核心层级与主按钮仍能一眼辨认。
  - **不单独依赖颜色传达状态**：表单错误、告警、图表系列必须配合图标、文字说明或数据标签。

### 4. 按场景调用提示词与自动化校验

- 需要按模块精细指导生成或重构页面时，按需查阅 [16-ai-prompts.md](./references/16-ai-prompts.md) 中的 16 组场景化提示词。
- 完成后运行校验脚本验证对比度、生成参考色阶或扫描样式文件：
  ```bash
  # 计算前景色与背景色的 WCAG 2.1 对比度
  python ./scripts/audit_tokens.py contrast #6B7280 #FFFFFF

  # 生成 50-900 色阶与带品牌色相的中性灰参考 Token
  python ./scripts/audit_tokens.py scale #2563EB

  # 扫描 CSS 文件中的字号、行高、行宽、纯黑基底、五态与语义 Token 问题
  python ./scripts/audit_tokens.py audit <path-to-css-or-dir>
  ```

---

## 交付前速查清单（16 条核心铁律）

- [ ] 1 套字体家族 + 2–3 个字重（必要时才做强对比双字体配对）
- [ ] 正文 ≥ 16px，全站字号取自固定字阶
- [ ] 正文行高 `1.4–1.6`，标题行高 `1.1–1.2`
- [ ] 正文行宽 `45–75ch`，段落默认左对齐
- [ ] 仅对 `ALL CAPS` 短标签加字距；数字列启用 `tabular-nums`
- [ ] 1 个品牌主色 + 大量着色中性灰，遵循 `60-30-10` 面积分配
- [ ] 使用 50–900 固定色阶，不随手造色，且在真实界面上下文中评估颜色
- [ ] 按职责语义命名 Token；可点击色全站独占
- [ ] 按钮与输入框具备完整五态（default / hover / active / focus-visible / disabled）
- [ ] 暗黑模式采用深灰基底 + 递进 Surface 层次 + 降饱和高亮色
- [ ] 文本对比度 ≥ 4.5:1，灰度测试层级清晰，错误与图表不只靠颜色区分
- [ ] 阴影带环境色相，避免生硬纯黑投影

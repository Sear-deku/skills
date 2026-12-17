# UI Type & Color Craft（前端字体排版、色彩体系与交互工程化）

本技能整理并工程化自 **Default Studio**（[default-studio.com](https://www.default-studio.com)）创始人 **Isaac Karimov**（`@isaacdsign`）在 X 上发布的两篇爆火设计指南，将原版 **40 个核心知识点**（字体排版 25 条 + 色彩与界面工程 15 条）与 **16 条速查原则**，转化为可直接被 AI 编程助手调用的 **Skill、16 组场景化设计提示词**以及**零依赖自动化校验脚本**，适用于前端开发、产品官网与中后台管理界面。

---

## 原文出处

1. **Part 1 — Typography（字体排版 · 25 个知识点）**
   - 标题：*Typography for Beginners: the 25 terms every designer should know*（2026-12-06）
   - 推文：https://x.com/isaacdsign/status/2129490920429044005
   - 文章：https://x.com/i/article/2129325940610113536
2. **Part 2 — Color & Interfaces（色彩体系与交互工程化 · 15 个知识点）**
   - 标题：*Color for Designers*（2026-12-08）
   - 推文：https://x.com/isaacdsign/status/2130374365435060500
   - 文章：https://x.com/i/article/2130352207610388480

---

## 目录结构

```text
skills/ui-type-color/
├── SKILL.md                          # Agent 主指令：可直接激活执行的规范与交付检查流
├── README.md                         # 本说明文档（中文）
├── references/
│   ├── 40-principles-zh.md           # 40 个知识点完整中英对照 + CSS / Tailwind 工程落地映射
│   └── 16-ai-prompts.md              # 16 组可直接复制丢给 AI 的设计提示词
└── scripts/
    └── audit_tokens.py               # 零依赖 Python 工具：WCAG 对比度计算、色阶生成、CSS 规范扫描
```

---

## 核心内容总览

### 一、字体排版（25 个知识点）
- **01. 字形结构（6 项）**：字体与字族（Typeface vs. Font）、衬线与无衬线、基线（Baseline）、X 字高（X-height）、大写字高（Cap height）、升部与降部
- **02. 间距与段落（5 项）**：字距（Tracking）、字偶距（Kerning）、行高（Leading）、行宽（45–75 字符）、左对齐与参差右边（Rag）
- **03. 字号与层级（5 项）**：正文最小 16px、数学字阶（Type Scale）、2–3 档字重、克制层级、4.5:1 对比度
- **04. 选型与搭配（4 项）**：单字体家族优先、强反差双字体配对、展示体 vs 正文体、光学字号（Optical sizes）
- **05. 专业微细节（5 项）**：孤行与寡字、等宽数字（Tabular figures）、标点悬挂、视觉对齐、大小写规范（Sentence case）

### 二、色彩体系与交互工程化（15 个知识点）
- **01. 色彩基本功（2 项）**：大面积保持低饱和、灰度测试（Greyscale test）
- **02. 构建色板（3 项）**：1 个品牌主色 + 大量中性色、60-30-10 面积配比、50–900 十阶色板（拒绝随手造色）
- **03. 界面与交互工程化（4 项）**：按职责语义命名 Token、单一可点击色独占、完整交互五态（default/hover/active/focus/disabled）、暗黑模式不直接反色
- **04. 对比度与无障碍（2 项）**：文本 ≥ 4.5:1 对比度、禁止仅靠颜色传达状态（须配图标/文案）
- **05. 高级视觉细节（4 项）**：感知明度校正（黄亮蓝暗）、给中性灰掺入品牌色相、在真实界面语境中评判颜色、给阴影加入环境色相

---

## 使用方式

### 1. 作为 Agent Skill 调用

安装到项目或全局技能目录后，在开发前端页面、重做后台 UI 或审查样式时，直接要求 Agent 按 `ui-type-color` 执行即可：

```bash
npx skills add Sear-deku/skills --skill ui-type-color
```

### 2. 直接复制 16 组提示词

打开 [references/16-ai-prompts.md](./references/16-ai-prompts.md)，按当前需求挑选对应分组（字体、字阶、色板、语义 Token、交互五态、暗黑模式、无障碍审查等）直接粘贴给 AI。

### 3. 运行自动化校验脚本

```bash
# 1) 检查 WCAG 2.1 对比度是否满足 AA (4.5:1) / AAA (7:1)
python scripts/audit_tokens.py contrast #6B7280 #FFFFFF

# 2) 基于品牌主色生成 50-900 色阶 + 带品牌色相的着色中性灰 CSS 变量
python scripts/audit_tokens.py scale #2563EB

# 3) 审计单个 CSS 文件或整个样式目录
python scripts/audit_tokens.py audit ./src/styles
```

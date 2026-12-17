# 40 个 UI 设计知识点完整中英对照与工程映射

整理自 Isaac Karimov（`@isaacdsign`，Default Studio 创始人）的两篇 X Articles：
- Part 1: *Typography for Beginners: the 25 terms every designer should know*（#01–#25）
- Part 2: *Color for Designers*（#26–#40）

---

## 第一部分：字体排版（#01–#25）

### 01. 字形结构（Anatomy）

| # | 术语（EN / ZH） | 核心含义与设计规则 | 前端 / CSS 工程映射 |
| :-: | :--- | :--- | :--- |
| 01 | **Typeface vs. font**（字族与字体） | Typeface 是整体字形设计（如 Inter/Helvetica），Font 是其中的具体字重与样式（如 Inter Bold）。 | `font-family` 指定字族，`font-weight` / `font-style` 指定具体字体变体。 |
| 02 | **Serif and Sans Serif**（衬线与无衬线） | 衬线偏传统、编辑感与权威感；无衬线偏现代、干净。无绝对优劣，依品牌调性选择。 | 后台/工具类 UI 优先无衬线；内容/品牌官网可用衬线标题 + 无衬线正文。 |
| 03 | **Baseline**（基线） | 字符底部落座的不可见参考线；图文混排时按基线对齐，而非文本外框边缘。 | `align-items: baseline`；图文按钮微调 `vertical-align` 或 `leading-none`。 |
| 04 | **X-height**（X 字高） | 小写字母 `x` 的高度。相同字号下，X 字高越大的字体在小尺寸界面中越清晰易读。 | 数据密集后台优先高 X-height 字体（如 Inter、Geist、Plus Jakarta Sans）。 |
| 05 | **Cap height**（大写字高） | 大写字母顶到基线的高度；用于把文本与相邻图标在视觉中心精准对齐。 | 图标尺寸尽量接近正文 `cap-height` 或 `1em`，避免图标过大失衡。 |
| 06 | **Ascenders and Descenders**（升部与降部） | 升部（b/d/h）高出 X 字高，降部（g/p/y）低于基线。行距过紧会导致上下行碰撞拥挤。 | 正文避免 `line-height < 1.35`，输入控件需留足够上下 padding 防止降部被裁切。 |

### 02. 间距与段落（Spacing）

| # | 术语（EN / ZH） | 核心含义与设计规则 | 前端 / CSS 工程映射 |
| :-: | :--- | :--- | :--- |
| 07 | **Tracking**（字距） | 整词或整段的均匀字符间距。正文保持默认（字体设计师已调好）；仅给 `ALL CAPS` 短标签加微正字距。 | 正文 `letter-spacing: 0`；全大写标签 `uppercase tracking-wider`（`0.05em–0.08em`）。 |
| 08 | **Kerning**（字偶距） | 特定两字母间（如 AV、To、Ty）的间距。大标题与 Logo 需目测微调。 | 开启 `font-kerning: normal`；巨型 Hero 标题可略微收紧 `tracking-tight`（`-0.02em`）。 |
| 09 | **Leading / Line height**（行高） | 行间垂直距离。正文安全区间 `1.4–1.6×`；大标题收紧至 `1.1–1.2×` 保持整体感。 | 正文 `leading-normal` / `leading-relaxed`；标题 `leading-tight` / `leading-[1.15]`。 |
| 10 | **Line length / Measure**（行宽） | 单行容纳字符数建议 `45–75` 字符，宽屏必须限制文本列最大宽度。 | 正文容器设置 `max-width: 65ch`（`45ch–75ch`）。 |
| 11 | **Alignment and rag**（对齐与右边参差） | 段落默认左对齐（右缘自然参差称 rag）；居中仅限短标题；Web 正文避免两端对齐（易产生河流状空洞）。 | 段落默认 `text-align: left`；禁止在长段落上使用 `text-align: justify`。 |

### 03. 字号与层级（Size and Hierarchy）

| # | 术语（EN / ZH） | 核心含义与设计规则 | 前端 / CSS 工程映射 |
| :-: | :--- | :--- | :--- |
| 12 | **Body size**（正文字号） | Web 正文建议以 `16px` 为合理底线，过小会显著降低可读性与精致感。 | `html / body { font-size: 16px; }`（辅助标签除外，主阅读文本不低于 `16px`）。 |
| 13 | **Type scale**（数学字阶） | 基于固定倍率生成成套字号（如基数 `16px × 1.25`：`16 / 20 / 25 / 31 / 39 / 49px`），禁止随手拍字号。 | 定义 CSS 变量 `--text-sm` 至 `--text-4xl`，所有组件仅引用字阶变量。 |
| 14 | **Weight**（字重） | 多数项目只需 2–3 档字重：Regular 正文、Medium/Semibold 标签、Bold 标题。 | 限制字体加载为 `400 / 500 / 600 / 700` 中 2–3 档，减少包体与视觉噪点。 |
| 15 | **Hierarchy**（视觉层级） | 用字号、字重、颜色、留白引导阅读顺序，**手段越少越好**——往往加大字号本身就够了。 | 避免同时叠加放大 + 加粗 + 变色 + 加底纹；优先单一维度拉开层级。 |
| 16 | **Contrast**（对比度） | 浅灰配白底在设计稿显轻盈，在真实屏幕极易不可读。正文满足 WCAG `≥ 4.5:1`。 | 用 `audit_tokens.py contrast` 校验所有文本/背景组合。 |

### 04. 选型与搭配（Choosing and Pairing）

| # | 术语（EN / ZH） | 核心含义与设计规则 | 前端 / CSS 工程映射 |
| :-: | :--- | :--- | :--- |
| 17 | **Type family**（字体家族） | 同一字族的全部字重与斜体。一套完整优质的字族足以支撑整个品牌（如 Default Studio 只用 Aeonik）。 | 优先单字族全站统一（另配等宽字体用于代码/ID）。 |
| 18 | **Pairing**（双字体搭配） | 若搭配两套字体（如标题 + 正文），必须有**清晰对比**（如衬线 + 无衬线）；太像反而像用错了字体。 | `--font-display`（衬线/强个性展示体）+ `--font-sans`（中性易读无衬线）。 |
| 19 | **Display vs. text type**（展示体与正文体） | Display 字体面向大字号标题/Logo，Text 字体面向小字号长文阅读，不可混用。 | 禁止把高对比展示字体用于正文段落或密集表格。 |
| 20 | **Optical sizes**（光学字号） | 同一字族针对大小尺寸的专属字形版本（小尺寸更粗壮舒展，大尺寸更精致紧凑）。 | 可变字体开启 `font-optical-sizing: auto;`。 |

### 05. 专业微细节（Fine details）

| # | 术语（EN / ZH） | 核心含义与设计规则 | 前端 / CSS 工程映射 |
| :-: | :--- | :--- | :--- |
| 21 | **Widows and Orphans**（孤行与寡字） | 标题或段落末行只剩一个孤立单词（widow）或换栏顶部的单行（orphan）会显得未完成。 | 标题用 `text-wrap: balance;`、正文用 `text-wrap: pretty;`，必要时微调文案断行。 |
| 22 | **Tabular figures**（等宽数字） | 避免数字 `1` 比 `8` 窄导致价格、倒计时、报表数字错位抖动。 | 表格、KPI 卡片、价格与计时器强制加 `font-variant-numeric: tabular-nums;`。 |
| 23 | **Hanging punctuation**（标点悬挂） | 让引号、项目符号略微悬出于文本左边缘外，使字母主体边缘笔直对齐。 | 引用块启用 `hanging-punctuation: first last;`（或通过负缩进微调）。 |
| 24 | **Optical alignment**（视觉对齐） | 数学对齐对圆形字母（如 `O`）、三角形播放图标或引号常显偏斜，需按人眼视觉微调。 | 圆形图标、播放三角（右移 1–2px）、大标题左边距做视觉补偿。 |
| 25 | **Case**（大小写规范） | UI 默认 Sentence case（仅首词大写，亲切清晰）；Title Case 偏正式；ALL CAPS 仅限短标签，禁用于段落。 | 按钮、菜单、表单标签统一 Sentence case；短徽章/表头可用 `uppercase`。 |

---

## 第二部分：色彩体系与交互工程化（#26–#40）

### 01. 色彩基本功（The basics）

| # | 原则（EN / ZH） | 核心含义与设计规则 | 前端 / CSS 工程映射 |
| :-: | :--- | :--- | :--- |
| 26 | **Mute most of your colors**（大面积保持低饱和） | 高饱和亮色小色块好看，铺满全屏极易视觉疲劳。主画布克制低饱和，把亮色留给需要聚焦的元素（如主按钮）。 | 页面背景、侧边栏、卡片使用低饱和中性色；高饱和主色仅用于 Primary CTA 与活跃焦点。 |
| 27 | **Do the greyscale test**（灰度测试） | 把页面转为黑白灰度，检查是否仍能一眼分辨重点；若一片同灰，说明过度依赖色相而缺乏明度对比。 | 浏览器审查时临时加 `html { filter: grayscale(100%); }` 验证层级是否依然清晰。 |

### 02. 构建色板（Building a palette）

| # | 原则（EN / ZH） | 核心含义与设计规则 | 前端 / CSS 工程映射 |
| :-: | :--- | :--- | :--- |
| 28 | **One brand color, lots of neutrals**（1 个品牌色 + 大量中性色） | 选定 1 个具辨识度的品牌主色，其余界面全部围绕白、灰、近黑的中性色体系展开。 | Token 比例中 80% 以上为中性色层级，主品牌色唯一明确。 |
| 29 | **Use the 60-30-10 split**（60-30-10 面积配比） | 约 60% 主导色（通常为中性底色）、30% 次级色（次级表面/导航/文本层级）、10% 点缀色（CTA/高亮）。 | 当界面过平或过花时，优先回归 60-30-10 面积分布检查。 |
| 30 | **Build a scale without inventing shades**（构建 10 阶色板，拒绝随手造色） | 从主色生成 `50–900` 固定 10 阶色阶；需要浅底或悬停深色时直接选相邻档位，而非临时调新色。 | 用 `audit_tokens.py scale <hex>` 或 OKLCH 工具生成完整 50–900 变量。 |

### 03. 界面与交互工程化（Color in interfaces）

| # | 原则（EN / ZH） | 核心含义与设计规则 | 前端 / CSS 工程映射 |
| :-: | :--- | :--- | :--- |
| 31 | **Name colors by their job**（按职责语义命名） | 用 `--text-secondary`、`--status-error` 替代 `--grey-500`、`--red`；大幅降低暗黑模式、换肤与研发交接成本。红=错、绿=成，禁止用于纯装饰。 | 采用两层 Token：`Primitive (--blue-600)` → `Semantic (--action-primary)`，组件只消费 Semantic 层。 |
| 32 | **One color for clickable things**（单一可点击色） | 若蓝色代表“可点击”，全站所有链接与交互入口保持一致，绝不把同款蓝色用于不可点的装饰标题或图标。 | 链接、主操作、选中态统一绑定 `--action-primary`，静态标题禁止使用该变量。 |
| 33 | **Design every state**（完整五态设计） | 按钮、输入框等交互控件必须具备完整 5 态：`default`、`hover`、`pressed/active`、`focused`、`disabled`（通常取色阶相邻 1 档）。 | 显式编写 `:hover`、`:active`、`:focus-visible`（高对比外环）与 `:disabled`（降不透明度且禁用指针）。 |
| 34 | **Don't just flip colors for dark mode**（暗黑模式不直接反色） | 不用纯黑 `#000000` 做大面积底色；用深灰底 + 略亮 Surface 表达层次深度，并降低高亮主色饱和度。 | 深色主题基底如 `#0B0D12`，卡片 `#13161F`，浮层 `#1B202C`；高亮色略降饱和度防光晕刺眼。 |

### 04. 对比度与无障碍（Contrast and accessibility）

| # | 原则（EN / ZH） | 核心含义与设计规则 | 前端 / CSS 工程映射 |
| :-: | :--- | :--- | :--- |
| 35 | **Check your contrast**（核查对比度） | 正文与背景对比度 ≥ `4.5:1`（WCAG AA），勿凭设计稿室内显示器感觉判断。 | 在 CI/提交前运行 `audit_tokens.py contrast` 或 Lighthouse 对比度检测。 |
| 36 | **Don't rely on color alone**（禁止仅靠颜色传达信息） | 表单报错仅加红框不够，色觉障碍用户可能无法识别；图表也需配合文字标签或纹理/图标。 | 错误态同时提供 `icon + 明确错误文案 + aria-invalid`；图表附直接数据标签或形状区分。 |

### 05. 高级视觉细节（Fine details）

| # | 原则（EN / ZH） | 核心含义与设计规则 | 前端 / CSS 工程映射 |
| :-: | :--- | :--- | :--- |
| 37 | **Some colors are lighter than they look**（同明度值人眼感知不同） | 相同 HSL 明度下，黄色明显比蓝色亮。构建色阶不可盲信 HSL 数值，需按感知明度（如 OKLCH）与人眼校准。 | 现代 CSS 优先使用 `oklch(L C H)` 保持跨色相视觉亮度一致。 |
| 38 | **Tint your greys**（给中性灰掺入品牌色相） | 纯中性灰在强品牌色旁显得生硬割裂；掺入微量品牌色相（暖配暖灰、冷配冷灰）可显著增强整体和谐度。 | 中性灰使用极低彩度 OKLCH（如 `C = 0.008–0.015`，`H = 品牌色相`）。 |
| 39 | **Judge colors in place**（在真实界面上下文中评判颜色） | 同一个灰块在黑底上显亮、在白底上显暗；永远不要孤立看色卡定色，要放进真实页面组件中校验。 | 搭建包含卡片、表格、按钮、弹窗的 Token Preview 样板页做实景验收。 |
| 40 | **Tint your shadows**（给阴影加入环境色相） | 现实世界的阴影从非纯黑，而是带有周围环境色。在蓝色或暖色基底上，带微量对应色相的阴影比 `rgba(0,0,0,0.25)` 自然得多。 | 使用带背景/品牌色相的低透明阴影（如 `color-mix(in oklch, var(--brand-900) 14%, transparent)`）。 |

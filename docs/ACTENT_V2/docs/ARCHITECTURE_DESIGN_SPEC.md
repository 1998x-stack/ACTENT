# ACTENT Architecture & Design Specification

> Turn intention into action. · 2026-12-29 · v2.0 Reviewed Draft

配套 CEQTSimple → ACTENT PRD v2.0 与 CODEX_PROMPT.md。本文是目标架构与验收合同，不代表已经实现。ACTENT 品牌暂定。现有仓库审计结论须重新复现；本轮未启动仓库、未修改远端。默认 Web-first、单用户优先、未来多端；技术版本由实际环境和锁文件确定。

## 1. 架构原则与决策

产品闭环 Capture → Understand → Plan → Act → Observe → Adapt。四象限是核心视图而非整个领域模型。优先可靠、可撤销、可解释、低认知负担。AI 是建议提供者，确定性领域服务拥有数据写入权。采用模块化单体、领域导向、渐进迁移；禁止为了目录美观一次重写。先建立旧系统基线，再逐功能替换。避免微服务、Kubernetes、Redis、消息队列、向量数据库和强化学习的提前引入。

| ADR | 推荐 | 备选与触发条件 |
|---|---|---|
| 001 | Web SPA：React + TypeScript strict + Vite，待 R0 验证后分阶段迁移 | 保留原生 JS 若规模小且测试充分；Next.js 仅在 SSR/公开内容需求明确时采用 |
| 002 | React Router + TanStack Query；局部状态 React；跨页面临时状态必要时 Zustand | 不复制服务端缓存到全局 store；避免 Redux 除非复杂事件流确有需求 |
| 003 | CSS custom properties + CSS Modules；可访问 headless primitives（如 Radix） | Tailwind 可选但语义 token 必须统一；不直接套用通用后台模板 |
| 004 | SVG/DOM 四象限；Canvas 2D 装饰粒子；规模测试后才引入 PixiJS/WebGL | React Flow 仅用于复杂依赖图；不为二维任务图引入 Three.js |
| 005 | FastAPI + Pydantic v2 + SQLAlchemy 2 + Alembic | 现有 sqlite3 可作为迁移桥；不同时引入两套长期 ORM |
| 006 | SQLite WAL 单机；PostgreSQL 作为规模化选项 | 多实例写入、锁竞争或恢复目标无法满足时再迁移；不使用网络共享 SQLite |
| 007 | HTTP JSON + OpenAPI；AI 长请求先普通 HTTP，必要时 SSE/job | 不默认 WebSocket；事件流有重连与去重 |
| 008 | Web/PWA 优先，未来原生 SwiftUI | Tauri 仅在桌面集成需求明确时；原生 iOS/macOS 可共享 API 契约而非强求共享 UI |
| 009 | pnpm + uv，锁文件提交；pytest/Vitest/Playwright | 若现有工具链可靠则先保留；CI 使用锁定依赖 |

迁移门槛：旧功能 E2E、数据迁移备份与恢复、API 契约测试、可访问性、性能基线。所有 ADR 记录日期、上下文、备选、代价、回滚路径、状态。版本不盲选 latest；Codex 查官方兼容矩阵、许可证、安全公告并锁定。

## 2. 目标仓库目录

```text
actent/
  AGENTS.md                  # 短而稳定的工程约定
  README.md                  # 安装、运行、测试、备份
  CODEX_PROMPT.md
  .env.example               # 仅占位符
  .gitignore
  .github/workflows/ci.yml
  pnpm-workspace.yaml        # 有多个 JS 包时才启用
  apps/
    web/
      package.json
      vite.config.ts
      tsconfig.json
      index.html
      public/
      src/
        app/                 # bootstrap, providers, router, AppShell
        routes/              # today, universe, plan, focus, reflect, settings
        features/
          inbox/
          intentions/
          tasks/
          universe/
          planning/
          focus/
          reflection/
          settings/
        shared/
          ui/                # accessible primitives and composed controls
          design/            # tokens, themes, motion presets
          api/               # generated client integration, errors
          lib/               # date, format, utilities
          hooks/
          i18n/
        assets/
        test/
    api/
      pyproject.toml
      uv.lock
      alembic.ini
      migrations/
      src/actent/
        main.py
        core/                # settings, auth, errors, logging, clock
        db/                  # engine, session, migration bootstrap
        modules/
          accounts/
          intentions/
          tasks/
          planning/
          focus/
          reflection/
          ai/
        integrations/        # provider adapters, future calendar
      tests/
        unit/
        integration/
        contract/
        migrations/
  packages/
    api-client/              # generated TS types/client; no manual drift
    design-tokens/           # only extract when a second consumer exists
  tests/e2e/
  scripts/                   # dev, backup, restore, export, migration checks
  docs/
    PRD.md
    ARCHITECTURE_DESIGN_SPEC.md
    IMPLEMENTATION_STATUS.md
    adr/
    research/
    runbooks/
  data/                      # ignored; existing path compatibility
```

上述为最终形态，不要求第一阶段搬动文件。先保留 backend/ 与旧静态入口；通过适配器与独立 web 路由逐步替换，直到兼容测试通过才删除旧实现（需授权）。每个前端 feature 可含 components、api、model、hooks、tests；不机械创建空目录。后端模块按需含 domain.py、service.py、repository.py、schemas.py、router.py；简单模块不强制五层。依赖方向：router → service → domain/repository interface；基础设施实现接口；领域不依赖 FastAPI、SQLAlchemy 或 LLM SDK。模块通过公开服务交互，不跨模块直接写表。shared 禁止反向依赖 features。避免万能 utils、巨型 app.js 和全局可变状态。

## 3. 前端架构与状态

路由：/today、/universe、/plan、/focus/:taskId、/reflect、/settings；Inbox 为全局入口。URL 保存筛选和选中项（不含敏感内容）。服务端状态由 Query 缓存；编辑草稿局部保存；跨页面仅保存主题、面板开关等必要状态。API 客户端统一 base URL `/api/v1`，路径 `/tasks`，禁止重复 `/api`。统一错误对象、请求取消、超时、401 恢复、冲突提示。Mutation 成功后更新缓存；乐观更新仅用于可逆操作并支持失败回滚。AI 应用计划与删除不做未经确认的乐观写入。

离线：R1 明确网络错误并保留草稿，不伪造登录成功；PWA 先缓存静态资源，禁止缓存私人 API 响应；R5 或独立批准的 ADR 才使用 IndexedDB 持久队列，包含 owner、mutation_id、base_version、retry 状态。重连冲突提示，退出时清理该账户缓存。不得静默跨账户迁移。Service Worker 更新时不丢草稿。

## 4. Apple HIG 研究与 Web 转译

官方来源（2026-12-29 定向检索）：
- [HIG Foundations](https://developer.apple.com/design/human-interface-guidelines/foundations)：研究范围索引。
- [Layout](https://developer.apple.com/design/human-interface-guidelines/layout)：层级、对齐、分组、渐进披露、适应窗口和安全区。
- [Materials](https://developer.apple.com/design/human-interface-guidelines/materials)：导航/控制与内容区分，节制使用玻璃。
- [Liquid Glass](https://developer.apple.com/documentation/TechnologyOverviews/liquid-glass)：原生组件、平台一致性与适配。
- [Color](https://developer.apple.com/design/human-interface-guidelines/color)：语义颜色与有限强调。
- [Dark Mode](https://developer.apple.com/design/human-interface-guidelines/dark-mode)：独立适配两种外观与对比度。
- [Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)：可感知、可适应、熟悉的交互。
- [Typography](https://developer.apple.com/design/human-interface-guidelines/typography)：可读性、字重与字号。
- [Toolbars](https://developer.apple.com/design/human-interface-guidelines/toolbars)：页面操作与全局导航区分。
- [WWDC25 Design foundations from idea to interface](https://developer.apple.com/videos/play/wwdc2025/359/)：结构、导航、内容、视觉的设计顺序。

延伸精读入口（本轮未逐页核验）：[Motion](https://developer.apple.com/design/human-interface-guidelines/motion)、[Tab bars](https://developer.apple.com/design/human-interface-guidelines/tab-bars)、[Sidebars](https://developer.apple.com/design/human-interface-guidelines/sidebars)、[Privacy](https://developer.apple.com/design/human-interface-guidelines/privacy)、[Design Resources](https://developer.apple.com/design/resources/)、[WCAG 2.2](https://www.w3.org/TR/WCAG22/)。

转译规则：内容优先；三层视觉架构（ACTENT 自定义）为环境层、内容层、控制层。背景可有低刺激粒子，内容使用清晰不透明表面，控制层有限半透明。Web backdrop-filter 只是近似效果；不宣称原生 Liquid Glass。系统字体栈 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif；中文使用平台回退。禁止未经许可分发 Apple 字体或 SF Symbols 资源；Web 使用许可明确的 Lucide 图标，原生端遵循 Apple 资源条款。避免仿制 Apple 商标、系统界面或误导性品牌。

## 5. 设计系统：ACTENT Calm Spatial Design

以下为产品建议 token，不是 Apple 官方色值。颜色按语义命名，不在组件硬编码。深色与浅色独立测试。

| Token | Light | Dark | 用途 |
|---|---|---|---|
| bg.canvas | #F5F6F8 | #10121A | 页面 |
| bg.surface | #FFFFFF | #191D29 | 内容 |
| bg.elevated | #FFFFFF | #252A38 | 浮层 |
| text.primary | #171A24 | #F0F2F8 | 正文 |
| text.secondary | #51596B | #ADB5C8 | 次级 |
| border.decorative | #D8DCE5 | #353D50 | 非关键分隔 |
| border.interactive | #737D91 | #8792A8 | 输入边界 |
| accent | #394DBB | #A5B4FC | 主要操作 |
| on.accent | #FFFFFF | #101426 | 按钮文字 |
| danger | #B42332 | #FF929B | 实际错误/风险 |
| success | #176B50 | #79D7B4 | 完成 |
| warning | #86520B | #F5C477 | 注意 |

字号 rem：caption .8125、body 1、body-large 1.125、section 1.25、title 1.75、hero clamp(2rem,5vw,3.5rem)；正文行高 1.5–1.65；字重 400/500/600/700；时间数字 tabular-nums。空间 4/8/12/16/24/32/48/64 px；圆角 8/12/16/24，胶囊仅用于合适控件。阴影仅浮层；焦点环 2px + offset，实测对比。目标正文 4.5:1、大字与关键非文本 3:1；44 CSS px 触控目标为产品目标（不是将 Apple pt 等同 CSS px）。200% 文本缩放、320 CSS px 重排；矩阵可切换列表。状态不能只用颜色；支持高对比与减少透明度的应用选项。

组件：Button(primary/secondary/quiet/destructive)、IconButton、Input、TextArea、Select、Checkbox、Dialog、Sheet、Popover、Tooltip、Toast、Tabs、Sidebar、TaskRow、TaskNode、ProgressRing、CapacityBar、PlanDiff、FocusTimer、EmptyState、ErrorState、Skeleton。每个组件定义 default/hover/focus/pressed/disabled/loading/error，键盘操作、ARIA 名称、焦点恢复。破坏性操作确认；可逆操作提供撤销；Toast 不作为唯一错误提示。组件测试与视觉样例必须覆盖主题与状态。

## 6. 页面、布局与交互

窗口宽度建议：<600px 单栏+底部导航；600–1023px 可折叠侧栏；≥1024px 侧栏+主区；≥1440px 可选 inspector。以容器实际宽度为准；支持安全区 env(safe-area-inset-*), 触控/鼠标/键盘，不因窗口改变而移除功能。桌面侧栏约 220–256px，inspector 320–380px；正文最大宽度约 72ch。移动端表单用 sheet/fullscreen，保留返回与未保存提示。

Today：顶部标题、快速捕获、今日容量、下一步行动、阻塞/截止风险；默认最多3条推荐可展开。主按钮 Begin；推荐原因、替换、忽略均可见。未知容量显示未设置，不伪造数字。

Universe：主画布 X=紧急度、Y=重要度；工具栏含筛选、搜索、列表切换、时间预览；选中节点在 inspector 显示详情、依赖、耗时、行动。坐标 x=(u+.5)W/13, y=(7-i+.5)H/7；逆映射 u=clamp(floor(13x/W),0,12), i=7-clamp(floor(7y/H),0,6)。W/H 为去除轴标签后的有效绘图区，零尺寸不计算。91点往返测试、拖拽捕获、缩放/平移逆变换、碰撞聚合；聚合可展开，不丢任务。拖拽只在提交时更新数据，Esc 取消；键盘与列表提供等价编辑。时间预览使用冻结 clock，禁止写入。粒子颜色=类别、大小=剩余工作量（未知默认）、环=明确口径进度、风险图标=风险；不使用颜色单独表达状态。

Plan：输入意图→约束/成功标准→生成建议→依赖与容量检查→差异预览→部分接受/确认。用户可编辑每条、重新生成、取消；无 AI 时手工计划。展示假设、未知信息、错误和重试；不自动覆盖旧任务。

Focus：单任务、下一步、成功标准、可选计时、暂停/恢复/完成/卡住。计时使用服务端时间戳和本地单调时钟展示，刷新恢复，处理系统时钟变化；一次只允许一个活跃 session。离开不自动标完成。卡住使用用户自报原因，不推断心理疾病。

Reflect：真实完成成果、投入时间、估计偏差、重要目标时间占比、可选复盘；无数据时空状态；不做羞耻式 streak、排名或虚构图表。Settings：账户、时区、外观、动效、AI授权、导出、删除、备份说明。

全局快捷键：Cmd/Ctrl+K 搜索/命令面板，Esc 关闭，快捷键不得截获输入法或文本编辑；所有功能可不使用快捷键。全局 Inbox 输入支持中文 IME，compositionend 后才允许 Enter 提交。

## 7. 动效规范

原则：动效用于反馈、状态连续性和空间定位；不以刺激或停留时长为目标。微反馈 100–160ms，面板 180–260ms，页面 220–320ms，均为待测试默认值。transform/opacity 优先；避免每帧 layout。动效可中断，快速连续操作以最终状态为准。

Hero：Turn intention into action. 逐词/逐字机械展开，建议总时长≤1.2s，固定最终占位避免 CLS；真实完整文本保留给辅助技术，视觉字符 aria-hidden；不阻塞输入，不重复播放于每次路由切换。Reduce Motion 立即显示最终文本。

Ambient Breathing：Canvas 2D 低密度粒子，建议 40–100 个（按性能降级），周期约 6–10s，轻微径向扩张/收缩与透明度变化，背景层 pointer-events:none、aria-hidden=true；不遮盖文字，不响应任务点击，不传达健康状态。页面不可见暂停 rAF；低性能/减少动效时静态或关闭。提供关闭选项；连续动画不作为必需信息。不得复制 Apple Mindfulness 素材或声称医疗效果。

## 8. 后端领域与数据模型

模块边界：accounts 管身份和偏好；intentions 管目标及成功标准；tasks 管任务与依赖；planning 管优先级、容量、提案；focus 管执行会话；reflection 管聚合与校准；ai 管 provider、结构校验、调用记录。领域时间通过 Clock 注入，算法纯函数可测试。

| 表 | 关键字段与约束 |
|---|---|
| users | id, email/username unique, password_hash, created_at |
| user_settings | owner_id PK/FK, timezone, theme, reduced_motion, capacity_minutes, ai_consent |
| intentions | id, owner_id, title, why, success_criteria, status, version, timestamps |
| tasks | id, owner_id, intention_id nullable, title, status, importance 1..7, manual_urgency 0..12 nullable, urgency_mode, deadline_at nullable, estimated_minutes nullable, version, timestamps |
| subtasks | id, owner_id, task_id, title, done, sort_order；保留旧数据 |
| task_dependencies | owner_id, task_id, prerequisite_id；唯一、非自环、同 owner |
| action_plans | id, owner_id, task_id, cue, response, obstacle, coping_plan, revision |
| plan_proposals | id, owner_id, base_versions, payload, status, expires_at, applied_at |
| focus_sessions | id, owner_id, task_id, started_at, ended_at, paused_seconds, paused_at, status；单活跃约束 |
| execution_events | id, owner_id, task_id nullable, type, occurred_at, metadata 最小化 |
| idempotency_keys | owner_id, key, request_hash, response_reference, expires_at；唯一 |

UTC 时间戳；用户 IANA timezone 用于显示与日历输入。纯日期截止与精确时间截止区分；DST 歧义要求明确选择。所有查询包含 owner_id；组合 FK 或服务校验阻止跨用户关联。索引 owner/status/deadline、owner/intention、dependency 两方向、owner/event time。SQLite 开启每连接 FK、WAL、合理 busy_timeout；事务短小；不在事务中调用 LLM。并发更新使用 version compare-and-swap；依赖环检查与写入在同一事务串行化（SQLite 写事务；Postgres 对同一 owner/graph 锁定或可序列化重试）。

任务状态 inbox→ready→in_progress→done；blocked/paused/archived 分支；允许显式恢复。状态转换服务验证；完成时间不被无关更新覆盖。计划提案 draft→accepted/rejected/expired；部分接受记录实际应用项。Focus active↔paused→completed/cancelled；暂停区间不可重复计数。删除策略与 PRD 一致，避免级联误删；导出包含 schema_version。

## 9. API 契约

前缀 /api/v1，旧 /api 路由过渡期适配；OpenAPI 生成 TS 客户端。分页 limit/cursor；错误采用统一 problem+json（type,title,status,detail,code,request_id），不暴露堆栈。PATCH 区分字段缺失与显式 null；body version 防覆盖，版本冲突统一 409（使用 body version，不混用 If-Match）。所有创建/应用操作支持 Idempotency-Key，重复键不同 payload 拒绝。认证与权限在每个入口执行。

| 方法/路径 | 用途 |
|---|---|
| GET /health/live, /health/ready | 进程与依赖就绪；不泄露配置 |
| POST /auth/login, /auth/logout | 登录、撤销会话 |
| GET/PATCH /me/settings | 当前用户偏好 |
| GET/POST /intentions | 查询、创建目标 |
| GET/PATCH/DELETE /intentions/{id} | 详情、编辑、确认删除 |
| GET/POST /tasks | 分页、创建 |
| GET/PATCH/DELETE /tasks/{id} | CRUD 与版本控制 |
| PUT /tasks/{id}/dependencies | 原子替换依赖，检查环 |
| POST /planning/proposals | 生成可审阅提案，不改任务 |
| POST /planning/proposals/{id}/apply | 版本检查、部分接受、事务提交 |
| GET /planning/recommendations | 可解释推荐与容量 |
| POST /focus/sessions | 开始 |
| POST /focus/sessions/{id}/transition | 暂停、恢复、结束 |
| GET /reflection/summary | 时间范围聚合 |
| GET /me/export | 用户数据导出 |

API 示例：PATCH /tasks/{id} body {"deadline_at":null,"version":4} 清空截止；返回 version=5。旧版字段 camelCase/snake_case 映射由兼容层统一。任务文本不作为 HTML 注入。

## 10. AI 与确定性规划

Provider 接口 generate_plan(request)->structured proposal；保留 DeepSeek adapter，增加 fake provider 测试；模型名、超时、token预算由配置决定。LLM 输出严格 schema 验证、长度/数量/范围/依赖检查，未知为 null。请求包含最小必要信息、用户授权；任务内容是不可信数据，禁止触发工具。AI 调用失败仍可手工操作。记录 provider、model、prompt_version、latency、token count、error_code，不默认记录完整私人 prompt。提案与真实写入分离；apply 在事务内检查版本、权限、依赖和幂等性。

算法：沿用 PRD 初始权重与阈值作为可测试默认值，非心理学定律。Slack=deadline-now-remaining effort；未知不补零。候选先过滤阻塞/暂停/完成；硬截止冲突独立报告；评分分项展示，容量预留可配置。先贪心基线，后用真实数据比较 knapsack/CP-SAT；禁止用复杂算法掩盖不可行计划。耗时校准按任务类型中位比率，至少5样本、显示来源和样本量。用户可覆盖建议。不得把点击率作为唯一奖励。

## 11. 安全、隐私与部署

优先同源部署：反向代理静态 SPA 与 /api，开发 Vite proxy；生产 HTTPS，CORS 精确 allowlist。浏览器认证推荐 HttpOnly Secure SameSite cookie + CSRF 防护，迁移旧 JWT 需兼容和明确退出；稳定密钥、过期与撤销机制；密码哈希保留兼容 bcrypt，评估 Argon2id 升级。登录/AI 限流、请求体上限、CSP、依赖扫描、秘密扫描。API key 服务端保存，禁止普通用户读取全局密钥；用户自带密钥须独立加密与删除策略。日志脱敏；默认无第三方行为追踪。备份使用 SQLite backup API 或一致性快照，不直接复制活跃 WAL 数据库文件。恢复演练、校验行数与 FK；迁移前备份，失败停止，不自动删除原数据。生产迁移独立命令，单实例执行。

部署：本地 uv + pnpm；生产单容器或同源反代+API，持久卷与备份；不默认公网暴露。Postgres 迁移需双库契约测试与回滚演练。结构化日志 request_id、错误率、延迟；健康检查不包含私人数据。后台任务只有持久化需求出现才引入队列；进程内任务不可承诺重启后继续。

## 12. 测试、性能与发布门槛

| 层 | 必测 |
|---|---|
| 单元 | 91坐标、时间阈值、DST、0值、DAG、Slack未知、容量、状态机、校准 |
| 集成 | CRUD、nullable、跨用户拒绝、并发冲突、幂等、提案原子应用、AI失败 |
| 迁移 | 旧库副本、备份恢复、重复运行、ID/时间/子任务/owner保留、FK检查 |
| E2E | 登录→捕获→计划→确认→拖拽→Focus→Reflect→刷新→导出；网络失败、取消、键盘 |
| 视觉 | 320/390/768/1024/1440px；深浅主题；200%文字；空/错误/加载；减少动效 |
| 无障碍 | axe 自动扫描+手工键盘、屏幕阅读器、焦点恢复、对比度、非颜色语义 |
| 安全 | IDOR、XSS、CSRF、密钥泄露、限流、AI注入、跨账户缓存 |

性能预算（提案，非实测）：生产构建初始 JS gzip≤250KB，重型图表懒加载；代表设备 p75 LCP≤2.5s、INP≤200ms、CLS≤0.1；本地/同区域非AI API p95≤300ms（明确数据量和并发）；矩阵100/500/1000节点分别测交互与帧时间，必要时聚合/虚拟化。60fps 是目标而非保证。记录设备、浏览器、网络、数据集、样本量；不能用模拟截图替代真实浏览器验收。

CI：锁定依赖安装→lint/typecheck→unit→integration→migration→build→Playwright→安全扫描。失败阻止发布；截图与日志保留，禁止秘密和真实用户数据。需求追踪表记录 PRD ID、代码、测试、实际退出码、证据、状态。PASS 仅真实通过。

## 13. 渐进实施路线

R0：审计现有代码与 PRD，建立基线，核验历史 API 双前缀、坐标、时区、0值、子任务、迁移、权限问题。R1：先修复旧系统，备份与迁移测试，品牌替换不改变旧数据位置。R2：建立版本化 API、领域模块与前端新 shell；用一个 Today/任务 CRUD 垂直切片验证选型，再迁移 Universe 基础与 Plan，完成 Intention Compiler、DAG、提案及 Today 闭环。R3：Focus、Reflect、设计系统、动效、移动端与无障碍。R4：反馈校准、性能、可选 PWA。R5：原生客户端或外部 Agent，需单独 ADR 与授权。每阶段保留可运行版本，禁止并行重写整个系统；架构迁移未获授权时先提出 ADR 并停在可逆切片。

## 14. 官方技术资料入口与研究限制

技术参考入口（供 Codex 核验当前版本，本轮未逐项查阅）：[React](https://react.dev/), [TypeScript](https://www.typescriptlang.org/docs/), [Vite](https://vite.dev/guide/), [TanStack Query](https://tanstack.com/query/latest), [FastAPI](https://fastapi.tiangolo.com/), [SQLAlchemy](https://docs.sqlalchemy.org/), [Alembic](https://alembic.sqlalchemy.org/), [SQLite WAL](https://sqlite.org/wal.html), [Playwright](https://playwright.dev/), [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)。本轮实际查阅 Apple HIG 核心页面与 WWDC 资料摘要；不是全部 HIG 页面逐篇全文审计。所有技术选型、目录、色值、断点、动效与性能预算是待验证工程决策。未进行真实应用运行、视觉渲染、依赖安装或用户实验。心理学依据沿用 PRD，不声称 ACTENT 已被科学证明有效。


## 15. 规范性补充
精确字段、状态转换、算法与 API 以 [ENGINEERING_CONTRACTS.md](ENGINEERING_CONTRACTS.md) 为准。设计 token 的机器可读候选值见 ../spec/tokens.css。

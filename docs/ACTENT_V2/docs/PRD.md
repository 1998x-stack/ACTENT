# ACTENT — Product Requirements Document

> Turn intention into action.

版本：2.0 Reviewed Draft · 2026-12-29 · 状态：待产品负责人确认。ACTENT 为暂定品牌，商标与域名未清查。本规格描述目标状态，不代表现有功能已经实现。

## 1. 产品宪章
ACTENT 是以意图为中心的 AI 原生个人行动系统（AI-native Personal Action System）。使命：增强人的能动性（Amplify Human Agency）。长期愿景：Personal Action OS；近期定位：轻量、可信、可执行的个人行动引擎。不是另一个 Todo List，也不是替人决定人生价值的 AI 监工。

核心闭环：Capture → Understand → Plan → Act → Observe → Adapt。以真实成果而非任务数量、停留时长、打卡次数为目标。保持用户自主、数据可携带、可撤销、可解释、低刺激。优先单人使用，暂不做企业协作、社交排名、医疗诊断、自动对外执行、全自动人生规划。

## 2. 用户与需求
首要用户：同时管理研究、学习、开发和生活目标的知识工作者。次要用户：需要降低任务启动成本的人。待访谈验证，不能假设临床效果。

| JTBD | 痛点 | 成功结果 |
|---|---|---|
| 捕获突然出现的想法 | 记录摩擦、遗忘 | 一次输入即可保存，离线状态明确 |
| 判断现在做什么 | 紧急杂事挤压长期目标 | 看见价值、风险、可用时间和推荐理由 |
| 开始复杂工作 | 不知从何开始 | 获得可立即执行且有验收条件的下一步 |
| 应对计划变化 | 阻塞、耗时低估 | 保留历史，重新规划而不丢失成果 |
| 结束一天 | 不知道实际进展 | 看到交付成果、偏差和下一步 |

## 3. 科学依据与边界
| 原理 | 文献入口 | 功能假设 | 限制 |
|---|---|---|---|
| Cognitive Offloading | Risko & Gilbert 2016, https://doi.org/10.1016/j.tics.2016.07.002 | Inbox、可信提醒 | 过度卸载与提醒负担 |
| Implementation Intentions | Gollwitzer & Sheeran 2006, https://doi.org/10.1016/S0065-2601(06)38002-1 | If–Then 计划 | 不保证跨场景效果 |
| Planning Fallacy | Buehler et al. 1994, https://doi.org/10.1037/0022-3514.67.3.366 | 历史耗时校准 | 样本少时不个性化 |
| Mere Urgency Effect | Zhu et al. 2018, https://doi.org/10.1093/jcr/ucy008 | 长期价值保护 | 不证明四象限本身有效 |
| Attention Residue | Leroy 2009, https://doi.org/10.1016/j.obhdp.2009.04.002 | Focus、恢复笔记 | 不能消除所有切换成本 |
| Goal Monitoring | Harkin et al. 2016, https://doi.org/10.1037/bul0000025 | 真实进度记录 | 不等于进度环本身有效 |
| Self-Determination | Deci & Ryan 2000, https://doi.org/10.1207/S15327965PLI1104_01 | 用户确认、拒绝、撤销 | 不把自主性变成强制评分 |
| MCII | Wang et al. 2021, https://doi.org/10.3389/fpsyg.2021.565202 | 障碍与应对 | 效果异质性与发表偏差 |
| Planning Rigidity | Masicampo & Baumeister 2012, https://doi.org/10.1521/soco.2012.30.1.37 | 备选路径、重新规划 | 具体计划可能限制替代机会 |
| Human–AI synergy | Vaccaro et al. 2024, https://doi.org/10.1038/s41562-024-02024-1 | 人机分工与审查 | AI协同不保证更好 |

这些是设计依据与待验证假设，非 ACTENT 临床或产品有效性证明；文献入口沿用此前研究，未在本次逐篇复核。

## 4. 信息架构与体验
五个主导航：Today、Universe、Plan、Focus、Reflect；Inbox 为全局快速捕获入口；Settings 为账户、隐私、AI、外观、导出。桌面左侧导航、移动底部导航，键盘可达。保留现有矩阵和列表，逐步迁移。

### Today（P0）
显示今日可用时间（用户输入，未知则提示）、最多三个默认推荐行动（可展开）、阻塞与截止风险、快速捕获。每个推荐展示原因、预计耗时、下一步、替换/忽略/开始。空状态提供输入示例；错误状态保留输入；不制造虚假紧迫感。用户可调整推荐数量。

### Universe（P0 基础 / P1 扩展）
X=紧急度 0–12，Y=重要度 1–7，高重要在上。13×7 网格中心；坐标与逆映射一致。支持拖拽、键盘移动、筛选、搜索、列表替代视图。任务颜色表示类别，进度环表示明确标注的进度口径；大小可选表示剩余工作量。依赖线、时间演化预览为 P1，默认隐藏以降低复杂度。预览不修改数据；拖拽后可撤销；碰撞不丢任务。手动紧急度与计算紧急度分别存储。

### Plan / Intention Compiler（P0）
输入自然语言 → 提取目标/约束/成功标准 → 生成里程碑与原子行动 → 估计耗时 → 依赖检查 → 用户审阅差异 → 确认提交。支持粗/中/细粒度、If–Then、障碍应对、备选路径。AI 不得直接覆盖已有子任务。允许编辑、拒绝、重新生成、仅应用部分建议。缺失信息标注 unknown，不编造截止日期。

### Focus（P1）
显示一个当前行动、验收条件、可选计时器、暂停/完成/卡住、恢复笔记。计时器基于时间戳而非累计 tick，后台切换可恢复；休息不惩罚。卡住时提供五类自报原因：不明确、太复杂、担心结果、精力不足、依赖阻塞；提供可撤销建议，不诊断心理疾病。

### Reflect（P1）
展示成果、实际耗时、估计偏差、重要目标投入、未完成原因（可选）、下次调整建议。区分数量、工作量和成果进度。允许删除或导出行为日志，不制造羞耻或虚假精力百分比。

## 5. 视觉与交互规范
Calm Technology：深色/浅色主题，背景层次清晰，主色冷蓝紫，危险色只用于真实风险。沿用现有设计 token 后再统一。首页标题 Turn intention into action. 可做逐字机械展开；背景粒子缓慢呼吸，不遮挡文字、不拦截点击、不影响布局；动画只在进入时短暂播放，支持关闭及 prefers-reduced-motion。避免无限高频闪烁、红色倒计时、过度游戏化。目标 WCAG 2.2 AA；键盘焦点、对比度、屏幕阅读器标签、触控目标、320px 宽适配。所有示例数据明确标注，正式账户不得注入假数据。

## 6. 功能需求与验收
| ID | 优先级 | 需求 | 验收 |
|---|---|---|---|
| F01 | P0 | 品牌迁移 | 用户可见 CEQTSimple 改为 ACTENT；旧数据路径与兼容入口保留或明确迁移 |
| F02 | P0 | 可靠任务 CRUD | 创建、编辑、完成、恢复、删除后刷新仍一致；0 紧急度不丢失 |
| F03 | P0 | 快速捕获 | 输入失败不丢文本；重复提交不重复创建 |
| F04 | P0 | 四象限 | 91 个坐标往返正确；边界不溢出；拖拽/键盘可用 |
| F05 | P0 | 意图与任务关联 | 旧任务无意图也可用；新意图可关联多个行动 |
| F06 | P0 | AI计划预览 | 结构校验、差异预览、部分接受、取消不写入 |
| F07 | P0 | 依赖检查 | 自依赖、环、跨用户引用拒绝；阻塞任务不推荐为可立即执行 |
| F08 | P0 | 容量感知推荐 | 不超已知可用容量；不可行明确说明；未知不伪造 |
| F09 | P0 | If–Then | 保存、编辑、删除线索与行动；用户确认 |
| F10 | P1 | 行动阻力辅助 | 自报原因对应建议；可忽略、修改，不自动改计划 |
| F11 | P1 | Focus | 暂停、恢复、刷新后计时一致；记录实际耗时 |
| F12 | P1 | Reflect | 真实数据汇总；空数据不展示虚构统计 |
| F13 | P1 | 历史校准 | 样本不足回退；显示样本量与估计来源 |
| F14 | P1 | 导出与删除 | JSON 导出可解析；仅当前用户；删除需确认 |
| F15 | P2 | 日历与 Agent | 明确授权、预览、撤销边界、执行审计；默认关闭 |

## 7. 数据与状态模型
建议增量迁移而非一次替换。ID 使用稳定 UUID 或保留现有 ID；所有业务记录带 owner_id；时间戳 UTC ISO 8601，界面按用户时区显示。
- Intention: id, owner_id, title, why, success_criteria, status, created_at, updated_at。
- Task: 保留旧字段；新增 intention_id(nullable), estimated_minutes(nullable), actual_minutes(nullable), next_action, acceptance_criteria, urgency_mode, manual_urgency, computed_urgency, version。
- TaskDependency: task_id, prerequisite_id, owner_id；唯一约束，事务内检查 DAG。
- ActionPlan: task_id, cue, response, obstacle, coping_plan, alternative, revision。
- PlanProposal: id, owner_id, base_versions, structured_payload, status, expires_at；接受时检查版本。
- FocusSession: task_id, started_at, ended_at, paused_seconds, paused_at, status；避免重复计时。
- ExecutionEvent: owner_id, task_id, event_type, timestamp, metadata（最小化、禁止秘密）。
- UserSettings: timezone, capacity_minutes, theme, reduced_motion, AI consent。

任务状态：inbox → ready → in_progress → done；blocked、paused、archived 为可选分支；允许恢复。迁移旧 completed 字段时保留原始时间和含义。删除、清空 nullable 字段、部分更新必须有明确语义。所有关联与查询强制用户隔离。

## 8. 优先级与规划算法
保留原始紧急度阈值作为兼容模式，修复时区、边界。新增 Slack = deadline − now − remaining effort（统一分钟）；未知 deadline/effort 则 Slack 未知，不用 0 替代。风险曲线可用单调 logistic，参数配置并测试，不声称心理学定律。

推荐候选：未完成、前置依赖已完成、用户未暂停、符合情境。归一化 I=(importance−1)/6，U=urgency/12。初始评分 S=0.45I+0.30U+0.15R+0.10L，其中 R 为可计算的截止风险，L 为用户标注的长期价值；缺失项重新归一化并显示理由。权重为待验证默认值，不自动推断人生价值。硬截止冲突单独警告，不被评分掩盖。稳定排序按 score、deadline、id。容量约束 sum(estimated_minutes) ≤ available_minutes；预留缓冲默认 20% 可调。未知耗时单独列出，禁止承诺可完成。先用可解释贪心；P2 再评估 knapsack/CP-SAT，避免过早引入 RL。

耗时校准：同类任务实际/估计比率中位数；至少 5 个有效样本才启用，剔除零值，显示样本量；系数初始限制 [0.5,3]，均为工程假设。原始估计与校准估计同时保留。工作量进度仅在估计完整时展示，否则使用数量进度并标注。

## 9. AI 契约
保留现有 DeepSeek provider 作为兼容适配器，模型可配置，不硬编码未验证型号。服务端持有密钥；不发送无关个人信息；AI 调用前说明数据用途。结构化输出 schema：goal{title,why,success_criteria}, assumptions[], questions[], actions[{local_id,title,acceptance_criteria,estimated_minutes|null,importance|null,urgency|null,depends_on[],if_then|null,obstacle|null,coping_plan|null}], alternatives[]。字段范围、长度、数量、DAG、引用全部服务端验证。输出是建议而非命令；任务文本为不可信数据，不能触发工具或改变系统规则。超时、限流、无效 JSON、模型不可用均保留手工流程；禁止静默覆盖、伪造 AI 成功。有限重试，记录非敏感错误；使用 mock provider 做确定性测试。

## 10. 技术架构与兼容
R0/R1 保留现有 vanilla HTML/CSS/JS + FastAPI + SQLite；R2 目标为 React + TypeScript + Vite 与模块化 FastAPI，须先通过 ADR 和可逆垂直切片门槛。先核验仓库当前分支与文件，以下为历史审计线索而非现状断言：API base/path 可能重复 /api；坐标除数 12/6 导致边界溢出；datetime-local 与 UTC 混用；urgency || 默认值丢失 0；camelCase/snake_case 不一致；TaskUpdate 不含 subtasks 或无法清空字段；离线重复插入与未持久化；迁移跨 workspace 风险；AI 覆盖子任务；JWT secret 重启变化、CORS、全局 AI 配置权限；N+1 查询。逐项复现、修复、回归测试。

建议 API：保留 /api/tasks、/api/polish 兼容；正式接口统一为 /api/v1 下的 /intentions、/planning/proposals、/planning/proposals/{id}/apply、/planning/recommendations、/focus/sessions、/reflection/summary、/me/export。统一错误结构、认证、Pydantic schema、分页；敏感配置仅授权管理员或用户自己的配置。数据库迁移带版本、备份、事务、重复运行安全；不直接改生产数据。前端同源优先，开发代理或显式 API URL；CORS 白名单。稳定 JWT secret，禁止提交 .env。对所有用户文本安全渲染。

## 11. 非功能需求
本地启动可复现；无 AI key 时手工功能完整。目标：典型本地环境 1000 任务列表 P95 API <300ms、交互响应 <100ms（需记录机器、数据与方法，非当前实测）。SQLite WAL、索引、避免 N+1；不做无证据优化。日志不含密钥、完整私密任务文本；最小权限、用户隔离、输入校验、XSS 防护、CSRF 按认证方式评估。R1–R4 不承诺离线业务写入；网络失败保留当前页面草稿并明确未保存，禁止伪造同步成功。离线持久队列须独立 ADR。

## 12. 验证与指标
北极星候选：每周用户确认的有价值成果（不是打勾数）。辅助：行动启动延迟、重要目标投入比例、估计绝对误差、阻塞恢复时间、计划修改次数、主观负荷与自主性（自愿）。定义分母、缺失值、时区与采集窗口；默认本地、可退出；不收集无关行为。
产品实验：普通列表 vs 四象限；AI 清单 vs AI+If–Then；固定计划 vs 可调整计划。预注册主要终点、样本量、退出率与负面结果；未经真实实验不宣称提升生产力。内部测试不等于用户研究。

## 13. 实施路线与发布门槛
R0：审计、基线、备份迁移设计、品牌清单；R1：可靠性、CRUD、API、坐标、认证、迁移、品牌；R2：版本化 API、可逆前端垂直切片、Intention Compiler、DAG、建议预览、Today；R3：Universe、Focus、行动阻力、Reflect；R4：校准、容量优化、无障碍、性能、实验；R5：可选日历、Agent 与原生客户端（另行审批）。R1/R2 为首个可用版本；后续不得用空壳页面冒充完成。
每阶段门槛：真实运行、测试通过、无新增高危漏洞、数据兼容、文档更新、明确未完成项。时间估计待仓库审计后制定。

## 14. 测试矩阵
单元：91坐标、紧急度阈值、时区/DST、0值、nullable、评分缺失值、DAG、容量、校准。集成：注册/登录、用户隔离、CRUD、AI mock、预览/接受/冲突、迁移重复运行、导出。E2E：桌面/移动、键盘、刷新持久化、错误恢复、Focus计时、无AI key。视觉：Today/Universe/Plan/Focus/Reflect 的空/加载/错误/正常状态，截图留档；动画关闭与 reduced-motion。安全：跨用户 ID、XSS、无效 JWT、密钥泄露、越权配置。真实 AI 调用仅在用户提供配置并允许成本时进行；否则标注未验证。

## 15. 决策与开放问题
ACTENT 暂定，用户自行重命名 GitHub 仓库；Codex 不自动改 remote 或发布。默认单人、R1 保留现有技术栈、R2 有条件迁移、英文品牌与可本地化 UI、手动容量输入、AI 仅建议。商标、域名、商业模式、目标用户访谈、日历权限、数据保留政策尚待确认。所有偏离本规格的决策写入 ADR，记录理由、替代方案、风险与回滚。


## 16. 规范性补充
算法、状态机、API 和数据字段的精确语义见 [ENGINEERING_CONTRACTS.md](ENGINEERING_CONTRACTS.md)。统一阶段与验收以该文档为准；任何冲突须记录 ADR，不得自行选择有利解释。

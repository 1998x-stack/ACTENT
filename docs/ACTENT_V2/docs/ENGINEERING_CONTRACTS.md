# ACTENT V2 — 规范性工程合同

## 1. 统一里程碑
R0 审计与基线；R1 旧系统可靠性、品牌及数据兼容；R2 可逆 React/版本化 API 垂直切片（ADR 批准后）、Today、Universe 基础、意图、DAG、AI 提案、If–Then、容量；R3 Universe 扩展、Focus、Reflect、障碍辅助、动效；R4 校准、性能、导出与可选静态 PWA；R5 原生、日历、Agent、离线写入专项审批。R2 为首个新产品发布门槛。迁移未获批准时继续旧栈实现可逆功能，不阻塞无关工作。

## 2. API 与并发
正式前缀 /api/v1；旧 /api/tasks、/api/polish 通过适配器保留原语义。禁止双前缀。新 API 路径以架构文档第9节为准。新增 GET/PUT/DELETE /tasks/{id}/action-plan，GET /planning/proposals/{id}，POST /planning/proposals/{id}/reject，POST /auth/register（仅在允许注册时）。PATCH 使用 body version，缺失字段不修改，显式 null 清空可空字段；版本不符 409，验证错误 422，未认证 401，其他用户对象 404。错误 problem+json 包含 code/request_id。列表 cursor 不透明，绑定 owner/filter/sort；默认 limit 50，上限 200；排序稳定。创建和提案应用使用 owner+route+Idempotency-Key 唯一键，规范化请求哈希不同返回409；成功响应与业务写入同事务保存；保留至少24小时（待负载验证）。

## 3. 数据与不变量
所有业务记录 owner_id 非空；跨用户引用禁止；保留旧 ID、原始时间、分类、工作区及子任务。旧 workspace 语义须审计，不能将不同 workspace 无条件合并。任务补充 next_action、acceptance_criteria、category、long_term_value（0..1 或 null）、estimated_minutes（正整数或 null）、remaining_minutes（非负或 null）、actual_minutes（由会话汇总或明确人工记录，禁止双计）、manual_urgency（0..12 或 null）、computed_urgency（派生值）、urgency_mode（manual/auto）、deadline_kind（none/date/instant）、deadline_date、deadline_at、version、completed_at。date 截止按用户时区次日零点排他边界；instant 必须含 offset；无截止不推断紧急度。历史时间歧义保留原值并报告，不猜测时区。Intention 与 Task 均有 version；ActionPlan 增加 alternative；PlanProposal 使用 base_versions 映射及 payload_hash。FocusSession 包含 paused_at；执行事件为审计记录，不是任意重放命令。删除意图默认解除关联而非删除任务；删除任务前列出依赖影响并确认；账户删除另行设计与批准。日志删除与导出范围须明确。

## 4. 状态机
Task: inbox→ready；ready→in_progress/paused/blocked/done；in_progress→paused/blocked/done；paused/blocked→ready（依赖满足才 ready）；done→ready（显式恢复并清除当前 completed_at，历史事件保留）；任意非 archived→archived，恢复需确认目标状态。依赖未完成即不可推荐，状态与派生阻塞分开。Focus: active→paused/completed/cancelled；paused→active/completed/cancelled；终态不可再次结束。暂停记录 paused_at，恢复或结束时累计暂停差值；实际时长=max(0,end-start-paused_seconds)，时钟异常记录并允许人工校正。每 owner 最多一个 active 或 paused 会话；重复请求幂等。

## 5. AI 提案
生成阶段不改业务任务；保存 proposal 及 base_versions。输出 local_id 唯一，依赖只引用合法 local_id 或显式允许的同 owner 现有任务；最大行动数100、文本单字段2000字符为初始防护预算。接受子集必须包含所有新建前置节点，缺失则返回422并展示缺失项，不静默补建。应用前重新校验权限、版本、环、范围、过期及 payload_hash；任一失败整批回滚。部分接受后提案进入 accepted 终态，剩余项需新提案；记录已接受 ID。AI 不可直接执行工具，未知用 null，不把模型置信度当概率。真实外部调用须有授权与预算。

## 6. 确定性算法
坐标 x=(u+.5)W/13, y=(7-i+.5)H/7；逆映射 floor 后 clamp；W/H>0，输入有限。保留旧紧急度阈值及严格大于边界，R0 复现后固定回归测试。自动紧急度无截止为 null；手动0合法。Slack 分钟=deadline-now-remaining_minutes；风险 R=1/(1+exp(clamp(slack/60,-60,60)))，60分钟是待验证工程参数。I=(importance-1)/6，U=urgency/12；L 由用户输入。S 为可用项加权平均，权重 I=.45,U=.30,R=.15,L=.10；缺失项排除并重归一化。按 score 降序、截止升序（未知最后）、ID 升序。容量 floor(available_minutes*(1-buffer))，默认 buffer=.2；未知耗时不进入承诺计划，零剩余需确认完成；贪心逐项放入可容纳任务，跳过超容量项。硬截止不可行单独报告，不声称贪心最优。校准用同类有效样本 actual/estimate 中位数，至少5个，限制[.5,3]，保留原始估计；不将未完成样本视作完整耗时。参考实现见 spec/reference_algorithms.py。

## 7. 验收与安全
R1 前必须隔离数据库、备份恢复、旧数据行数/ID/owner/子任务校验。R2 前 ADR 明确认证迁移；若 cookie 使用 HttpOnly、Secure（生产 HTTPS）、SameSite 与 CSRF 防护；旧 JWT 不静默延长。缓存按账户隔离。API schema 生成 TS 客户端，CI 检查漂移。任何生产迁移、外部调用、远端改名/push、部署均需授权。所有性能目标为预算，必须记录环境与样本。未执行测试标 NOT_RUN，失败 FAIL，不能以静态检查替代运行。

## 智医链 · 系统测试方案与执行报告框架

版本: 1.0
日期: 2025-12-30

目标：为基于 Vue 3 + FastAPI 的“智医链·全息健康助手”项目制定系统测试方案（含测试任务清单、详细测试用例骨架、环境配置与执行/记录模板），覆盖五个核心功能模块，并生成执行报告框架以便记录测试结果与缺陷。

---

### 一、测试范围
覆盖五个核心功能模块：

1. 健康驾驶舱（ECharts 数据可视化）
2. 实时健康监控（WebSocket / Pinia 状态管理）
3. 智能问答（LangChain + Qwen:7B 对话系统）
4. 管理知识库（Faiss 向量检索）
5. 个人健康档案管理（SQLite CRUD 操作）

每一模块包括功能正常性、性能/延迟、边界/异常、容错与安全/权限检查。

---

### 二、测试环境配置

前端测试环境：

- 浏览器：Chrome 最新稳定版（推荐）
- Vue DevTools 6.5.0
- 屏幕分辨率/视口：1920x1080（桌面），375x812（移动）
- 可选：Node 18+, npm 或 pnpm，运行 `npm run dev` 启动前端

后端测试环境：

- Python 3.9+，推荐 3.10
- FastAPI 0.95+
- SQLite（测试使用内存 db 或独立测试文件）
- 依赖安装：在 `backend` 目录运行 `pip install -r requirements.txt`
- 启动：`python app.py`（开发模式）

服务/第三方（测试替代或 Mock）：

- Embedding/LLM：优先使用本地或受控测试模型（若不可用，使用 Mock 服务或开关模拟响应）
- Faiss：本地文件 `faiss_db/`（测试可准备小量示例数据）

---

### 三、测试任务清单（按模块）

（每项为独立测试任务，建议分配到 CICD 或测试工程师）

- Health Cockpit（ECharts）
  - TC-HC-01: 页面加载与组件渲染（`frontend/src/views/ClyHealthDashboard.vue`）
  - TC-HC-02: ECharts 渲染正确性（数据与图表一致性）
  - TC-HC-03: 响应式布局 / 不同分辨率检查
  - TC-HC-04: 数据异常（空数据 / 极端值）展示与提示
  - TC-HC-05: 性能（首屏渲染时间、数据量放大测试）

- Real-time Monitor（WebSocket / Pinia）
  - TC-RT-01: 设备连接/断开流程（`WearableHealthMonitor.vue` + `stores/wearableStore`）
  - TC-RT-02: 数据流驱动图表更新稳定性（每秒数据、突增情况）
  - TC-RT-03: store 状态一致性（刷新/切换页面后状态持久化或恢复）
  - TC-RT-04: 导出/下载功能（CSV 导出正确性）
  - TC-RT-05: 离线/网络断连恢复策略

- Smart QA（LangChain + Qwen:7B）
  - TC-QA-01: 登录鉴权后可提问（`SmartQARoom.vue`）
  - TC-QA-02: SSE 流式响应解析（EVIDENCE_JSON 与 ANSWER_START 流）
  - TC-QA-03: 证据显示与引用（evidence 列表准确性）
  - TC-QA-04: 嵌入可视化数据（PCA / 直方图）绘制与类型兼容
  - TC-QA-05: LLM 不可用时回退策略与提示
  - TC-QA-06: 并发问答压力测试（并发会话数、延迟）

- Knowledge Base（Faiss）
  - TC-KB-01: 上传文档并生成向量（`/api/documents/upload`）
  - TC-KB-02: 切片查看（`/api/documents/{source}/chunks`）
  - TC-KB-03: 检索准确性（`search_with_evidence` 返回 top-k，score 计算方式验证）
  - TC-KB-04: 删除文档并重建索引流程（删除后检索结果消失）
  - TC-KB-05: 索引恢复与备份策略验证

- Personal Health Records（SQLite CRUD）
  - TC-PHR-01: 创建/读取/更新/删除记录（接口和 UI 流程）
  - TC-PHR-02: 并发写入（事务完整性）
  - TC-PHR-03: 数据迁移与备份恢复（导出/导入）
  - TC-PHR-04: 授权边界（只有用户能访问其 PHR）

每个测试任务下应包含：前置条件、测试步骤、预期结果、实际结果记录、是否通过、严重度、附件（日志/截图）。

---

### 四、详细测试用例模板（通用，放入每项 TC 下）

```
- 用例ID: TC-<模块>-NN
- 名称: <简短描述>
- 前置条件: (例如：用户已登录；后端已启动；Faiss 索引包含示例数据)
- 步骤:
  1. 打开 <页面或调用接口>
  2. 执行操作 X
  3. 观察 Y
- 期望结果: <明确可断言的条件>
- 实际结果: <测试执行时填写>
- 结果: Pass / Fail
- 严重度: Critical / Major / Minor
- 备注/复现截图/日志: <路径或链接>
```

---

### 五、测试数据与准备

- 前端：准备不同大小的伪数据集（仪表盘、心率历史、设备数据流）
- 后端：提供两套配置
  1. 本地测试（内存 SQLite，示例 Faiss 索引文件在 `faiss_db/`）
  2. 集成测试（真实文件上传、向量化）
- Mock：在 CI 中对 LLM/Embedding 做 stub（避免外部依赖）

---

### 六、性能测试要点

- 问答并发：压测 `/api/chat_stream` 并统计响应时间（p95, p99）
- 检索负载：批量检索请求并发，测 Faiss 响应时间（Top-5）
- 向量化吞吐：批量上传 1000 条文档切片的向量化速率

推荐工具：wrk、locust、k6

---

### 七、自动化与 CI 建议

- 前端：使用 Playwright/E2E 脚本覆盖关键 UI 流（登录、上传、检索、问答流）并在 PR 中运行
- 后端：pytest 集成测试（使用 SQLite :memory:），并对外部模型/embedding 做 mock
- 添加 GitHub Actions / Azure Pipelines 步骤：依赖安装 → 启动后端 → 启动前端（serve）→ 运行后端集成测试 → 运行前端 E2E

---

### 八、测试执行报告框架（模板，Markdown）

文件名建议：`TEST_EXECUTION_REPORT_{YYYYMMDD}.md`

```
# 测试執行報告

- 项目: 智医链 · 全息健康助手
- 测试周期: <开始> — <结束>
- 负责人: <姓名>
- 测试环境: <描述，如 Chrome + FastAPI 本地>

## 1. 概要
- 测试用例总数: N
- 通过: X
- 失败: Y
- 阻塞/关键缺陷数: Z

## 2. 详细测试项
- TC-ID | 名称 | 预期 | 实际 | 结果 | 严重度 | 备注
  - 示例: TC-QA-02 | SSE 解析 | EVIDENCE_JSON 正确解析 | 解析失败，JSON 分片问题 | FAIL | Major | 附件: logs/sse-error.log

## 3. 性能结果
- 接口 | 平均延迟 | p95 | p99 | 吞吐

## 4. 缺陷清单（BUG）
- ID | 描述 | 严重度 | 状态 | 指派

## 5. 风险 & 建议

## 6. 附件
- 日志路径、抓包、截图、回放脚本

```

---

### 九、交付物 & 下一步

交付物（本任务将生成）：

1. `SYSTEM_TEST_PLAN.md`（当前文件）
2. 每次执行生成 `TEST_EXECUTION_REPORT_{YYYYMMDD}.md`
3. 若需要，我可以为每个 TC 自动生成 Playwright E2E / pytest 骨架代码

下一步建议：

- 确认测试入口与目标分支（dev / staging）
- 指定测试资源（CI runner、并发权限、样例数据）
- 我可以继续为每条 TC 生成可执行的脚本（Playwright/pytest），是否开始？

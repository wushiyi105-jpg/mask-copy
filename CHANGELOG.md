# 变更记录

## 0.1.17 · 2026-12-04

- D2：`claim_attempt` 增加显式执行者 owner，执行者身份只来自本次执行令牌，不再从数据库快照的 `lease_owner` 继承；活跃租约下第二执行者直接冲突，过期才可接管。
- 执行者令牌不写入持久化 payload；paused/cancelled 清租约；`save_task` 用同一令牌做运行态回写门禁；`drive` 不再用进程内锁串行化租约判定。
- 新增 `tests/test_lease_owner.py`：A 持租约时 B 重载后零推进、到期接管与旧 owner 回写拒绝、失败/取消释放、attempts 预算。远端 CI 结果见本 tag JUnit。


## 0.1.16 · 2026-12-03

- D1 任务页暂停/失败表单改为提交 `/resume`，advance 在暂停态先做恢复状态转换，按钮不再静默无效。
- D2 模型调用前抢占改为带 owner 的租约 CAS：未到期租约拒绝第二个执行者，过期租约才可接管；只有持有者能续租或写运行态结果。
- D3 `/reconfirm` 绑定页面配置指纹并展示旧/新目的地与模型；页面打开后配置再变返回 409，不再自动采用最新配置。
- D4 复核结果 ID 改为由 task_id 决定的稳定值，column-map 完成态补写引用且保存幂等。
- D5 任务页截图改为同提交 uvicorn 真实路由 + SQLite 持久化任务 + Playwright 实际访问，记录 URL、任务 ID 与动作状态。
- 版本 0.1.16。## 0.1.15 · 2026-12-03

- C1 重放检查点新增工具名、规范化参数和源版本绑定；复用前逐项比对，参数不一致直接拒绝，避免跨任务或改参后误用旧结果。
- C10 完成态与固定结果 ID 按同一顺序落库；config-map 增加“结果已写、引用未写”恢复路径，任务页可补引用且不重跑模型；取消任务不再被复核入口自动改回运行。
- 回归覆盖重放元数据、暂停后真实 `/resume` 端点和完成态补引用；版本 0.1.15。

## 0.1.14 · 2026-12-03

- 按 Codex C1–C10 复验整改：工具执行改为显式注入，避免并发任务串线；模型调用前在数据库抢占执行权并预留 attempt，失败调用也计入 8 次预算；恢复、取消、配置指纹和确认页过期校验补齐。
- 复核完成时先落结果再写完成态，任务 ID 派生固定结果 ID，重复恢复不会重复生成复核单；任务页恢复真实产品用语和返回路由，补 1280/768/390/360 截图。
- 版本 0.1.14。

## 0.1.13 · 2026-12-03

- 按 R2 增加可恢复 AI 复核任务：每次模型/工具调用成功即写检查点，进程退出或请求中断后从第一个未完成调用继续，已完成步骤不重复执行；任务支持暂停恢复、取消、幂等键、并发 version 条件写、8 次成功模型调用与 15 分钟预算，配置指纹变化需重新确认。
- 按 R8 在确认页与任务页显示本次请求目的地主机和模型名。
- 版本 0.1.13。

## 0.1.12 · 2026-12-02

- 新增 AI 复核台：在预览/成品记录上提供判断、解释、生成处置说明和工具反馈规划四项能力；模型只读业务字段，不读源 PDF/成品 PDF 字节、Key 和设置。
- 四个受限工具 `record_context`、`pending_items`、`box_context`、`coverage_basis`，最多 5 步；有待处理项风险下限 high，重复动作/工具失败/非法动作写入轨迹与停止原因。
- 处置说明可编辑保存，`expected_revision` 乐观锁，旧页面 409 保留本次编辑并回填版本；支持导出 Markdown（判断、解释、引用、工具轨迹、正文）。
- 新增四提示词 `prompts/mask-copy_{plan,judge,explain,generate}.md`、复核服务 `app/review.py`、模型端口四方法、`tests/test_review.py`（4 例）、本地桩 `scripts/local_openai_stub.py` 与证据脚本 `scripts/capture_review_v0112.py`。
- 版本升至 `0.1.12`；未移动 v0.1.9–v0.1.11 的 tag/Release。本机 29 tests、77% coverage、ruff、mypy 全过；UI 证据见 `docs/V0.1.12-VERIFICATION.md`。

## 0.1.11 · 2026-11-29

- 补 v0.1.10 复核退回的手机触控平移：工具栏新增「画框／平移」两个 44px 模式按钮，`aria-pressed` 同步；触屏默认平移，桌面默认画框，切换时清掉未完成草稿并更新提示。
- `.editor-frame` 不再固定 `touch-action:none`：画框模式才 none，平移模式为 `pan-x pan-y`；`frame.pointerdown` 在非画框模式直接返回，不再捕获指针或新增框。桌面鼠标在平移模式下拖动舞台 `scrollLeft`，触屏走原生滚动。
- 同提交新采 390/360 宽、160% 缩放的 16 点触控轨迹：390 `scrollLeft` 0→174、360 0→156，两档框数均 7→7；左右截图不同。证据 `assets/evidence/mask-copy-v0.1.11-pan.json`、9 张截图、13.2s webm。
- 390 宽切回画框，第 1 页右侧新增 `右侧空白` 430/600/70/24，保存 POST 返回 303；回访坐标不变、8/8 已确认，导出记录 `1b535f0b646a`，实际下载 4 页 PDF（205857 bytes）与 8 行 CSV。
- 版本升至 `0.1.11`；未移动 v0.1.9、v0.1.10 的 tag/Release。本机 25 tests、77.28% coverage、ruff、mypy、pip-audit 全过，容器与 tag CI 结果见 `docs/RELEASE-EVIDENCE-v0.1.11.md`。

## 0.1.10 · 2026-11-29

- 按 v0.1.9 复核整改补齐手机缩放证据：`#editorFrame` 在 360 宽 100%/160% 为 260/416px，390 宽为 290/464px；160% 页面可横移到内容区左右边缘，框位比例最大差 0.001946，保存回访 3 个框坐标一致。编辑器舞台由居中改为 `flex-start` + `margin:0 auto`，消除宽页左缘被居中溢出裁掉的问题；证据 `assets/evidence/mask-copy-v0.1.10-zoom.json` 与 6 张 360/390 截图。
- 修复 `README.en.md` 目录树的裸 `demo.gif`，改为完整 `assets/demo.gif`；`docs/UI-EVIDENCE.md` 桌面成品写明新生成的 `CreationDate=D:20261129111003Z`、`ModDate=D:20261129111003Z`，不再写「其余元数据为空」。
- 像素复核口径统一：框外均值改用框外像素作分母，桌面第 1 页为 0.097（旧全页分母 0.091）；JSON 同时保存两种值，新增 `docs/PIXEL-METRIC.md` 说明渲染倍数、框边界、裁剪与复算入口。
- 重新跑桌面/手机流程、40 张截图、两段 webm、82 帧 GIF；桌面导出 `830d8d463d69`、手机从历史成品页下载 `8649cfc3ec2f`；25 tests、ruff、mypy、pip-audit 待 CI 复核。

## 0.1.9 · 2026-11-29

- 修复 v0.1.8 复核退回的手机缩放：移除 900px 断点下 `.editor-frame{width:100%!important}` 覆盖，160% 时 `#editorFrame` 实测 464px 宽（390px 视口），不再是 100%。
- 主题强调色从 `#bf5a1c` 调深到 `#a94a10`，白字对比度 5.72:1；普通正文强调色对 `#ececec` 背景 4.84:1，均过 4.5。
- Docker quick start 改为 `-p 127.0.0.1:8000:8000`，README 明示工作台无登录、不要绑 `0.0.0.0`；CI docker job 同步只绑 loopback。
- `/files/` 只提供 `previews|artifacts/<12位id>/page-N.png`，拒绝 `data/settings.json`、上传原文件和数据库等任意数据目录文件；新增 Web 端点回归。
- 导出元数据增加白名单校验（只允许 `Title`/`CreationDate`/`ModDate`），未允许字段删除产物并拒绝；README 不再把像素复核写成运行时拒绝条件。
- CI 旧库/空库步骤加 `set -euo pipefail`，修掉 `tee` 吃掉迁移失败；新增 v0.1.7 fixture（6 条记录、5 框、4 页、207331 bytes）和一条故意失败的检查，二者在同一 job 产出证据。
- README 公开命令只用 `sample`，移除裸 `demo` 行和「演示」措辞，只保留 `assets/demo.gif`；帮助页改为 Mask Copy 三步遮挡/导出核验/作者 `#project-author`，不再写差异单和格式转换。
- 重新导出桌面 `assets/mask-copy-masked-v0.1.9.pdf`（206450 bytes、SHA-256 `c7bbe8cf72a6f856cf6a1fdb872b991690ec4394460ec8066d4459ca4a76d689`）、手机 `mask-copy-masked-v0.1.9-mobile.pdf`（205318 bytes、`52a9a880aca943f2b72ae6dd6d14c5998da82519f208e1db6c14390ddf3bc36b`）、35 张截图、两段 webm 和 86 帧 `assets/demo.gif`。
- 本机 25 tests passed、coverage 77%、ruff 全过、mypy 20 个源文件无问题；新增 `docs/V0.1.9-VERIFICATION.md`，v0.1.8 报告保留为历史。
## 0.1.8 · 2026-11-29

- 按 v0.1.7 复核整改：手机流程加银行账号与电话两个目标框，手机成品从 5 框改为 7 框（3/3、2/2、1/1、1/1）；从历史列表点 `4e56587ca752` 成品后实际下载手机 PDF 与框 CSV，落盘 `mask-copy-masked-v0.1.8-mobile.pdf`（205318 bytes、SHA-256 `9f0b834adddb61d25a5da173cafcbcacb8b21d36452e25da8f4966d5caef1178`）和 7 行 `mask-copy-boxes-v0.1.8-mobile.csv`。
- flow 的 `ready.total_rows` 改为统计 CSV 非空数据行，排除表头/空行，并写 `total_rows_basis`；桌面 8 框显示 8，手机 7 框显示 7，修复 v0.1.7 的 7/8 冲突。
- 记录列表区分「待确认／可导出／已导出」，不再把草稿和成品都写成 `ok`；记录页补核验范围说明：只覆盖已确认框内值行，框外文字仍可能可读。
- CLI 恢复 `demo` 作为 `sample` 的兼容别名，新增 2 条 CLI 回归；新调用仍公开用 `sample`。
- 补 `README.en.md`、`SECURITY.md`、`CONTRIBUTING.md`、`CODE_OF_CONDUCT.md`、`.github/ISSUE_TEMPLATE/bug_report.yml`、`feature_request.yml`、`config.yml`、`.github/PULL_REQUEST_TEMPLATE.md`。
- CI 增加 `pip-audit --skip-editable`；升级 `cryptography`/`pillow`/`pytest` 到无已知漏洞版本，Python 最低版本升到 3.11，Docker 改 `python:3.11-slim`；旧库与空库检查输出写入工件。
- 重新导出桌面 `mask-copy-masked-v0.1.8.pdf`（206450 bytes、SHA-256 `a10c1a365b5114be99259d4f175a5d11dda35a65b0fee6a9ebb482dd264b78f2`）、8 框 CSV、35 张截图、两段 webm 与 81 帧 `assets/demo.gif`。
- 本机 22 tests passed、coverage 77%、ruff 全过、mypy 20 个源文件无问题、pip-audit 无已知漏洞；新增 `docs/V0.1.8-VERIFICATION.md`，v0.1.7 报告保留为历史。

## 0.1.7 · 2026-11-29

- 按 v0.1.6 复核整改：手机重跑完整流程并新增历史列表点击已完成项，实际打开 `c7947e3b760f` 的 4 页成品（`output_pages=4`、下载链接 `/app/records/c7947e3b760f/download.pdf`），不再是 5/5 编辑器预览；新增 `mask-copy-v0.1.7-mobile-history-reopen-390.png` 与更长的手机录屏。
- 统一发布证据索引：桌面 `e907a087d946 → aedb9ce2fc54`，手机 `ecf6a146ade0 → c7947e3b760f`，重试成功 `c1f5df26a6f4`，全失败后手动保存 `2c6b81031c4c`；`docs/V0.1.6-VERIFICATION.md` 的历史 ID 按 v0.1.6 发布 JSON 校正为 `bcd208864a9e → 29ae32cff39d`、`368ecf26b9be`、`2536542e2bab`。
- 重新导出 `assets/mask-copy-masked-v0.1.7.pdf`：206457 bytes、SHA-256 `3ccee1914a59eae83533aa10411cae36b409a4119938ddf77c66bca309525fce`，4 页、文本层 0、附件 0；框 CSV 8 框 4/4、2/2、1/1、1/1。
- README 清理裸 `demo` 措辞，只保留完整的 `assets/demo.gif`；CLI 子命令 `demo` 改为 `sample`，模块图、命令参考和目录树同步。
- 本机 19 tests passed、coverage 75%、ruff 全过、mypy 20 个源文件无问题；新增 29 张 v0.1.7 截图、两份 webm、84 帧 `assets/demo.gif`。

## 0.1.6 · 2026-11-29

- 按 v0.1.5 复核整改：默认样例从 7 框改为 8 框，第 1 页新增证件号，姓名/证件号/银行账号/联系人/电话/附件说明的框下移到值行，保留标签；第 3 页旋转页框收窄为 `100,65,25,135`，只盖竖排代码列，标题 `ROTATED PAGE · INTERNAL COPY` 完整保留。
- 实际导出 `assets/mask-copy-masked-v0.1.6.pdf`：206457 bytes，4 页，文本层 0，附件 0；第 1 页证件号黑条完整覆盖，第 3 页代码被遮而标题可读。
- Alembic `0002` 的 `source_version` 改为 `legacy-unknown`，不再把来源未知的旧记录统一标为 `v0.1.2`；迁移说明改为不猜测发布版本。
- 新增 v0.1.4 fixture（4 条记录、3 个文件），`tests/test_legacy_upgrade.py` 扩为 3 条：v0.1.2 与 v0.1.4 升级前后记录快照、逐页确认状态、旧下载字节和 SHA-256 都断言。
- `scripts/legacy_snapshot.py` 升级前写全量记录 JSON；`scripts/check_legacy_db.py` 逐条比较记录、框位、结果，并校验 `0002`、`legacy-unknown` 数量、旧下载 SHA。
- CI 增加 coverage 门槛 70%、Codecov 上传、v0.1.2/v0.1.4 双旧库升级、`coverage.xml` 和两份快照工件；新增 `docker` job 构建镜像并轮询 `/app`。
- 新增 `Dockerfile` / `.dockerignore`，端口 8000 与 CLI 默认一致；README 重排为产品化章节，顶部改用 `assets/demo.gif`（83 帧、13.8s、880 宽）。
- 修复 assistant/settings/settings_ai 缺 `<main class="shell narrow">` 导致设置页贴边的问题；补 `.grid.two` 双列布局。
- 本机 19 tests passed、coverage 75%、ruff 全过、mypy 20 个源文件无问题；桌面/手机完整流程、两种保存重试、四宽度和旧库升级均已实跑。

## 0.1.5 · 2026-11-29

- 按 v0.1.4 复核整改：补一条从工作台开始的完整流程，点页、`N`、添加框按钮各建框，坐标输入、翻页、确认、保存、导出和历史上回访都跑过；第 1 页保存后，第 2–4 页无框时导出确实被挡住。
- 保存重试证据补了显式刷新：前两次 abort、第三次成功后刷新，框名和 60/170/230/28 坐标不变；三次全 abort 后框位和 CSV 保留，取消拦截手动保存，再刷新仍为同一坐标。
- 新增 Alembic `0002`，v0.1.2 旧库经正式 `alembic upgrade head` 从无版本记录到 `0002`，旧记录打上 `source_version='v0.1.2'`；CI 新增旧库升级与回访检查。
- `migrations/env.py` 支持 `MASK_COPY_DB`；无 `alembic_version` 的旧库先核对 0001 表结构再补版本，不改旧记录。
- 测试从 17 条增至 18 条；实际导出 `assets/mask-copy-masked-v0.1.5.pdf`，4 页、文本层 0、附件 0。

## 0.1.4 · 2026-11-29

- 修复保存框位的重试：提交前缓存 action，3 次 `fetch` 共用同一 URL；第一次失败后仍能发出第二次、第三次请求。浏览器证据记录前两次 abort、第三次成功，以及三次全失败后框位保留、手动重试成功。
- 遮挡台新增「添加框」、点页加框和键盘建框；框列表增加 X/Y/宽/高数字输入，支持方向键移动、Shift+方向键改大小、PageUp/PageDown 翻页、160% 缩放。
- 新增 `tests/test_legacy_upgrade.py` 和 `tests/fixtures/mask-copy-v0.1.2.db`：从上一发布版证据库打开旧记录，补齐逐页确认状态和实际成品页图，验证旧框位、下载和保存后回访。
- 旧记录路径支持仓内相对路径；`normalize_record()` 在首次访问时补齐 `page_status`、`source_info` 和 `output_preview`，不改旧产物字节。
- CI 的 pytest 覆盖旧 v0.1.2 数据库升级；测试从 16 条增至 17 条。
- 新增 v0.1.4 编辑器、重试、旧记录和成品页截图；成品 `assets/mask-copy-masked-v0.1.4.pdf` 200067 bytes，文本层 0、附件 0。

## 0.1.3 · 2026-11-29

- 工作台允许先传 PDF、后画框；新增页面编辑器，可在桌面和手机上直接拖框、翻页、缩放、改名称、确认、删除、保存，刷新后框位仍在。
- 导出前逐页检查：每一页都要有至少一个框，所有框都确认；未完成时按钮不可用，服务端也会返回 400。
- 结果页改成原稿/成品切换；成品页图从实际导出的 PDF 渲染，不再复用原稿预览。
- 样例 PDF 扩为 4 页：第 1 页银行账号、第 2 页电话与白色隐藏文字、第 3 页 `/Rotate 90` 旋转页、第 4 页嵌入 `settlement.csv` 附件；旋转页样例框覆盖整段竖排文字，导出件不留可见文字。
- 导出复核增加源附件、输出附件、源元数据、输出元数据；输出仍带文字或附件时删除产物并拒绝交付。
- 保存框位走 3 次 fetch 重试；慢网失败时提示“框位还在本页，点保存重试”，不丢当前画框状态。
- 新增 `scripts/make_sample_pdf.py`，样例可重生成；上一版 `v0.1.1` 的样例 CSV/Markdown 继续可读，测试里做旧记录核对。
- CI 增加 `mypy mask_copy`；pytest 从 13 条增至 16 条。

## 0.1.2 · 2026-11-29

- 主工作台改为真实 PDF 上传：保存上传文件到 `data/uploads/`，不再只存 `{"filename":..., "size":0}`。
- 新增 `adapters/pdf.py`：pypdfium2 读取页数和页框，Pillow 渲染页图、按 PDF 点填黑框、重建图像层 PDF。
- 新增 `app/service.preview()` 和 `redact()`：预览阶段只生成页图与框叠加；确认后导出，并在导出后用 pypdfium2 复核文本层为空，非空则删除产物并拒绝交付。
- 结果页改为真实页图 + 框位叠加：显示每页框数、确认面积、文字层字数；`ok=no` 红斜纹并阻止导出。
- 新增 `/app/preview`、`/app/records/{id}/redact`、`/app/records/{id}/download.pdf`、`/files/...`。
- 样例升级为 2 页真实文字层 PDF（`static/samples/mask-sample.pdf`），4 个框覆盖姓名、证件号、联系人、账号；产物 `assets/mask-copy-masked-v0.1.2.pdf` 文本层为空。
- 测试从 9 条增至 13 条：真实 PDF 文本层、预览、导出、下载、未确认阻止导出、非 PDF 拒绝。
- 截图重截 1280/768/390/360 四宽度，另加预览、导出、异常和产物页图。

## 0.1.1 · 2026-11-29

- 新增独立模型设置页 `/app/settings/ai`：OpenAI 兼容 Base URL、模型名、Key；Key 以 Fernet 密文本机保存，页面只显示末四位。
- 保存配置不请求模型；测试连接才发一次最小请求，失败码进页面。
- AI 助手改为真实模型适配器：只提出字段候选，每条标“待确认”；无模型/超时/JSON 错误保留原文，不再用本地规则假装 AI。
- 工作台顶部显示最近处理摘要，并加入“让 AI 帮我填”入口。
- CI 使用 `set -o pipefail`，pytest 失败码不被 `tee` 吞掉；同提交 JUnit 写入 job summary 和公开日志。
- 边界：真实模型连接与真实用户试用仍需你用自己的 Key/真实任务验证；不以开发者 Key 代验。

## 0.1.0 · 2026-11-28

- 首个可运行版本：遮挡副本主流程、Web 工作台、CLI、SQLite 持久化与导出。
- 样例：3 页待处理。


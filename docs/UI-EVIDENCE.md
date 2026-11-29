# UI 证据 · v0.1.8

本记录是 Mask Copy v0.1.8 同提交的浏览器与成品证据。截图由 Playwright 驱动本机 Chrome，访问 `127.0.0.1:8033` 的真实服务产生；输入是 `static/samples/mask-sample.pdf` 的 4 页真实文字层 PDF，框由页面点击、`N`、添加框按钮和坐标输入写入，不是静态样张。

## 截图（35 张）

桌面基准 1280×1200；手机基准 390×844；成品页图由 PDF 重新渲染，1191×1684。

| 分组 | 文件 | 尺寸 | 内容 |
| --- | --- | --- | --- |
| 工作台 | `mask-copy-v0.1.8-workbench-1280.png` | 1280×1200 | 桌面工作台、真实文件选择、最近记录 |
| 工作台 | `mask-copy-v0.1.8-workbench-390.png` | 390×844 | 手机工作台、上传区与约束 |
| 编辑器 | `mask-copy-v0.1.8-editor-focus-1280.png` | 1280×1200 | 标签输入焦点，坐标可编辑 |
| 编辑器 | `mask-copy-v0.1.8-editor-blocked-1280.png` | 1280×1200 | 只保存第 1 页，2–4 页空页，导出 disabled |
| 编辑器 | `mask-copy-v0.1.8-editor-page-1-1280.png` | 1280×2208 | 第 1 页 4/4，4 框，四页状态与导出可用 |
| 编辑器 | `mask-copy-v0.1.8-editor-page-2-1280.png` | 1280×1881 | 第 2 页 2/2，联系人/电话框位 |
| 编辑器 | `mask-copy-v0.1.8-editor-page-3-1280.png` | 1280×1839 | 旋转页 1/1，代码列被框，标题完整 |
| 编辑器 | `mask-copy-v0.1.8-editor-page-4-1280.png` | 1280×1839 | 第 4 页 1/1，附件说明框位 |
| 编辑器 | `mask-copy-v0.1.8-editor-ready-1280.png` | 1280×1200 | 8 框完成后的导出可用状态 |
| 编辑器 | `mask-copy-v0.1.8-editor-zoom-1280.png` | 1280×1200 | 160% 缩放，页图与框位对齐 |
| 结果 | `mask-copy-v0.1.8-final-1280.png` | 1280×900 | 实际导出后的结果页，8 框、文本层空 |
| 结果 | `mask-copy-v0.1.8-final-360.png` | 360×900 | 360 宽成品页 |
| 结果 | `mask-copy-v0.1.8-final-390.png` | 390×900 | 390 宽成品页 |
| 结果 | `mask-copy-v0.1.8-final-768.png` | 768×900 | 768 宽成品页 |
| 历史 | `mask-copy-v0.1.8-history-1280.png` | 1280×1200 | 桌面记录列表，区分「待确认／可导出／已导出」 |
| 设置 | `mask-copy-v0.1.8-settings-1280.png` | 1280×1200 | 设置保存后刷新，「罗总」「份」，双列 |
| 设置 | `mask-copy-v0.1.8-settings-390.png` | 390×1002 | 手机设置保存后刷新，单列全宽 |
| 保存重试 | `mask-copy-v0.1.8-retry-success.png` | 1280×1200 | 前两次 abort、第三次成功并刷新后的框位 |
| 保存重试 | `mask-copy-v0.1.8-retry-failed.png` | 1280×1200 | 三次 abort 后失败提示，框位和 CSV 保留 |
| 手机 | `mask-copy-v0.1.8-mobile-blocked-390.png` | 390×844 | 第 1 页 3/3，2–4 页空页，导出拦住 |
| 手机 | `mask-copy-v0.1.8-mobile-ready-390.png` | 390×844 | 手机 7 框完成后的导出可用状态 |
| 手机 | `mask-copy-v0.1.8-mobile-editor-full-390.png` | 390×3247 | 手机完整框列表，7 行 |
| 手机 | `mask-copy-v0.1.8-mobile-zoom-390.png` | 390×844 | 手机 160% 缩放 |
| 手机 | `mask-copy-v0.1.8-mobile-final-390.png` | 390×844 | 手机导出后的实际成品，4 页、7 框、文本层空 |
| 手机 | `mask-copy-v0.1.8-mobile-history-390.png` | 390×844 | 手机历史列表，三种状态 |
| 手机 | `mask-copy-v0.1.8-mobile-history-reopen-390.png` | 390×844 | 从历史列表点已完成项，打开 `4e56587ca752` 的 4 页成品 |
| 手机 | `mask-copy-v0.1.8-mobile-focus-keyboard-390.png` | 390×520 | 390×520 视口下标签输入焦点；模拟键盘占位，不是真实 OS 键盘 |
| 成品 | `mask-copy-v0.1.8-artifact-page-1.png` | 1191×1684 | 桌面成品第 1 页：姓名/证件号/银行账号被遮，标签保留 |
| 成品 | `mask-copy-v0.1.8-artifact-page-2.png` | 1191×1684 | 桌面成品第 2 页：联系人与电话被遮，标签保留 |
| 成品 | `mask-copy-v0.1.8-artifact-page-3.png` | 1191×1684 | 桌面成品旋转页：标题完整、代码列被遮 |
| 成品 | `mask-copy-v0.1.8-artifact-page-4.png` | 1191×1684 | 桌面成品第 4 页：附件说明被遮 |
| 手机成品 | `mask-copy-v0.1.8-mobile-artifact-page-1.png` | 1191×1684 | 手机实际下载件第 1 页：姓名/证件号/银行账号被遮 |
| 手机成品 | `mask-copy-v0.1.8-mobile-artifact-page-2.png` | 1191×1684 | 手机实际下载件第 2 页：联系人与电话被遮 |
| 手机成品 | `mask-copy-v0.1.8-mobile-artifact-page-3.png` | 1191×1684 | 手机实际下载件旋转页：标题完整、代码被遮 |
| 手机成品 | `mask-copy-v0.1.8-mobile-artifact-page-4.png` | 1191×1684 | 手机实际下载件第 4 页：附件说明被遮 |

打包：`assets/mask-copy-v0.1.8-screenshots.zip`，35 张、2203121 bytes、SHA-256 `ffa32604bd4274aae14b19eaf27815cdccab727b73b98a509227e8f33d15922d`。

## 流程与交互

- 桌面记录 `7effdde903de`：第 1 页点页建姓名、`N` 建银行账号、按钮建空白备注、再点页建证件号；第 2 页按钮建联系人、点页建电话；第 3 页 `N` 建旋转页框；第 4 页点页建附件说明。先只保存第 1 页时 2–4 页空页拦截；补齐后 4/4、2/2、1/1（90°）、1/1，导出 `2916eb495045`。
- `ready.total_rows=8` 按 CSV 非空数据行统计，排除表头和空行；`total_rows_basis` 写入 flow JSON，修复 v0.1.7 的 7 行口径冲突。
- 手机记录 `43771251b35f`：390 宽从 `/app` 上传，第 1 页按钮建姓名/证件号/银行账号 3 框，2–4 页补联系人/电话/旋转页代码/附件说明，共 7 框；导出 `4e56587ca752`。从历史列表点已完成项后 `output_pages=4`、heading「脱敏副本」、下载链接 `/app/records/4e56587ca752/download.pdf`。
- 手机实际下载：Playwright 触发「下载 masked-copy.pdf」，落盘 `assets/mask-copy-masked-v0.1.8-mobile.pdf`，205318 bytes、SHA-256 `9f0b834adddb61d25a5da173cafcbcacb8b21d36452e25da8f4966d5caef1178`；框 CSV 252 bytes、SHA-256 `0bbd2e3254dafe9938bec9fb41770966bed51799bc000f4316d6f2a0f5f79e3d`，7 行数据全部 `yes`。这不是桌面成品改名。
- 记录列表：`mask-copy-v0.1.8-history-1280.png` 和 `...-mobile-history-390.png` 同时出现「已导出」「可导出」「待确认」；草稿不再显示 `ok`。
- 设置：保存「罗总」「份」，刷新后两值仍在；桌面双列、手机单列。
- 保存重试：成功记录 `962d97fa3361` 前两次 abort、第三次实际发出并成功，刷新后框名「重试框」、坐标 60/170/230/28、确认状态不变；该记录数据库 status 为 `partial`，含义是保存重试成功，不是完整 4 页成品。全失败 `447ad7ccfff9` 三次 abort 后提示「网络不稳定，保存没成功；框位还在本页」，框位和 CSV 保留，移走拦截后手动保存并刷新仍是同一坐标。独立证据 `assets/evidence/mask-copy-v0.1.8-save-retry.json` 与 flow JSON 同源。
- 录屏：`assets/evidence/videos/mask-copy-v0.1.8-desktop.webm`（27.04s、1280×1200）、`mask-copy-v0.1.8-mobile.webm`（26.96s、390×844）。`assets/demo.gif` 从桌面录屏 2× 加速：880×825、81 帧、13.5s。

## 成品

- 桌面 `assets/mask-copy-masked-v0.1.8.pdf`：206450 bytes、SHA-256 `a10c1a365b5114be99259d4f175a5d11dda35a65b0fee6a9ebb482dd264b78f2`；4 页图像层，raw 文本 3 个换行、strip 后 0 字符，附件 0；Title `2916eb495045-masked`，其余元数据为空。
- 手机 `assets/mask-copy-masked-v0.1.8-mobile.pdf`：205318 bytes、SHA-256 `9f0b834adddb61d25a5da173cafcbcacb8b21d36452e25da8f4966d5caef1178`；4 页图像层，raw 文本 3 个换行、strip 后 0 字符，附件 0；Title `4e56587ca752-masked`。
- 桌面框 `assets/mask-copy-boxes-v0.1.8.csv`：295 bytes、SHA-256 `bf2ac91ab0f22fc5c423fb0c8822815a690b44dd2dcd18925a90e4d501cfaa63`，8 框 4/4、2/2、1/1、1/1。
- 手机框 `assets/mask-copy-boxes-v0.1.8-mobile.csv`：252 bytes、SHA-256 `0bbd2e3254dafe9938bec9fb41770966bed51799bc000f4316d6f2a0f5f79e3d`，7 框 3/3、2/2、1/1、1/1。
- 源 PDF：4 页、3863 bytes、SHA-256 `7c17914b57f4553fb05d9ebf4969db36c08a42c5db7d50c4727e448bc36b4af6`。
- 像素复核 `assets/evidence/mask-copy-v0.1.8-verification.json`：桌面/手机每个框内黑像素比例均为 1.0；框外与源页渲染的平均绝对差 0.03–0.097/页，最大 41（抗锯齿边缘），保留区未被改动。

## 五维初评

按 `docs/PRODUCT_STANDARD.md` 五维表，内部初评 **87/100，UI 25/30**：用户与产品 13/15（无外部试用）、功能与结果物 23/25（无 30 页压测）、UI 25/30（专用工作台、四宽度、焦点；手机键盘为视口模拟）、结构数据与可靠性 19/20（双旧库、快照、重试；弱网为 route 模拟）、经营维护 7/10（Docker/CI/安装；无收费和真实用户）。这是建设方自评，不代替审核签收。

## 未验证

- 手机触摸是 Playwright `has_touch` pointer 事件，不是真实手指；390×520 键盘为视口模拟。
- 慢网是 `route.abort()` 模拟，不是真实弱网抓包。
- 旧库只覆盖 3 条 v0.1.2 与 4 条 v0.1.4 记录，没有大批量迁移。
- 真实用户 0、真实模型 Key 0、30 页大文件/性能压测未做。

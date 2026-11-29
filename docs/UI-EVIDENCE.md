# UI 证据 · v0.1.7

本记录是 Mask Copy v0.1.7 同提交的浏览器与成品证据。截图由 Playwright 驱动本机 Chrome，访问 `127.0.0.1:8032` 的真实服务产生；输入是 `static/samples/mask-sample.pdf` 的 4 页真实文字层 PDF，框由页面点击、`N`、添加框按钮和坐标输入写入，不是静态样张。

## 截图（29 张）

| 文件 | 尺寸 | 内容 |
| --- | --- | --- |
| `mask-copy-v0.1.7-workbench-1280.png` | 1280×1200 | 桌面工作台、真实文件选择、最近记录 |
| `mask-copy-v0.1.7-workbench-390.png` | 390×844 | 手机工作台、上传区与约束 |
| `mask-copy-v0.1.7-editor-focus-1280.png` | 1280×1200 | 框标签输入获得可见焦点，坐标可编辑 |
| `mask-copy-v0.1.7-editor-blocked-1280.png` | 1280×1200 | 只保存第 1 页，2–4 页空页，导出 disabled |
| `mask-copy-v0.1.7-editor-page-1-1280.png` | 1280×2208 | 第 1 页 4/4，4 框，全部页状态与导出可用 |
| `mask-copy-v0.1.7-editor-page-2-1280.png` | 1280×1881 | 第 2 页 2/2，联系人/电话框位 |
| `mask-copy-v0.1.7-editor-page-3-1280.png` | 1280×1839 | 旋转页 1/1，代码列被框，标题完整保留 |
| `mask-copy-v0.1.7-editor-page-4-1280.png` | 1280×1839 | 第 4 页 1/1，附件说明框位 |
| `mask-copy-v0.1.7-editor-ready-1280.png` | 1280×1200 | 8 框完成后的导出可用状态 |
| `mask-copy-v0.1.7-editor-zoom-1280.png` | 1280×1200 | 160% 缩放，页图与框位仍对齐 |
| `mask-copy-v0.1.7-final-1280.png` | 1280×900 | 实际导出后的结果页、8 框、文本层空、下载 |
| `mask-copy-v0.1.7-final-360.png` | 360×900 | 360 宽成品页 |
| `mask-copy-v0.1.7-final-390.png` | 390×900 | 390 宽成品页 |
| `mask-copy-v0.1.7-final-768.png` | 768×900 | 768 宽成品页 |
| `mask-copy-v0.1.7-history-1280.png` | 1280×1200 | 桌面历史列表回访实际成品 |
| `mask-copy-v0.1.7-settings-1280.png` | 1280×1200 | 设置保存后刷新，显示「罗总」「份」，双列 |
| `mask-copy-v0.1.7-settings-390.png` | 390×1002 | 手机设置保存后刷新，单列全宽 |
| `mask-copy-v0.1.7-retry-success.png` | 1280×1200 | 前两次 abort、第三次成功并刷新后的框位 |
| `mask-copy-v0.1.7-retry-failed.png` | 1280×1200 | 三次 abort 后失败提示，框位和 CSV 保留 |
| `mask-copy-v0.1.7-mobile-blocked-390.png` | 390×844 | 手机第 1 页 2/2，2–4 页空页，导出拦住 |
| `mask-copy-v0.1.7-mobile-zoom-390.png` | 390×844 | 手机 160% 缩放 |
| `mask-copy-v0.1.7-mobile-final-390.png` | 390×844 | 手机导出后的实际成品，4 页、5 框、文本层空 |
| `mask-copy-v0.1.7-mobile-history-390.png` | 390×844 | 手机历史列表 |
| `mask-copy-v0.1.7-mobile-history-reopen-390.png` | 390×844 | 从历史列表点击已完成项后打开 `c7947e3b760f`，4 页成品页 |
| `mask-copy-v0.1.7-mobile-focus-keyboard-390.png` | 390×520 | 390×520 视口下标签输入可见焦点；模拟键盘占位，不是真实 OS 键盘 |
| `mask-copy-v0.1.7-artifact-page-1.png` | 1191×1684 | 成品第 1 页：证件号/姓名/账号被遮，标签保留 |
| `mask-copy-v0.1.7-artifact-page-2.png` | 1191×1684 | 成品第 2 页：联系人与电话被遮，标签保留 |
| `mask-copy-v0.1.7-artifact-page-3.png` | 1191×1684 | 成品旋转页：标题完整、代码列被遮 |
| `mask-copy-v0.1.7-artifact-page-4.png` | 1191×1684 | 成品第 4 页：附件说明被遮 |

打包：`assets/mask-copy-v0.1.7-screenshots.zip`，29 张、1860237 bytes、SHA-256 `3bf83471e074c1db7efd4dcbc57474738fad321bd130ba52470bf39646fd236d`。

## 流程与交互

- 桌面记录 `e907a087d946`：从 `/app` 上传 4 页样例；第 1 页点页建姓名、`N` 建银行账号、按钮建空白备注、再点页建证件号；第 2 页按钮建联系人、点页建电话；第 3 页 `N` 建旋转页框；第 4 页点页建附件说明。每建一框改标签与坐标并保存，重新 `goto` 读取。
- 先只保存第 1 页，2–4 页空页，导出 disabled、提示「还有页面或框没确认」；补齐后第 1 页 4/4、第 2 页 2/2、第 3 页 1/1（90°）、第 4 页 1/1；导出 `aedb9ce2fc54`，历史列表回访仍是 4 页成品。
- 手机记录 `ecf6a146ade0`：390 宽从 `/app` 上传，点页建姓名/证件号 2 框；先保存第 1 页时 2–4 页空页导出 disabled；按钮补第 2/3/4 页后 2/2、1/1、1/1、1/1；导出 `c7947e3b760f`。从历史列表点已完成项，实际打开 `c7947e3b760f` 的 4 页成品，`output_pages=4`、heading「脱敏副本」、下载链接 `/app/records/c7947e3b760f/download.pdf`。
- 设置：保存「罗总」「份」，刷新后两值仍在；桌面双列、手机单列。三个设置/助手模板补了 `<main class="shell narrow">`，`static/app.css` 补 `.grid.two` 和 820px 以下单列。
- 保存重试：成功记录 `c1f5df26a6f4` 前两次 abort、第三次实际发出并成功，刷新后框名「重试框」、坐标 60/170/230/28、确认状态不变；全失败 `2c6b81031c4c` 三次 abort 后提示「网络不稳定，保存没成功；框位还在本页」，框位和 CSV 保留，移走拦截后手动保存并刷新仍是同一坐标。独立证据 `assets/evidence/mask-copy-v0.1.7-save-retry.json` 与 flow JSON 同源。
- 录屏：`assets/evidence/videos/mask-copy-v0.1.7-desktop.webm`（28.04s、1280×1200）、`mask-copy-v0.1.7-mobile.webm`（23.16s、390×844）。`assets/demo.gif` 从桌面录屏 2× 加速：880×825、84 帧、14.0s、6304658 bytes、SHA-256 `96e449b968b939cd9fd7e8e76a704f62431f2f9dcfacece6628b2ca77f221cbd`。

## 成品

- `assets/mask-copy-masked-v0.1.7.pdf`：206457 bytes、SHA-256 `3ccee1914a59eae83533aa10411cae36b409a4119938ddf77c66bca309525fce`；4 页图像层，每页文本层 0 字符，附件 0；Title `aedb9ce2fc54-masked`，其余元数据为空。
- `assets/mask-copy-boxes-v0.1.7.csv`：295 bytes、SHA-256 `bf2ac91ab0f22fc5c423fb0c8822815a690b44dd2dcd18925a90e4d501cfaa63`，8 框 4/4、2/2、1/1、1/1。
- 源 PDF：4 页、3863 bytes、SHA-256 `7c17914b57f4553fb05d9ebf4969db36c08a42c5db7d50c4727e448bc36b4af6`。

## 五维初评

按 `docs/PRODUCT_STANDARD.md` 五维表，内部初评 **87/100，UI 25/30**：用户与产品 13/15（无外部试用）、功能与结果物 23/25（无 30 页压测）、UI 25/30（专用工作台、四宽度、焦点；手机键盘为视口模拟）、结构数据与可靠性 19/20（双旧库、快照、重试；弱网为 route 模拟）、经营维护 7/10（Docker/CI/安装；无收费和真实用户）。这是建设方自评，不代替审核签收。

## 未验证

- 手机触摸是 Playwright `has_touch` pointer 事件，不是真实手指；390×520 键盘为视口模拟。
- 慢网是 `route.abort()` 模拟，不是真实弱网抓包。
- 旧库只覆盖 3 条 v0.1.2 与 4 条 v0.1.4 记录，没有大批量迁移。
- 真实用户 0、真实模型 Key 0、30 页大文件/性能压测未做。

# UI 证据 · v0.1.6

本记录是 Mask Copy v0.1.6 同提交的浏览器与成品证据。截图由 Playwright 驱动本机 Chrome，访问 `127.0.0.1:8031` 的真实服务产生；输入是 `static/samples/mask-sample.pdf` 的 4 页真实文字层 PDF，框由页面点击、`N`、添加框按钮和坐标输入写入，不是静态样张。

## 截图清单

| 文件 | 尺寸 | 证明什么 |
| --- | --- | --- |
| `mask-copy-v0.1.6-workbench-1280.png` | 1280×1200 | 桌面工作台、真实文件选择、空最近记录 |
| `mask-copy-v0.1.6-workbench-390.png` | 390×844 | 手机工作台、上传区与约束 |
| `mask-copy-v0.1.6-editor-focus-1280.png` | 1280×1200 | 框标签输入获得可见焦点，坐标仍可编辑 |
| `mask-copy-v0.1.6-editor-blocked-1280.png` | 1280×1200 | 只保存第 1 页，2–4 页空页，导出 disabled |
| `mask-copy-v0.1.6-editor-page-1-1280.png` | 1280×2208 | 第 1 页 4/4，4 框，全部页状态与导出可用 |
| `mask-copy-v0.1.6-editor-page-2-1280.png` | 1280×1881 | 第 2 页 2/2，联系人/电话框位 |
| `mask-copy-v0.1.6-editor-page-3-1280.png` | 1280×1839 | 旋转页 1/1，代码列被框，标题完整保留 |
| `mask-copy-v0.1.6-editor-page-4-1280.png` | 1280×1839 | 第 4 页 1/1，附件说明框位 |
| `mask-copy-v0.1.6-editor-zoom-1280.png` | 1280×1200 | 160% 缩放，页图与框位仍对齐 |
| `mask-copy-v0.1.6-final-1280.png` | 1280×900 | 实际导出后的结果页、8 框、文本层空、下载 |
| `mask-copy-v0.1.6-final-360.png` | 360×900 | 360 宽成品页 |
| `mask-copy-v0.1.6-final-390.png` | 390×900 | 390 宽成品页 |
| `mask-copy-v0.1.6-final-768.png` | 768×900 | 768 宽成品页 |
| `mask-copy-v0.1.6-history-1280.png` | 1280×1200 | 历史列表回访实际成品 |
| `mask-copy-v0.1.6-settings-1280.png` | 1280×1200 | 设置保存后刷新，显示「罗总」「份」，双列布局 |
| `mask-copy-v0.1.6-settings-390.png` | 390×1002 | 手机设置保存后刷新，单列全宽 |
| `mask-copy-v0.1.6-retry-success.png` | 1280×1200 | 前两次 abort、第三次成功并刷新后的框位 |
| `mask-copy-v0.1.6-retry-failed.png` | 1280×1200 | 三次 abort 后失败提示，框位和 CSV 保留 |
| `mask-copy-v0.1.6-mobile-blocked-390.png` | 390×844 | 手机第 1 页 2/2，2–4 页空页，导出拦住 |
| `mask-copy-v0.1.6-mobile-zoom-390.png` | 390×844 | 手机 160% 缩放 |
| `mask-copy-v0.1.6-mobile-final-390.png` | 390×844 | 手机实际成品，5 框、4 页、文本层空 |
| `mask-copy-v0.1.6-mobile-history-390.png` | 390×844 | 手机历史列表回访 |
| `mask-copy-v0.1.6-mobile-focus-keyboard-390.png` | 390×520 | 390×520 视口下标签输入可见焦点；模拟键盘占位，不是真实 OS 键盘 |
| `mask-copy-v0.1.6-artifact-page-1.png` | 1191×1684 | 成品第 1 页：证件号/姓名/账号被遮，标签保留 |
| `mask-copy-v0.1.6-artifact-page-2.png` | 1191×1684 | 成品第 2 页：联系人与电话被遮，标签保留 |
| `mask-copy-v0.1.6-artifact-page-3.png` | 1191×1684 | 成品旋转页：标题完整、代码列被遮 |
| `mask-copy-v0.1.6-artifact-page-4.png` | 1191×1684 | 成品第 4 页：附件说明被遮 |

## 同提交流程证据

- `assets/evidence/mask-copy-v0.1.6-flow.json`：桌面记录 `adda19f3bbe5` 用点页、`N`、添加框按钮共建 8 框；先保存第 1 页时 2–4 页空页、导出 disabled；补齐后 4/4、2/2、1/1（90°）、1/1，导出 `ca2ea0a236ef`，历史回访 4 页成品。
- 手机记录 `d7fa5710babe`：从 `/app` 上传，点页建 2 框、按钮补 3 页；先保存第 1 页时 2–4 页空页、导出 disabled；补齐后 2/2、1/1、1/1、1/1，导出 `95a46009cb55`，手机成品 5 框。
- 保存重试：成功记录 `b68d1f69de82` 前两次 abort、第三次成功；全失败 `7bd7ef3f7a77` 三次 abort 后标签和坐标 60/170/230/28 不变，移走拦截后手动保存恢复。浏览器 `route` 记录每次请求 URL；独立证据 `assets/evidence/mask-copy-v0.1.6-save-retry.json`。
- 刷新断言：每次保存后 `page.goto(record_url)` 重新读取；设置页 POST 后 `reload()` 再读显示名和单位，得到「罗总」「份」。
- 录屏：`assets/evidence/videos/mask-copy-v0.1.6-desktop.webm`（27.56s、1280×1200）和 `mask-copy-v0.1.6-mobile.webm`（22.40s、390×844）。`assets/demo.gif` 从桌面录屏生成：880×825、83 帧、13.8s、3816636 bytes。

## 成品复核

- 成品 `assets/mask-copy-masked-v0.1.6.pdf`：206457 bytes、SHA-256 `e8602264342336e61acff27c9f6863236b0646fe14de4b7535327bc1c243bfb1`；4 页。
- 文本层：4 页均 0 字符；附件：0；元数据字段值未继承源文件的 author/subject/keywords/creator/producer，标题为记录 ID 的 `-masked`。
- 第 1 页证件号 `110101199001011234` 已不可见；第 3 页标题 `ROTATED PAGE · INTERNAL COPY` 完整保留，代码 `ROTATED CODE 7788` 不可见。
- 框 CSV `assets/mask-copy-boxes-v0.1.6.csv`：295 bytes、SHA-256 `bf2ac91ab0f22fc5c423fb0c8822815a690b44dd2dcd18925a90e4d501cfaa63`，8 框 4/4、2/2、1/1、1/1。

## UI 评分依据（内部初评）

按 `docs/PRODUCT_STANDARD.md` 的五维表，内部初评 **87/100，UI 25/30**；这是建设方自评，不代替审核签收。

| 维度 | 分值 | 本次依据 | 初评 |
| --- | ---: | --- | ---: |
| 用户与产品 | 15 | 真实 4 页样例与完整交付任务；没有外部用户试用反馈 | 13 |
| 功能与结果物 | 25 | 点页/N/按钮建框、空页拦截、逐页保存、导出、回访、重试、旧库升级；未做 30 页压测 | 23 |
| UI 和专属审美 | 30 | 专用工作台与遮挡台，桌面/手机、四宽度、设置刷新、焦点；手机键盘为视口模拟 | 25 |
| 结构、数据与可靠性 | 20 | 分层、迁移、两套旧库快照、下载 SHA、重试；未做真实弱网抓包 | 19 |
| 经营与维护 | 10 | Dockerfile/CI、安装命令、MIT、支持入口；无收费与真实用户数据 | 7 |
| 合计 | 100 |  | **87** |

## 证据边界

- 手机触摸是 Playwright `has_touch` 的 pointer 事件，不是真实手指；`390×520` 只是收缩视口模拟键盘占位，不冒充真实 OS 键盘。
- 慢网用 `route.abort()` 模拟，不是真实弱网抓包。
- 未做真实用户试用、真实模型 Key、30 页大文件/性能压测；不宣称 85/100 或 UI 24/30 已由审核签收。

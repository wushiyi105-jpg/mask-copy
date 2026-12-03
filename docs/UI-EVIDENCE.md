# UI 证据 · v0.1.11

## v0.1.11 手机触控平移（同提交）

截图由 Playwright 驱动本机 Chrome，访问 `127.0.0.1:8036` 的真实服务产生；输入是 `static/samples/mask-sample.pdf` 的 4 页真实文字层 PDF，编辑记录 `02f5aaa35101`，导出 `1b535f0b646a`。这一组专门证明手机 160% 缩放下的「平移／画框」切换、触控横移、新增框保存回访与导出；完整数值见 `assets/evidence/mask-copy-v0.1.11-pan.json` 和 `docs/V0.1.11-VERIFICATION.md`。

| 类别 | 文件 | 尺寸 | 内容 |
| --- | --- | --- | --- |
| 模式 | `mask-copy-v0.1.11-mobile-mode-390.png` | 390×1200 | 390 宽默认平移；工具栏「画框／平移」两个按钮，平移 active，提示不会新增框 |
| 缩放左端 | `mask-copy-v0.1.11-zoom-390-160-left.png` | 390×1200 | 390 宽 160%，`scrollLeft=0`，frame 464px 左缘对齐内容区 |
| 缩放右端 | `mask-copy-v0.1.11-zoom-390-160-right.png` | 390×1200 | 390 宽 160%，单指触控后 `scrollLeft=174`，右缘对齐内容区 |
| 缩放左端 | `mask-copy-v0.1.11-zoom-360-160-left.png` | 360×1200 | 360 宽 160%，`scrollLeft=0`，frame 416px |
| 缩放右端 | `mask-copy-v0.1.11-zoom-360-160-right.png` | 360×1200 | 360 宽 160%，单指触控后 `scrollLeft=156` |
| 模式 | `mask-copy-v0.1.11-mobile-draw-mode-390.png` | 390×1200 | 切到「画框」，画框 active，准备在右侧新增 |
| 新增框 | `mask-copy-v0.1.11-mobile-added-box-390.png` | 390×1200 | 第 1 页新增 `右侧空白` 430/600/70/24，8 框，保存前导出被拦住 |
| 回访 | `mask-copy-v0.1.11-mobile-reopen-390.png` | 390×1200 | 保存返回 303 后直接回访，8/8 已确认，默认仍是平移 |
| 成品 | `mask-copy-v0.1.11-mobile-final-390.png` | 390×1200 | 成品页 `1b535f0b646a`，4 页、输出附件 0，可下载 PDF/CSV/Markdown |

- 390 宽：`maxScrollLeft=174`，一次 16 点触控从 x=335 到 x=55，`scrollLeft` 0→174，框数 7→7；右端 frame 右缘 340、内容右缘 341。
- 360 宽：`maxScrollLeft=156`，一次 16 点触控从 x=305 到 x=55，`scrollLeft` 0→156，框数 7→7；右端 frame 右缘 310、内容右缘 311。
- 新增框保存后回访坐标仍为 `430/600/70/24`，`confirmed=true`；导出 PDF 205857 bytes、SHA-256 `560ebd6330808fa4a29cd68b6c0e103c4a9393d6136b534dcb54e25c53df2f67`；CSV 286 bytes、SHA-256 `ad35e1660ed9911366cd5fe837ea60b918e17aaf70e2d97b63b7e4405e832619`。
- 录屏 `assets/evidence/videos/mask-copy-v0.1.11-mobile-pan.webm`：390×1200、13.2s、1256816 bytes、SHA-256 `588ac56e9186c91907f00d8b165d66bc8ac8902e0e9f96400f830e4adb749e7c`。
- 截图包 [Release 下载](https://github.com/wushiyi105-jpg/mask-copy/releases/download/v0.1.11/mask-copy-v0.1.11-mobile-screenshots.zip)：9 张、382071 bytes、SHA-256 `6e4c9fc9e6fb81595436048caecd65cfbbacc349cb196f5519fd2b1017f80c0a`。

## v0.1.10 历史证据

以下保留 v0.1.10 同提交的桌面/手机完整流程，作为 v0.1.11 未改动部分的既有复核材料；v0.1.10 的 tag/Release 不移动。

本记录是 Mask Copy v0.1.10 同提交的浏览器与成品证据。截图由 Playwright 驱动本机 Chrome，访问 `127.0.0.1:8034` 的真实服务产生；输入是 `static/samples/mask-sample.pdf` 的 4 页真实文字层 PDF，框由页面点击、`N`、添加框按钮和坐标输入写入，不是静态样张。

## 截图（40 张）

桌面基准 1280×1200；手机基准 390×844；成品页图由 PDF 重新渲染，1191×1684。

| 分组 | 文件 | 尺寸 | 内容 |
| --- | --- | --- | --- |
| 工作台 | `mask-copy-v0.1.10-workbench-1280.png` | 1280×1200 | 桌面工作台、真实文件选择、最近记录 |
| 工作台 | `mask-copy-v0.1.10-workbench-390.png` | 390×844 | 手机工作台、上传区与约束 |
| 编辑器 | `mask-copy-v0.1.10-editor-focus-1280.png` | 1280×1200 | 标签输入焦点，坐标可编辑 |
| 编辑器 | `mask-copy-v0.1.10-editor-blocked-1280.png` | 1280×1200 | 只保存第 1 页，2–4 页空页，导出 disabled |
| 编辑器 | `mask-copy-v0.1.10-editor-page-1-1280.png` | 1280×2208 | 第 1 页 4/4，4 框，四页状态与导出可用 |
| 编辑器 | `mask-copy-v0.1.10-editor-page-2-1280.png` | 1280×1881 | 第 2 页 2/2，联系人/电话框位 |
| 编辑器 | `mask-copy-v0.1.10-editor-page-3-1280.png` | 1280×1839 | 旋转页 1/1，代码列被框，标题完整 |
| 编辑器 | `mask-copy-v0.1.10-editor-page-4-1280.png` | 1280×1839 | 第 4 页 1/1，附件说明框位 |
| 编辑器 | `mask-copy-v0.1.10-editor-ready-1280.png` | 1280×1200 | 8 框完成后的导出可用状态 |
| 编辑器 | `mask-copy-v0.1.10-editor-zoom-1280.png` | 1280×1200 | 160% 缩放，页图与框位对齐 |
| 结果 | `mask-copy-v0.1.10-final-1280.png` | 1280×900 | 实际导出后的结果页，8 框、文本层空 |
| 结果 | `mask-copy-v0.1.10-final-360.png` | 360×900 | 360 宽成品页 |
| 结果 | `mask-copy-v0.1.10-final-390.png` | 390×900 | 390 宽成品页 |
| 结果 | `mask-copy-v0.1.10-final-768.png` | 768×900 | 768 宽成品页 |
| 历史 | `mask-copy-v0.1.10-history-1280.png` | 1280×1200 | 桌面记录列表，区分「待确认／可导出／已导出」 |
| 设置 | `mask-copy-v0.1.10-settings-1280.png` | 1280×1200 | 设置保存后刷新，「罗总」「份」，双列 |
| 设置 | `mask-copy-v0.1.10-settings-390.png` | 390×1024 | 手机设置保存后刷新，单列全宽 |
| 保存重试 | `mask-copy-v0.1.10-retry-success.png` | 1280×1200 | 前两次 abort、第三次成功并刷新后的框位 |
| 保存重试 | `mask-copy-v0.1.10-retry-failed.png` | 1280×1200 | 三次 abort 后失败提示，框位和 CSV 保留 |
| 手机 | `mask-copy-v0.1.10-mobile-blocked-390.png` | 390×844 | 第 1 页 3/3，2–4 页空页，导出拦住 |
| 手机 | `mask-copy-v0.1.10-mobile-ready-390.png` | 390×844 | 手机 7 框完成后的导出可用状态 |
| 手机 | `mask-copy-v0.1.10-mobile-editor-full-390.png` | 390×3247 | 手机完整框列表，7 行 |
| 手机缩放 | `mask-copy-v0.1.10-mobile-zoom-360-100.png` | 360×1200 | 360 宽 100%；`#editorFrame` 260px，整页可见 |
| 手机缩放 | `mask-copy-v0.1.10-mobile-zoom-360-160-left.png` | 360×1200 | 360 宽 160%；`#editorFrame` 416px，左缘对齐内容区 |
| 手机缩放 | `mask-copy-v0.1.10-mobile-zoom-360-160-right.png` | 360×1200 | 360 宽 160%，横移到最右；右缘对齐内容区 |
| 手机缩放 | `mask-copy-v0.1.10-mobile-zoom-390-100.png` | 390×1200 | 390 宽 100%；`#editorFrame` 290px，整页可见 |
| 手机缩放 | `mask-copy-v0.1.10-mobile-zoom-390-160-left.png` | 390×1200 | 390 宽 160%；`#editorFrame` 464px，大于视口，左缘对齐 |
| 手机缩放 | `mask-copy-v0.1.10-mobile-zoom-390-160-right.png` | 390×1200 | 390 宽 160%，横移到最右；右缘对齐内容区 |
| 手机 | `mask-copy-v0.1.10-mobile-final-390.png` | 390×844 | 手机导出后的实际成品，4 页、7 框、文本层空 |
| 手机 | `mask-copy-v0.1.10-mobile-history-390.png` | 390×1195 | 手机历史列表，三种状态 |
| 手机 | `mask-copy-v0.1.10-mobile-history-reopen-390.png` | 390×844 | 从历史列表点已完成项，打开 `8649cfc3ec2f` 的 4 页成品 |
| 手机 | `mask-copy-v0.1.10-mobile-focus-keyboard-390.png` | 390×520 | 390×520 视口下标签输入焦点；模拟键盘占位，不是真实 OS 键盘 |
| 成品 | `mask-copy-v0.1.10-artifact-page-1.png` | 1191×1684 | 桌面成品第 1 页：姓名/证件号/银行账号被遮，标签保留 |
| 成品 | `mask-copy-v0.1.10-artifact-page-2.png` | 1191×1684 | 桌面成品第 2 页：联系人与电话被遮，标签保留 |
| 成品 | `mask-copy-v0.1.10-artifact-page-3.png` | 1191×1684 | 桌面成品旋转页：标题完整、代码列被遮 |
| 成品 | `mask-copy-v0.1.10-artifact-page-4.png` | 1191×1684 | 桌面成品第 4 页：附件说明被遮 |
| 手机成品 | `mask-copy-v0.1.10-mobile-artifact-page-1.png` | 1191×1684 | 手机实际下载件第 1 页：姓名/证件号/银行账号被遮 |
| 手机成品 | `mask-copy-v0.1.10-mobile-artifact-page-2.png` | 1191×1684 | 手机实际下载件第 2 页：联系人与电话被遮 |
| 手机成品 | `mask-copy-v0.1.10-mobile-artifact-page-3.png` | 1191×1684 | 手机实际下载件旋转页：标题完整、代码被遮 |
| 手机成品 | `mask-copy-v0.1.10-mobile-artifact-page-4.png` | 1191×1684 | 手机实际下载件第 4 页：附件说明被遮 |

打包：`assets/mask-copy-v0.1.10-screenshots.zip`，40 张、2455232 bytes、SHA-256 `9653eb9ecb8bd4eb730ac69d3238e6ef80a9d5f79af92588b174f55fa71d308c`。

手机缩放独立证据 `assets/evidence/mask-copy-v0.1.10-zoom.json`（同提交浏览器实测）：360 宽 100% `#editorFrame` 260px、160% 416px；390 宽 100% 290px、160% 464px，390 宽下 160% 仍大于视口。160% 时内容区左缘为 50px，横移 174px 到最右后右缘为 340px；框相对页图的比例在 100%/160% 间最大差 0.001946；保存并回访后 3 个框的内联百分比坐标完全一致。`mobile.zoom` 不写进 flow JSON，避免把未采到的键写成已采。

## 流程与交互

- 桌面记录 `82a6669d8181`：第 1 页点页建姓名、`N` 建银行账号、按钮建空白备注、再点页建证件号；第 2 页按钮建联系人、点页建电话；第 3 页 `N` 建旋转页框；第 4 页点页建附件说明。先只保存第 1 页时 2–4 页空页拦截；补齐后 4/4、2/2、1/1（90°）、1/1，导出 `830d8d463d69`。
- `ready.total_rows=8` 按 CSV 非空数据行统计，排除表头和空行；`total_rows_basis` 写入 flow JSON，桌面与手机共用该口径，手机为 7。
- 手机记录 `da1189be9bd7`：390 宽从 `/app` 上传，第 1 页按钮建姓名/证件号/银行账号 3 框，2–4 页补联系人/电话/旋转页代码/附件说明，共 7 框；导出 `8649cfc3ec2f`。从历史列表点已完成项后 `output_pages=4`、heading「脱敏副本」、下载链接 `/app/records/8649cfc3ec2f/download.pdf`。
- 手机实际下载：Playwright 触发「下载 masked-copy.pdf」，落盘 `assets/mask-copy-masked-v0.1.10-mobile.pdf`，205318 bytes、SHA-256 `9c6ff4640a1eadbe5059ca313b6249ecc2fea759570980f4f191b0b7dd92dd1a`；框 CSV 252 bytes、SHA-256 `0bbd2e3254dafe9938bec9fb41770966bed51799bc000f4316d6f2a0f5f79e3d`，7 行数据全部 `yes`。这不是桌面成品改名。
- 记录列表：`mask-copy-v0.1.10-history-1280.png` 和 `...-mobile-history-390.png` 同时出现「已导出」「可导出」「待确认」；草稿不再显示 `ok`。
- 设置：保存「罗总」「份」，刷新后两值仍在；桌面双列、手机单列。
- 保存重试：成功记录 `e3ced91be979` 前两次 abort、第三次实际发出并成功，刷新后框名「重试框」、坐标 60/170/230/28、确认状态不变；该记录数据库 status 为 `partial`，含义是保存重试成功，不是完整 4 页成品。全失败 `54bbc7c1bb5e` 三次 abort 后提示「网络不稳定，保存没成功；框位还在本页」，框位和 CSV 保留，移走拦截后手动保存并刷新仍是同一坐标。独立证据 `assets/evidence/mask-copy-v0.1.10-save-retry.json` 与 flow JSON 同源。
- 录屏：`assets/evidence/videos/mask-copy-v0.1.10-desktop.webm`（27.24s、1280×1200）、`mask-copy-v0.1.10-mobile.webm`（25.84s、390×844）。`assets/demo.gif` 从桌面录屏 2× 加速：880×825、82 帧、13.67s。

## 成品

- 桌面 `assets/mask-copy-masked-v0.1.10.pdf`：206450 bytes、SHA-256 `7b7f2cc7e6933cd09a6b3b86435812ffdbc212ec9da8fb253497776fd64503cc`；4 页图像层，raw 文本 3 个换行、strip 后 0 字符，附件 0；元数据为 `Title=830d8d463d69-masked`、`CreationDate=D:20261129111003Z`、`ModDate=D:20261129111003Z`，无 Author/Subject/Keywords/Producer 等源字段。
- 手机 `assets/mask-copy-masked-v0.1.10-mobile.pdf`：205318 bytes、SHA-256 `9c6ff4640a1eadbe5059ca313b6249ecc2fea759570980f4f191b0b7dd92dd1a`；4 页图像层，raw 文本 3 个换行、strip 后 0 字符，附件 0；元数据为 `Title=8649cfc3ec2f-masked`、`CreationDate=D:20261129111044Z`、`ModDate=D:20261129111044Z`。
- 桌面框 `assets/mask-copy-boxes-v0.1.10.csv`：295 bytes、SHA-256 `bf2ac91ab0f22fc5c423fb0c8822815a690b44dd2dcd18925a90e4d501cfaa63`，8 框 4/4、2/2、1/1、1/1。
- 手机框 `assets/mask-copy-boxes-v0.1.10-mobile.csv`：252 bytes、SHA-256 `0bbd2e3254dafe9938bec9fb41770966bed51799bc000f4316d6f2a0f5f79e3d`，7 框 3/3、2/2、1/1、1/1。
- 源 PDF：4 页、3863 bytes、SHA-256 `7c17914b57f4553fb05d9ebf4969db36c08a42c5db7d50c4727e448bc36b4af6`。
- 像素复核 `assets/evidence/mask-copy-v0.1.10-verification.json`：桌面/手机每个框内黑像素比例均为 1.0；框外与源页渲染的平均绝对差 0.030–0.097/页（框外分母），最大 41（抗锯齿边缘），保留区未被改动；旧全页分母同页为 0.030–0.091。算法和边界见 `docs/PIXEL-METRIC.md`。

## 五维初评

按 `docs/PRODUCT_STANDARD.md` 五维表，内部初评 **87/100，UI 25/30**：用户与产品 13/15（无外部试用）、功能与结果物 23/25（无 30 页压测）、UI 25/30（专用工作台、四宽度、焦点；手机键盘为视口模拟）、结构数据与可靠性 19/20（三套旧库、快照、失败路径、重试；弱网为 route 模拟）、经营维护 7/10（Docker/CI/安装；无收费和真实用户）。这是建设方自评，不代替审核签收。

## 未验证

- 手机触摸是 Playwright `has_touch` pointer 事件，不是真实手指；390×520 键盘为视口模拟。
- 慢网是 `route.abort()` 模拟，不是真实弱网抓包。
- 旧库覆盖 3 条 v0.1.2、4 条 v0.1.4 与 6 条 v0.1.7 记录，没有大批量迁移。
- 真实用户 0、真实模型 Key 0、30 页大文件/性能压测未做。

## 真实路由截图（D5）

- 截图不是离线模板渲染：同提交启动 uvicorn，SQLite 中创建真实暂停任务，Playwright 访问 `/app/review-tasks/{task_id}`。
- 宽度：1280 / 768 / 390 / 360；证据 JSON 同时记录取消 POST、恢复 POST 与完成态页面检查。

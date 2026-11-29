# UI 证据 · v0.1.4

本记录是 Mask Copy v0.1.4 同提交的浏览器证据。v0.1.4 新增截图由 Playwright 驱动本机 Chrome，从 `127.0.0.1:8027` 的真实服务操作后截取；输入是 `static/samples/mask-sample.pdf` 的 4 页真实文字层 PDF，框由页面点击、键盘或样例 CSV 写入，不是静态样张。

## v0.1.4 新增截图

| 文件 | 视口 | 场景 |
| --- | --- | --- |
| `mask-copy-v0.1.4-editor-empty-1280.png` | 1280×900 | 空框上传后的编辑器，4 页待确认 |
| `mask-copy-v0.1.4-editor-keyboard-1280.png` | 1280×900 | 点页加框 + N 加框，共 2 个框；一个已确认、标签已改、坐标输入可用 |
| `mask-copy-v0.1.4-editor-keyboard-390.png` | 390×844 | 手机打开同一条记录，2 个框仍在 |
| `mask-copy-v0.1.4-editor-zoom-1280.png` | 1280×900 | 160% 缩放后的编辑器 |
| `mask-copy-v0.1.4-retry-success.png` | 1280×900 | 前两次 POST 被 abort，第三次成功保存后的记录页 |
| `mask-copy-v0.1.4-retry-failed.png` | 1280×900 | 三次 POST 全失败，页面保留框位并提示手动重试 |
| `mask-copy-v0.1.4-preview-1280.png` | 1280×900 | 6 框预览，导出门槛满足 |
| `mask-copy-v0.1.4-final-1280.png` | 1280×900 | 实际导出后的成品页、原稿/成品切换、下载 |
| `mask-copy-v0.1.4-final-390.png` | 390×844 | 手机成品页 |
| `mask-copy-v0.1.4-legacy-1280.png` | 1280×900 | 上一版 v0.1.2 记录回访：2 页、4 框、旧产物可下载 |

## v0.1.4 已核对

- 点击页面落点加默认框；`N` 或「添加框」加框；方向键移动、Shift+方向键改大小；PageUp/PageDown 从第 1 页到第 2 页再回第 1 页；160% 缩放可用。
- 保存重试：`assets/evidence/mask-copy-v0.1.4-save-retry.json` 记录两次 abort 后第三次请求成功（requests=3），以及三次 abort 后框位仍在、CSV 仍有框、手动重试成功。
- 旧 v0.1.2 数据库：4 个框、2 页、每页 2 个已确认；旧产物 105155 bytes 可下载；保存旧框位后仍为 ok。

## v0.1.3 基线截图

以下 25 张页面截图和 4 张成品页图是 v0.1.3 的基线；v0.1.4 末改这些文件，只新增上面的 v0.1.4 文件。

## 页面截图

| 文件 | 视口 | 场景 |
| --- | --- | --- |
| `mask-copy-workbench-1280.png` | 1280×1000 | 工作台空态：上传区、可选框表、导出门槛、无记录 |
| `mask-copy-workbench-768.png` | 768×1000 | 工作台平板单列过渡 |
| `mask-copy-workbench-390.png` | 390×1000 | 工作台手机单列 |
| `mask-copy-workbench-360.png` | 360×1000 | 工作台窄屏，无横向滚动 |
| `mask-copy-editor-1280.png` | 1280×1000 | 空框上传后的直接画框编辑器，4 页全待确认 |
| `mask-copy-editor-768.png` | 768×1000 | 平板编辑器 |
| `mask-copy-editor-390.png` | 390×1000 | 手机编辑器，页图单列 |
| `mask-copy-editor-360.png` | 360×1000 | 窄屏编辑器 |
| `mask-copy-draw-1280.png` | 1280×1000 | 桌面拖出一个未保存框 |
| `mask-copy-draw-390.png` | 390×844 | 手机拖出框，保存前 |
| `mask-copy-editor-saved-1280.png` | 1280×1000 | 保存一个框后回到记录页 |
| `mask-copy-editor-saved-390.png` | 390×844 | 手机保存框位后 |
| `mask-copy-focus-1280.png` | 1280×1000 | 键盘 Tab 焦点落在「保存框位」，可见 `:focus-visible` 外框 |
| `mask-copy-final-1280.png` | 1280×1000 | 6 框导出完成：原稿/成品切换、下载、复核结果 |
| `mask-copy-final-390.png` | 390×844 | 手机成品页，4 页页图逐页可读 |
| `mask-copy-source-1280.png` | 1280×1000 | 结果页切到「原稿页图」 |
| `mask-copy-source-390.png` | 390×844 | 手机结果页切到「原稿页图」 |
| `mask-copy-blocked-1280.png` | 1280×1000 | 6 个框全未确认：导出按钮禁用，逐页状态待确认 |
| `mask-copy-blocked-390.png` | 390×844 | 手机同样禁用导出 |
| `mask-copy-server-blocked-1280.png` | 1280×1000 | 绕过禁用直接 POST，服务端 400，写出未确认页和框 |
| `mask-copy-server-blocked-390.png` | 390×844 | 手机服务端 400 |
| `mask-copy-settings-1280.png` | 1280×1000 | 桌面设置页 |
| `mask-copy-settings-ai-1280.png` | 1280×1000 | 桌面模型设置，Key 掩码和未配置状态 |
| `mask-copy-slownet-1280.png` | 1280×1000 | 保存请求被 abort，页面显示“网络不稳定，保存没成功；框位还在本页…” |
| `mask-copy-records-1280.png` | 1280×1000 | 记录列表 |

## 产物页图

| 文件 | 来源 | 用途 |
| --- | --- | --- |
| `mask-copy-artifact-page-1.png` | `data/artifacts/42cf34fb98dd/page-1.png` | 实际导出 PDF 第 1 页，姓名/银行账号已填黑 |
| `mask-copy-artifact-page-2.png` | `data/artifacts/42cf34fb98dd/page-2.png` | 第 2 页，联系人/电话已填黑 |
| `mask-copy-artifact-page-3.png` | `data/artifacts/42cf34fb98dd/page-3.png` | 第 3 页 `/Rotate 90`，整块文字被遮住 |
| `mask-copy-artifact-page-4.png` | `data/artifacts/42cf34fb98dd/page-4.png` | 第 4 页附件封面，附件说明已填黑 |

## 录屏

| 文件 | 场景 |
| --- | --- |
| `assets/video/mask-copy-v0.1.3-desktop.webm` | 1280：上传 4 页样例、空框进编辑器、拖框、保存、6 框导出、原稿/成品切换、异常禁用、设置页 |
| `assets/video/mask-copy-v0.1.3-mobile.webm` | 390：手机上传、拖框、保存、6 框导出、成品页、服务端 400 |

## 已核对的交互

- 空框上传不再 400；4 页都进入待确认，遮挡台页图来自真实上传文件。
- 桌面/手机都能在页面上拖框；保存后刷新记录页，框位还在。
- 每页状态条有 `已确认/总框数`；第 3 页显示 `90°`。有空页或未确认框时导出按钮禁用，服务端也返回 400。
- 结果页「成品页图」从实际导出 PDF 渲染；第 3 页旋转页整块黑，第 4 页附件封面仍是实际成品页。
- 手机保存/导出按钮 48px，添加框、上一页/下一页 44px；见 `mask-copy-v0.1.4-touch-targets-mobile.json`。
- 慢网用 Playwright `route.abort()` 模拟：前两次失败、第三次成功；三次全失败后框位保留，手动重试成功。没有在真实弱网链路上抓包。

## 未覆盖

- 手机触摸用 Playwright `has_touch` 的 pointer 事件模拟，没有在真实手机上用手指拖框。
- 旧数据库升级只覆盖 v0.1.2 证据库的 3 条旧记录；没有做大批量并发迁移。
- 未做真实用户试用、真实模型 Key、性能/30 页大文件压力测试；不宣称 85/100 或 UI 24/30。

# UI 证据 · v0.1.2

本仓 v0.1.2 的 9 张真实浏览器截图，均由 Playwright 驱动 Chrome、从本地 8021 服务实际操作后截取；输入是 `static/samples/mask-sample.pdf` 的 2 页真实文字层 PDF。

| 文件 | 视口 | 页面/场景 |
| --- | --- | --- |
| `assets/shots/mask-copy-workbench-1280.png` | 1280×1000 | 工作台：上传区、框表、导出门槛、最近记录 |
| `assets/shots/mask-copy-workbench-768.png` | 768×1000 | 工作台：平板单列过渡 |
| `assets/shots/mask-copy-workbench-390.png` | 390×1000 | 工作台：手机单列 |
| `assets/shots/mask-copy-workbench-360.png` | 360×1000 | 工作台：窄屏无横向溢出 |
| `assets/shots/mask-copy-preview-1280.png` | 1280×1000 | 遮挡预览：2 页页图、4 个黑框、逐页覆盖 |
| `assets/shots/mask-copy-preview-390.png` | 390×1000 | 遮挡预览：手机单列页图 |
| `assets/shots/mask-copy-final-1280.png` | 1280×1000 | 已导出：下载按钮、文本层为空、框清单 |
| `assets/shots/mask-copy-final-390.png` | 390×1000 | 已导出：手机交付态 |
| `assets/shots/mask-copy-blocked-1280.png` | 1280×1000 | 关键异常：`ok=no` 时阻止导出，页面顶部提示 |

另附 `mask-copy-artifact-page-1.png`、`-2.png`：由 `assets/mask-copy-masked-v0.1.2.pdf` 直接渲染，证明真实产物可打开、框位落在页面上。

## 已核对的交互

- 真实文件上传后，`/app/preview` 保存到 `data/uploads/`，不是 `size:0` 占位；预览页读取同一文件渲染页图。
- 预览页的框来自 CSV 坐标，按页宽/页高换算成百分比叠加；框与文本位置肉眼可核对。
- 点“确认并导出脱敏副本”后，服务重新读取源 PDF、填黑框、整页渲染成图像层 PDF；结果页提供可下载文件。
- `ok=no` 的框显示红色斜纹；点导出返回 400，不生成副本，页面顶部给出具体原因。
- 390 / 360 下工作台主按钮全宽，页图单列，无横向滚动；页脚和导航不溢出。
- 记录列表与下载路由经 pytest 覆盖；Markdown/CSV 导出不依赖截图。

## 未覆盖

- 真实用户试用、真实模型连接、弱网、手机键盘展开仍需实测。
- 本轮未跑本地测试以外的性能/大文件压力测试；30 页上限和 20 MB 上限只在代码与测试中约束。
- 不宣称 85/100、UI 24/30；该分数需按 v1.3 人工复核。

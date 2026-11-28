# 变更记录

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

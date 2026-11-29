# Mask Copy

**遮挡副本。上传有文字层的 PDF，直接在页面上画框；确认后重建图像层副本，并复核被遮文字、隐藏文字和附件不可提取。**

Mask Copy 只解决一个明确时刻：发出去之前，先看每一块遮挡是否盖住了该盖的字。输入是真实 PDF，输出是一份能打开、能复核的脱敏副本，不是覆盖率的文本对账。

## 真实样例

- 样例 PDF：`static/samples/mask-sample.pdf`，4 页、595×842 pt，含文字层、白色隐藏文字、`/Rotate 90` 旋转页和嵌入的 `settlement.csv` 附件。
- 样例框：`assets/mask-copy-boxes-v0.1.4.csv`，6 个框，覆盖姓名、银行账号、联系人、电话、旋转页内部编号和附件说明。
- 真实产物：`assets/mask-copy-masked-v0.1.4.pdf`（200067 bytes），4 页图像层 PDF，文本层和附件都为空。
- 复核：源文件 SHA-256 `7c17914b57f4553fb05d9ebf4969db36c08a42c5db7d50c4727e448bc36b4af6`；脱敏副本 SHA-256 `a62f85280bbd66110c2b4463d7a904d2db6012a84cb4c185a5500c994c802043`。
- 用 pypdfium2 对源文件提取 `LIN ZHIYUAN`、`6222 0202 0000 9876 543`、`+86 138 0000 1234`、`HIDDEN CODE 9988` 均命中；对输出提取为空白，上述字符串均不命中。


## 跑起来

```powershell
uv sync --locked
uv run python -m mask_copy web --port 8000
```

打开 `http://127.0.0.1:8000`，进入 `/app` 上传 PDF。数据库默认 `data/mask-copy.db`，可用 `MASK_COPY_DB` 覆盖；上传文件落在 `data/uploads/`，预览图在 `data/previews/`，导出副本在 `data/artifacts/`。

## 主流程

1. 上传一份有文字层的 PDF（≤20 MB、≤30 页）；框表可以留空。
2. 进入页面编辑器：桌面拖鼠标、手机拖手指画框；也可以点一下页面加默认框、按 `N` 加框、方向键移动、Shift+方向键改大小、Tab 改坐标和确认。可翻页、缩放、改名称、删除和保存。
3. 每一页至少一个框，且所有框都勾“确认”；有未确认框或空页时，导出按钮不可用，服务端也返回 400。
4. 点“确认并导出脱敏副本”。服务重新读取源 PDF，把框填黑，把整页渲染为图像层 PDF；导出后再用 pypdfium2 提取一次文本、读一次附件，非空则删除产物并拒绝交付。
5. 结果页可切换原稿页图和实际成品页图；成品图从导出的 PDF 重新渲染，不是原稿复用。
6. 结果页提供 `masked-copy.pdf` 下载、框清单 CSV、复核 Markdown。保存框位失败时，当前页框位保留；下一次点保存会重新发出请求。
7. 旧 `v0.1.2` 记录由 `normalize_record()` 补齐逐页状态和成品页图；旧 PDF 和旧产物字节不改，仍可下载。

## 边界与失败

- 有任一 `ok=no` 或任一页没有框：导出按钮不可用，直接请求也返回 400，提示具体页和框，不生成副本。
- 框越界、页号不存在、尺寸为 0、非整数：表单上方指出具体行和修复方式。
- 上传非 PDF、文件头不是 `%PDF`、超过 20 MB / 30 页：拒绝并保留表单，不落记录。
- 输出 PDF 是图像层：整页不可搜索，未遮挡文字也不再可复制。这是用“整份副本无文本层”换取脱敏确定性；如果业务要求未遮挡部分仍可搜索，本版本不满足。
- 扫描件没有文字层时预览会提示“未检测到文字层”，仍可遮挡，但不能用文本提取复核。
- 源文件里的隐藏文字、旋转页和附件会进入核验记录；输出附件必须为 0，否则拒绝交付。


## 页面

| 页面 | 路径 | 用途 |
| --- | --- | --- |
| 落地页 | `/` | 用途、文字样例、开始入口 |
| 工作台 | `/app` | 上传 PDF、可选坐标 CSV、最近记录 |
| 遮挡台 | `/app/records/{id}` | 直接画框、翻页缩放、确认、保存、导出 |
| 记录列表 | `/app/records` | 历史结果 |
| 下载副本 | `/app/records/{id}/download.pdf` | 实际脱敏 PDF |
| CSV / Markdown | `/app/records/{id}.csv`、`.md` | 框清单与复核记录 |
| AI 助手 | `/app/assistant` | 文本 → 框候选，逐条待确认 |
| 模型设置 | `/app/settings/ai` | Key 加密保存、掩码、测试连接 |
| 设置 | `/app/settings` | 显示名、默认单位 |
| 帮助 | `/help` | 数据位置、失败恢复 |

## AI 边界

助手通过 OpenAI 兼容的 `/chat/completions` 提取框字段候选，每条标“待确认”；文件本身不发送给模型，保存仍走原表单校验。未配置、鉴权失败、限流、超时或 JSON 不合法时保留原文。Key 以 Fernet 密文本机保存，页面只显示末四位。真实模型连接待用户用自己的 Key 验证，CI 只跑模拟响应。

## 工程

FastAPI + Jinja + SQLite + SQLAlchemy + Alembic + Pydantic + Typer，Python ≥3.10；PDF 渲染 `pypdfium2`，填黑与重建用 `Pillow`。分层 `domain/`、`app/`、`ports/`、`adapters/`、`iface/`；Web 与 CLI 共用 `app/service.execute`，真实 PDF 处理走 `app/service.preview` / `redact`。

```powershell
uv run ruff check .
uv run mypy mask_copy
uv run pytest
uv run alembic upgrade head
```

## 已知边界

- 本地单机版，无多用户登录；身份与偏好存 `data/settings.json`。
- 真实用户试用与收费假设尚未验证；不宣称 85/100 或 UI 24/30。
- 只支持 PDF；DOCX、图片型 PDF 的文字层复核不适用。
- 真实模型连接未由开发者 Key 代验，CI 用固定模拟响应。

## 许可

MIT。作者署名 shiyi。

## 界面证据

以下为本机实跑、Playwright + Chrome 无头截图的真实页面，不是效果图；同一提交的 v0.1.4：

![遮挡台键盘加框 1280](assets/shots/mask-copy-v0.1.4-editor-keyboard-1280.png)

![保存三次失败后的提示 1280](assets/shots/mask-copy-v0.1.4-retry-failed.png)

![原稿/成品对照 1280](assets/shots/mask-copy-v0.1.4-final-1280.png)

![旧 v0.1.2 记录回访 1280](assets/shots/mask-copy-v0.1.4-legacy-1280.png)

- v0.1.4 编辑器、手机、缩放、重试、旧记录和成品页图在 `assets/shots/mask-copy-v0.1.4-*.png`。
- 保存重试证据：`assets/evidence/mask-copy-v0.1.4-save-retry.json`；前两次失败、第三次成功，三次全失败后框位保留并手动重试成功。
- 旧数据库升级：`tests/fixtures/mask-copy-v0.1.2.db`；`uv run pytest` 的 `test_v012_database_upgrades_old_record_and_artifact` 打开旧记录、核对 4 个框、2 页确认状态和 105155 bytes 旧产物。
- 触区实测：`assets/mask-copy-v0.1.4-touch-targets.json`、`assets/mask-copy-v0.1.4-touch-targets-mobile.json`；手机保存/导出 48px，添加框、上一页/下一页 44px。
- 全部截图由真实上传的 4 页 PDF 和真实框坐标产生，非静态样张。

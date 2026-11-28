# Mask Copy

**遮挡副本。上传有文字层的 PDF，在页面上看见框位；确认后重建图像层副本，并复核被遮文字不可提取。**

Mask Copy 只解决一个明确时刻：发出去之前，先看每一块遮挡是否盖住了该盖的字。输入是真实 PDF，输出是一份能打开、能复核的脱敏副本，不是覆盖率的文本对账。

## 真实样例

- 样例 PDF：`static/samples/mask-sample.pdf`，2 页、595×842 pt，文字层 223 / 142 字。
- 样例框：`assets/mask-copy-boxes-v0.1.2.csv`，4 个框，覆盖姓名、证件号、联系人、账号。
- 真实产物：`assets/mask-copy-masked-v0.1.2.pdf`（105155 bytes），2 页图像层 PDF，文本层为空。
- 复核：源文件 SHA-256 `8aafd24c58ce8ba67c55bc157a1bdaf77e9aad32fa55fadf36f42f1217df9ff4`；脱敏副本 SHA-256 `1585cec7e680d258ecdd3eecdf3f707c0bb42e3935daa61526e66b398a9b519a`。
- 用 pypdfium2 对源文件提取 `LIN ZHIYUAN`、证件号、账号均命中；对输出提取为空白，上述字符串均不命中。

## 跑起来

```powershell
uv sync --locked
uv run python -m mask_copy web --port 8000
```

打开 `http://127.0.0.1:8000`，进入 `/app` 上传 PDF。数据库默认 `data/mask-copy.db`，可用 `MASK_COPY_DB` 覆盖；上传文件落在 `data/uploads/`，预览图在 `data/previews/`，导出副本在 `data/artifacts/`。

## 主流程

1. 上传一份有文字层的 PDF（≤20 MB、≤30 页）。
2. 填 `page,label,x,y,w,h,ok` 遮挡框；坐标单位 PDF 点，原点在页面左上角。
3. 提交后进入预览页：真实页图 + 框位叠加，逐页显示框数、确认面积、文字层字数。
4. 确认所有框 `ok=yes` 后点“确认并导出脱敏副本”。
5. 服务重新读取源 PDF，把框填黑，把整页渲染为图像层 PDF；导出后再用 pypdfium2 提取一次文本，非空则删除产物并拒绝交付。
6. 结果页提供 `masked-copy.pdf` 下载、框清单 CSV、复核 Markdown。

## 边界与失败

- 有任一 `ok=no`：预览页标红斜纹，导出按钮返回 400，提示“还有未确认的框”，不生成副本。
- 框越界、页号不存在、尺寸为 0、非整数：表单上方指出具体行和修复方式。
- 上传非 PDF、文件头不是 `%PDF`、超过 20 MB / 30 页：拒绝并保留表单，不落记录。
- 输出 PDF 是图像层：整页不可搜索，未遮挡文字也不再可复制。这是用“整份副本无文本层”换取脱敏确定性；如果业务要求未遮挡部分仍可搜索，本版本不满足。
- 扫描件没有文字层时预览会提示“未检测到文字层”，仍可遮挡，但不能用文本提取复核。

## 页面

| 页面 | 路径 | 用途 |
| --- | --- | --- |
| 落地页 | `/` | 用途、文字样例、开始入口 |
| 工作台 | `/app` | 上传 PDF、填框、最近记录 |
| 预览/结果 | `/app/records/{id}` | 页图叠加框、逐页覆盖、导出 |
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

以下为本机实跑、Playwright + Chrome 无头截图的真实页面，不是效果图；同一提交的 v0.1.2：

![工作台 1280](assets/shots/mask-copy-workbench-1280.png)

![遮挡预览 1280](assets/shots/mask-copy-preview-1280.png)

![导出副本 1280](assets/shots/mask-copy-final-1280.png)

![异常：未确认框阻止导出](assets/shots/mask-copy-blocked-1280.png)

- 工作台 1280 / 768 / 390 / 360 四宽度均已重截，见 `assets/shots/`。
- 预览页与导出页各有 390 宽截图；导出 PDF 首页/次页渲染在 `mask-copy-artifact-page-1.png`、`-2.png`。
- 全部截图由真实上传的 2 页 PDF 和真实框坐标产生，非静态样张。

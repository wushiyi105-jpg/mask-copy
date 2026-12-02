# Mask Copy · 可复核的 PDF 遮挡副本

[![test](https://github.com/wushiyi105-jpg/mask-copy/workflows/test/badge.svg)](https://github.com/wushiyi105-jpg/mask-copy/actions)
[![codecov](https://codecov.io/gh/wushiyi105-jpg/mask-copy/branch/master/graph/badge.svg)](https://codecov.io/gh/wushiyi105-jpg/mask-copy)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

![Mask Copy v0.1.10 桌面流程（v0.1.11 手机触控证据见下文）](assets/demo.gif)

发出 PDF 之前，先在真实页面上看见每一块遮挡，再交付一份能复核的副本。

Mask Copy 是一个本地 PDF 遮挡台：上传带文字层的 PDF，在页面上画框、逐页确认，导出整页图像层副本。它不让模型猜哪里敏感；导出后会重新提取文本、附件并检查元数据白名单，文本/附件未清干净或出现未允许元数据就拒绝交付。像素复核记录在证据 JSON，是复验步骤，不冒充运行时门禁。

## 功能特性

- **在真实页面上画框**：PDF 页图直接铺在编辑器里。手机默认「平移」，单指拖动查看 160% 宽页且不新增框；要遮字先切「画框」。桌面默认「画框」，鼠标或手指拖框；桌面还支持点页加框、`N`、添加框按钮、方向键移动、`Shift` + 方向键改大小、Enter 展开、PageUp/PageDown 翻页。坐标输入与页面拖动改同一组值。
- **逐页确认，空页拦住**：每页至少一个框，所有框都确认才能导出；UI 按钮禁用，服务端也返回 400。只保存第 1 页时，2–4 页空页会明确列在待处理里。
- **旋转页与非目标文字分开**：样例第 3 页是真正的 `/Rotate 90` 页面；框只盖竖排代码列，页标题 `ROTATED PAGE · INTERNAL COPY` 完整保留。
- **导出是重建，不是覆盖**：每页重新渲染为图像层 PDF，文字层、隐藏文字、嵌入附件和源文档元数据字段都不进入副本；再抽取一次文本、读取附件、检查元数据白名单做交付前复核。
- **结果可回访、可核对**：结果页并列/切换原稿页图与实际成品页图，提供 `masked-copy.pdf`、框清单 CSV、复核 Markdown；历史列表可重新打开实际成品，并从成品页真实下载。
- **草稿与成品分状态**：记录列表用「待确认／可导出／已导出」区分草稿、全框确认的预览和已出成品的记录，不再一律显示 `ok`。
- **保存失败不丢框位**：保存请求失败时提示「框位还在本页」，可手动重试；刷新后以数据库里的框位为准。
- **本地优先**：SQLite、上传文件、预览图、成品都留在本机；模型 Key 用 Fernet 加密保存，页面只显示末四位。没有 Key 时主流程照常可用。
- **Web + CLI**：网页完成画框、确认、导出；`python -m mask_copy sample` 用内置样例跑一次同样的领域流程；隐藏兼容别名保留在 CLI 回归里，公开文档只教 `sample`。

## 快速开始

```powershell
uv sync --locked
uv run python -m mask_copy sample
uv run python -m mask_copy web --port 8000
```

打开 `http://127.0.0.1:8000`，进入 `/app` 上传 `static/samples/mask-sample.pdf`。默认数据库 `data/mask-copy.db`，可用 `MASK_COPY_DB` 覆盖；上传文件在 `data/uploads/`，预览图在 `data/previews/`，导出副本在 `data/artifacts/`。

Docker：

```powershell
docker build -t mask-copy .
docker run --rm -p 127.0.0.1:8000:8000 mask-copy
```

容器内 `EXPOSE 8000`，命令与服务默认端口一致；CI 的 `docker` job 会构建镜像、启动容器并轮询 `http://127.0.0.1:8000/app`。**工作台没有登录**，quick start 只把端口绑到 `127.0.0.1`；不要改成 `0.0.0.0:8000` 暴露到局域网或公网。

### 真实样例

- 源 PDF `static/samples/mask-sample.pdf`：4 页、3863 bytes、SHA-256 `7c17914b57f4553fb05d9ebf4969db36c08a42c5db7d50c4727e448bc36b4af6`；含文字层、白色隐藏文字、`/Rotate 90` 旋转页和 `settlement.csv` 附件。
- v0.1.11 手机成品 `assets/mask-copy-masked-v0.1.11-mobile.pdf`：205857 bytes、SHA-256 `560ebd6330808fa4a29cd68b6c0e103c4a9393d6136b534dcb54e25c53df2f67`；4 页图像层、8 个框，新增框是第 1 页右侧 `右侧空白` 430/600/70/24。
- v0.1.11 手机框 `assets/mask-copy-boxes-v0.1.11-mobile.csv`：286 bytes、SHA-256 `ad35e1660ed9911366cd5fe837ea60b918e17aaf70e2d97b63b7e4405e832619`；8 行数据全部 `yes`。
- v0.1.10 桌面框 `assets/mask-copy-boxes-v0.1.10.csv`：8 个框、295 bytes、SHA-256 `bf2ac91ab0f22fc5c423fb0c8822815a690b44dd2dcd18925a90e4d501cfaa63`。第 1 页姓名/证件号/银行账号/空白备注，第 2 页联系人/电话，第 3 页旋转页内部编号，第 4 页附件说明。
- v0.1.10 桌面成品 `assets/mask-copy-masked-v0.1.10.pdf`：206450 bytes、SHA-256 `7b7f2cc7e6933cd09a6b3b86435812ffdbc212ec9da8fb253497776fd64503cc`；4 页图像层、strip 后文本 0 字符、附件 0、源文档元数据字段未继承。
- v0.1.10 手机成品 `assets/mask-copy-masked-v0.1.10-mobile.pdf`：205318 bytes、SHA-256 `9c6ff4640a1eadbe5059ca313b6249ecc2fea759570980f4f191b0b7dd92dd1a`；7 个框覆盖姓名、证件号、银行账号、联系人、电话、旋转页代码、附件说明。它是从历史列表 `8649cfc3ec2f` 成品页实际下载的，不是桌面成品改名。
- v0.1.10 手机框 `assets/mask-copy-boxes-v0.1.10-mobile.csv`：252 bytes、SHA-256 `0bbd2e3254dafe9938bec9fb41770966bed51799bc000f4316d6f2a0f5f79e3d`；7 行数据全部 `yes`。
- 记录：桌面编辑器 `82a6669d8181` → 成品 `830d8d463d69`；手机编辑器 `da1189be9bd7` → 成品 `8649cfc3ec2f`。v0.1.11 触控记录 `02f5aaa35101` → 成品 `1b535f0b646a`。
- 第 1 页证件号被黑条覆盖；第 3 页标题完整、代码被盖。框位避开标签行，保留姓名、证件号、银行账号等非目标标签。

## 为什么不用通用大模型直接问

把 PDF 丢给通用模型说「帮我脱敏」，会得到一段看起来很合理的回答，但它答不了下面四件事：

1. **模型不知道坐标，也不该猜**。哪些字要遮是业务判断，不是语言模型能替你确认的；Mask Copy 把画框、确认、导出拆成显式步骤，样例框只是默认起点。
2. **模型无法给你可复核的 PDF**。成品由 `pypdfium2` 重新渲染图像层，再抽文本、读附件、检查元数据白名单；文本/附件或元数据不符合就拒绝交付，不依赖模型说「已经遮好」。
3. **模型会漏掉旋转页、隐藏文字和附件**。这些不是自然语言里能看出来的东西；这里逐页处理旋转，输出附件必须为 0，隐藏文字在整页图像化后不再可提取。
4. **模型无法保证「每页都被确认」**。导出前逐页检查框数和确认状态，缺一页就拦住；这是流程约束，不是提示词能保证的。

模型在项目里只有一处辅助：从你粘贴的原文提取框字段候选，全部标「待确认」，文件本身不发送给模型，保存仍走原来的校验。没有 Key 时这块直接不可用，主流程不受影响。

## 适用场景

- **开户资料、联系人页、内部编号页**要发给外部，但不想把整份文字层和附件一起发出去。
- **带旋转页或附件的 PDF**：普通截图工具容易漏掉横向页、隐藏文字和附件，这里逐页确认并复核。
- **需要留一份可解释的交付记录**：框清单 CSV、复核 Markdown、实际成品页图都在同一条记录里。
- **单机处理敏感文件**：不希望上传到第三方 SaaS，数据和模型 Key 都留在本机。

不适合：要求「只遮一部分、其余仍可搜索复制」的场景——本版本整页图像化，未遮文字也不可搜索。这是用可搜索性换脱敏确定性。

## Roadmap

- **扫描件 OCR 辅助**：现在没有文字层时只能靠肉眼画框；后续可给出 OCR 文字框建议，但仍需人工确认。
- **批量任务**：一次上传多份 PDF，共用一套框模板；当前只做单文件。
- **框模板复用**：把常用页面布局存成模板，减少重复画框；需要先解决不同来源 PDF 的坐标差异。
- **可访问性**：给框列表补更完整的键盘焦点顺序和屏幕阅读器提示。
- **审计导出**：把每次保存、导出、失败重试写进一份可下载的时间线；现在记录在数据库和日志里。

## FAQ

**导出后为什么整页都不能搜索？**
因为成品是整页图像层，不是「只黑掉几个字、其余保留文本层」。这样隐藏文字、被遮文字和附件都不会残留；代价是未遮内容也不能复制。

**没有配置模型 Key 能用吗？**
能。上传、画框、确认、导出、历史回访全部本地运行；只有 AI 助手提取候选字段不可用。

**为什么每一页都要求至少一个框？**
防止漏页。哪怕某页没有敏感内容，也要显式建一个框并确认，或者先调整业务范围；空页会让导出按钮保持禁用。

**为什么桌面是 8 个框、手机是 7 个框？**
桌面样例多一个「空白备注」框，用来说明空白值也能显式确认；手机成品只覆盖 7 个目标字段。两者不是同一份成品，SHA 不同。

**核验范围到底覆盖什么？**
只覆盖已确认框内的值行：这些像素被填黑，文本层被移除，附件被清掉。框外的文字、图片和未框选内容仍可能出现在页图上，导出前要逐页核对框清单。

**扫描件没有文字层怎么办？**
仍然可以预览和画框，但无法用文本提取做交付复核，页面会提示「未检测到文字层」；这类文件需要人工复核成品页图。

**保存失败后框位会丢吗？**
不会。失败提示出现时，框位还在当前页和隐藏 CSV 里；重新点「保存框位」会再发一次请求。刷新后以数据库为准。

**旧版本数据库怎么升级？**
`alembic upgrade head` 到 `0002`；来源未知的旧记录标 `legacy-unknown`，不再冒充 `v0.1.2`。CI 对 v0.1.2、v0.1.4 和 v0.1.7 三套 fixture 分别做升级前后记录 ID、框坐标、确认状态和下载 SHA-256 对比；另跑一次故意失败的检查，确认 `pipefail` 能把 `tee` 后面的失败传播出去。

**Docker 验证了吗？**
CI 的 `docker` job 构建并启动容器、轮询 `/app`；本机未装 Docker，未重复跑。

## 命令参考

| 命令 | 作用 |
| --- | --- |
| `uv run python -m mask_copy web [--host 127.0.0.1] [--port 8000]` | 启动 Web 工作台，默认 8000 |
| `uv run python -m mask_copy sample [--json-out]` | 用内置样例跑一次领域流程 |
| `uv run alembic upgrade head` | 升级数据库到 `0002` |
| `uv run pytest` | 25 条测试 |
| `uv run coverage run --source=mask_copy -m pytest && uv run coverage report --fail-under=70` | 覆盖率门槛 70% |
| `uv run ruff check .` | 风格检查 |
| `uv run mypy mask_copy` | 类型检查 |
| `uv run pip-audit --skip-editable` | 依赖漏洞审计 |
| `MASK_COPY_DB=... uv run python scripts/legacy_snapshot.py` | 升级前快照旧库记录 |
| `MASK_COPY_DB=... uv run python scripts/check_legacy_db.py` | 升级后逐条比对记录、框位、确认与下载 SHA |

退出码：0 成功；1 运行错误；2 参数或输入错误。Web 端输入错误以 400 返回并在页面上指出具体页/框。

## 依赖说明

| 依赖 | 解决什么 | 不装会怎样 |
| --- | --- | --- |
| `fastapi` + `uvicorn` | Web 入口与 ASGI 服务 | 只能跑 CLI |
| `jinja2` | 服务端渲染工作台、编辑器、设置页 | 页面只能手写字符串 |
| `python-multipart` | 上传 PDF 表单 | `POST /app` 收不到文件 |
| `sqlalchemy` + `alembic` | 记录、框位、迁移版本 | 只能存 JSON，旧库无法正式升级 |
| `pydantic` | 输入与领域模型校验 | 坐标、页号错误会漏到渲染层 |
| `pypdfium2` | 读取页数/旋转/文字层，渲染预览和成品 | 无法处理真实 PDF |
| `pillow` | 图像层重建与黑条绘制 | 无法生成图像副本 |
| `cryptography` | 模型 Key 的 Fernet 加密 | Key 只能明文落盘 |
| `httpx` | 调用 OpenAI 兼容接口，带超时 | 助手请求可能卡死 |
| `typer` | CLI 子命令 | 只能手写参数解析 |
| `pytest` / `coverage` / `ruff` / `mypy` / `pip-audit` | 测试、覆盖率、风格、类型、漏洞审计 | CI 只剩「能启动」 |

## 工作原理

```mermaid
flowchart TD
    WEB["iface/web.py<br/>FastAPI + Jinja2"] --> SVC
    CLI["__main__.py<br/>Typer: web / sample"] --> SVC
    SVC["app/service.py<br/>preview / save boxes / redact"] --> DOMAIN
    DOMAIN["domain/engine.py<br/>parse_boxes / summarize"] --> PDF
    SVC --> DB[("SQLite<br/>records / settings")]
    PDF["adapters/pdf.py<br/>pypdfium2 + Pillow"] --> ART["data/artifacts/<br/>图像层 PDF"]
    PDF --> PREV["data/previews/<br/>逐页 PNG"]
    SVC --> STORE["iface/settings_store.py<br/>Fernet 加密 Key"]
```

三处取舍：

1. **框位是显式数据，不是模型输出**：坐标存在记录里，页面拖动、键盘、坐标输入改同一组值；服务端重新校验页号、越界和确认状态。
2. **交付前复核比生成更重要**：导出后重新打开成品，提取文本、附件并检查元数据白名单；文本/附件或未允许元数据不符合就删除产物并拒绝。页图不是「看起来黑了」，而是从成品 PDF 重新渲染；框内黑像素与框外差异作为证据流程单独核验。
3. **旧数据只升级结构，不改旧产物字节**：迁移只补来源和状态，不重写旧 PDF；CI 用快照逐条比对记录、框位、确认状态，再校验旧下载 SHA-256。

## 目录结构

```
mask-copy/
├── mask_copy/
│   ├── domain/        engine.py（框位解析与汇总）
│   ├── app/           service.py（预览 / 保存 / 导出 / 复核）
│   ├── adapters/      pdf.py  db.py  model_api.py
│   ├── iface/         web.py  config.py  settings_store.py
│   └── __main__.py    Typer: web / sample
├── templates/         index / mask_record / record / list / review / settings / help
├── static/            app.css  samples/mask-sample.pdf
├── migrations/        Alembic 0001 / 0002
├── scripts/           make_sample_pdf.py  legacy_snapshot.py  check_legacy_db.py  local_openai_stub.py  capture_review_v0112.py
├── tests/             29 条 + v0.1.2/v0.1.4/v0.1.7 fixtures
├── assets/            工作台 GIF、成品 PDF、框 CSV、shots/、evidence/
├── docs/              PAGES、UI-EVIDENCE、PIXEL-METRIC、V0.1.12-VERIFICATION、RELEASE-EVIDENCE-v0.1.11
├── README.md / README.en.md / SECURITY.md / CONTRIBUTING.md / CODE_OF_CONDUCT.md
├── Dockerfile / .dockerignore
└── .github/workflows/test.yml
```

## 质量与供应链

- **测试**：29 条，覆盖领域框位解析、PDF 文本层/附件/旋转、真实导出复核、v0.1.2/v0.1.4/v0.1.7 旧库升级、Web 主路径、文件端点收口、保存重试、复核台判断/解释/生成/工具轨迹与 `sample` CLI 兼容。
- **覆盖率**：本机 `coverage` 77%，CI `coverage report --fail-under=70` 低于 70% 直接失败；`coverage.xml` 作为工件保留。
- **Codecov**：`codecov/codecov-action@v4` 上传 `coverage.xml`；CI 运行后以 Actions 与 Codecov 页面为准。
- **静态检查**：`ruff check .` 全过；`mypy mask_copy` 21 个源文件无问题。
- **依赖审计**：`pip-audit --skip-editable` 在锁定环境无已知漏洞；`cryptography` 50.0.2、`pillow` 13.0.0、`pytest` 9.2.0。
- **旧库回归**：v0.1.2 / v0.1.4 两套 fixture 在 CI 里先快照、再 `alembic upgrade head`、再逐条比对记录和下载 SHA；空库升级同样保留，检查输出进入工件。
- **容器**：CI `docker` job 构建镜像并探活 `/app`；本机无 Docker，未本地重复。
- **真实用户与规模**：未做真实用户试用、30 页大文件压测和真实模型 Key 验证；不宣称 85/100 或 UI 24/30 已签收。
- **发布**：[v0.1.11 Release](https://github.com/wushiyi105-jpg/mask-copy/releases/tag/v0.1.11)（ID `462328815`，11 个新增/变更资产；v0.1.10 的 17 个未变资产保留在原 Release）。逐件 digest、tag 对象和 CI 见 `docs/RELEASE-EVIDENCE-v0.1.11.md`；v0.1.9、v0.1.10 的 tag/Release 均保持不动。

## 容器验证

Dockerfile 使用 `python:3.11-slim`，从 `ghcr.io/astral-sh/uv` 复制 `uv`，`uv sync --frozen --no-dev` 安装锁定依赖，`EXPOSE 8000`，CMD 为 `uvicorn mask_copy.iface.web:app --host 0.0.0.0 --port 8000`。CI 会构建、启动并轮询 `/app`。

## 界面证据

### v0.1.12 AI 复核台

复核台在记录页发起：模型只读页数、框位、待处理项、页面状态和工具返回，不读源 PDF/成品 PDF 字节、Key 与设置。高风险分支走 `record_context → pending_items → box_context → coverage_basis → finish` 五步；判断风险有下限，处置说明可编辑保存（乐观锁 409 回填）并导出 Markdown。6 张 1280/390 截图、逐项检查 JSON、导出 Markdown 与本地桩轨迹在 `assets/evidence/mask-copy-v0.1.12-review-ui.json`、`assets/shots/mask-copy-v0.1.12-review-*.png`，口径见 `docs/V0.1.12-VERIFICATION.md`。

### v0.1.11 手机触控平移

以下截图来自同一次 Playwright + Chrome 实测，服务 `127.0.0.1:8036`，编辑记录 `02f5aaa35101`，成品 `1b535f0b646a`。默认是平移模式，两个 44px 模式按钮明确分开；160% 下用真实 CDP 触控轨迹从页图左端滚到右端，框数保持 7；再切回画框新增第 8 框，保存回访后导出。

![默认平移模式 390](assets/shots/mask-copy-v0.1.11-mobile-mode-390.png)

![390 宽 160% 左端](assets/shots/mask-copy-v0.1.11-zoom-390-160-left.png)

![390 宽 160% 右端](assets/shots/mask-copy-v0.1.11-zoom-390-160-right.png)

![360 宽 160% 左端](assets/shots/mask-copy-v0.1.11-zoom-360-160-left.png)

![360 宽 160% 右端](assets/shots/mask-copy-v0.1.11-zoom-360-160-right.png)

![390 宽新增右侧空白框](assets/shots/mask-copy-v0.1.11-mobile-added-box-390.png)

- 390 宽：`scrollLeft` 0→174（`maxScrollLeft=174`），16 点触控，框数 7→7；右端 frame 右缘 340、内容右缘 341。
- 360 宽：`scrollLeft` 0→156（`maxScrollLeft=156`），16 点触控，框数 7→7；右端 frame 右缘 310、内容右缘 311。
- 平移模式下 `frame.pointerdown` 直接返回，不捕获指针、不新增框；触屏由 `touch-action:pan-x pan-y` 走原生滚动。
- 新增框 `右侧空白` 430/600/70/24，保存 POST 返回 303；回访仍为 8 框且坐标不变，导出 4 页 PDF/8 行 CSV。
- 证据与逐张 hash：`assets/evidence/mask-copy-v0.1.11-pan.json`；录屏 `assets/evidence/videos/mask-copy-v0.1.11-mobile-pan.webm`（13.2s、390×1200）；[截图包](https://github.com/wushiyi105-jpg/mask-copy/releases/download/v0.1.11/mask-copy-v0.1.11-mobile-screenshots.zip) 9 张、382071 bytes、SHA-256 `6e4c9fc9e6fb81595436048caecd65cfbbacc349cb196f5519fd2b1017f80c0a`，完整值见 `docs/V0.1.11-VERIFICATION.md`。

### v0.1.10 桌面历史

以下为本机 Playwright + Chrome 无头驱动真实服务的截图，不是效果图；同一提交的 v0.1.10，保留作未改动部分的既有复核：

![工作台上传 1280](assets/shots/mask-copy-v0.1.10-workbench-1280.png)

![四页 8 框全部确认 1280](assets/shots/mask-copy-v0.1.10-editor-page-1-1280.png)

![旋转页只遮代码 1280](assets/shots/mask-copy-v0.1.10-editor-page-3-1280.png)

![实际成品页 1280](assets/shots/mask-copy-v0.1.10-final-1280.png)

- 桌面完整流程 `assets/evidence/mask-copy-v0.1.10-flow.json`：记录 `82a6669d8181`，点页/`N`/按钮共建 8 框，先保存第 1 页时 2–4 页空页拦截，补齐后 4/4、2/2、1/1（90°）、1/1，导出 `830d8d463d69`，历史回访 4 页成品。`ready.total_rows=8` 按 CSV 非空数据行统计，并记录 `total_rows_basis`；手机 `mobile.ready.total_rows=7` 共用同一口径。
- 手机流程：从 `/app` 上传，390 宽建 7 框（第 1 页姓名/证件号/银行账号 3 个，第 2 页联系人/电话 2 个，第 3/4 页各 1 个），记录 `da1189be9bd7`，导出 `8649cfc3ec2f`；从历史列表点已完成项，实际打开 4 页成品并从成品页下载手机 PDF/CSV。焦点截图 `mask-copy-v0.1.10-mobile-focus-keyboard-390.png` 为 390×520 视口模拟，不冒充真实 OS 键盘。缩放证据另见 `assets/evidence/mask-copy-v0.1.10-zoom.json`：360 宽 100%/160% 的 `#editorFrame` 为 260/416px，390 宽为 290/464px（160% 大于 390px 视口）；160% 时左缘 50px，横移 174px 到最右后右缘 340px，框位比例最大差 0.001946，保存回访 3 个框坐标一致。`mobile.zoom` 不写进 flow JSON。
- 记录列表：`mask-copy-v0.1.10-history-1280.png` 与 `...-mobile-history-390.png` 同时出现「已导出」「可导出」「待确认」；草稿不再显示 `ok`。
- 录屏：`assets/evidence/videos/mask-copy-v0.1.10-desktop.webm`（27.24s、1280×1200）与 `...-mobile.webm`（25.84s、390×844）；`assets/demo.gif` 为桌面录屏 2× 加速、880×825、82 帧、13.67s。
- 四宽度：`mask-copy-v0.1.10-final-360/390/768/1280.png`；设置保存后刷新见 `...-settings-1280.png` 与 `...-settings-390.png`。
- 保存重试：成功记录 `e3ced91be979` 前两次 abort、第三次发出并成功；该记录数据库 status 为 `partial`，含义是保存重试成功，不是完整 4 页成品；全失败 `54bbc7c1bb5e` 三次 abort 后框位与 CSV 保留，手动保存恢复。详见 `assets/evidence/mask-copy-v0.1.10-save-retry.json`。
- 成品页图：桌面/手机各 4 页，文件在 `assets/shots/mask-copy-v0.1.10-(mobile-)artifact-page-1..4.png`；第 1 页银行账号和证件号已遮，第 2 页电话已遮，第 3 页标题保留、代码被盖。
- 截图包：`assets/mask-copy-v0.1.10-screenshots.zip`，40 张、2455232 bytes、SHA-256 `9653eb9ecb8bd4eb730ac69d3238e6ef80a9d5f79af92588b174f55fa71d308c`。
- 像素复核：桌面/手机每个框内黑像素比例均为 1.0；框外与源页渲染平均绝对差 0.030–0.097/页（框外分母；旧全页分母为 0.030–0.091），最大 41（抗锯齿边缘）；raw 文本 3 个换行、strip 后 0 字符，附件 0，只保留 `Title`/`CreationDate`/`ModDate`。算法与边界见 `docs/PIXEL-METRIC.md`，数据见 `assets/evidence/mask-copy-v0.1.10-verification.json`。

## 作者

John Abuhl · 邮箱 JohnAbuhl@outlook.com

MIT License，见 [LICENSE](./LICENSE)。





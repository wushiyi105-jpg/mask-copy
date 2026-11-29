# mask-copy v0.1.11 Release 证据

日期：2026-11-29。本文记录 v0.1.11 的 tag、Release、11 个资产的 GitHub digest、tag CI、Codecov，以及 v0.1.9/v0.1.10 未移动复核。所有 API 与下载链接均为 GitHub 公开资源。

## 版本与远端对象

| 项 | v0.1.11 | v0.1.10（保持不动） | v0.1.9（保持不动） |
| --- | --- | --- | --- |
| 代码提交 | `1a979588c124a655c3353b3ef0c9fc5a4e38f659` | `910dfcec094f1a4ca108618c868ead058e7d2168` | `bf7de8fbf24720db259f3a059f5cf4632fb95867` |
| 远端 tag ref 对象 | `06836082078bd1be2f3a55019ce90794e4119e78`（annotated tag） | `17479a9e261838c78ab6a5fc7cad82318083218a`（annotated tag） | `60ebe502d08e24b44db951772fcd3f3d1be965b7`（annotated tag） |
| tag 指向 | `1a979588c124a655c3353b3ef0c9fc5a4e38f659`（commit） | `910dfcec094f1a4ca108618c868ead058e7d2168`（commit） | `bf7de8fbf24720db259f3a059f5cf4632fb95867`（commit） |
| tagger | shiyi `<wushiyi105@users.noreply.github.com>` | shiyi | shiyi |
| tag 时间 | 2026-11-29T12:18:01Z | 2026-11-29T11:25:21+08:00 | 2026-11-29T10:36:29+08:00 |
| tag message | `mask-copy v0.1.11: mobile draw/pan touch mode` | `mask-copy v0.1.10: mobile zoom evidence and pixel metric` | `Mask Copy v0.1.9: close v0.1.8 audit findings` |
| Release ID | `462328815` | `462298071` | `462271194` |
| Release 名称 | `mask-copy v0.1.11 — mobile draw/pan touch` | `mask-copy v0.1.10 — mobile zoom evidence and pixel metric` | `Mask Copy v0.1.9` |
| Release target | `1a979588c124a655c3353b3ef0c9fc5a4e38f659` | `910dfcec094f1a4ca108618c868ead058e7d2168` | `master` |
| 发布时间 | 2026-11-29T12:20:47Z | 2026-11-29T11:28:35Z | 2026-11-29T10:41:39Z |
| 资产数 | 11 |
| post-tag 文档提交 | `195d821980e5f598dd39f41e65953eb1d44f35b5`（README、docs、证据文件；不改业务代码） | 17 | 15 |

v0.1.11 发布后重新读取旧对象：

- v0.1.11 Release 首次发布时间为 `2026-11-29T12:20:47Z`；因 `pan.json` 源文件哈希口径修正，删除并重传该 JSON 与 `SHA256SUMS`，当前 `updated_at=2026-11-29T12:25:24Z`，tag/target 未变，资产仍为 11。
- v0.1.10 tag ref 仍为 `17479a9e261838c78ab6a5fc7cad82318083218a`，Release `462298071` 仍为 17 个资产、`updated_at=2026-11-29T11:28:35Z`。
- v0.1.9 tag ref 仍为 `60ebe502d08e24b44db951772fcd3f3d1be965b7`，Release `462271194` 仍为 15 个资产、`updated_at=2026-11-29T10:41:39Z`。
- v0.1.8 Release `462236420`、tag 目标 `53e0821` 未触碰。

独立读取端点：

- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/releases/462328815`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/releases/462298071`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/releases/462271194`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/git/ref/tags/v0.1.11`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/git/tags/06836082078bd1be2f3a55019ce90794e4119e78`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/actions/runs/46261543732`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/actions/runs/46261543732/jobs`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/actions/runs/46261543732/artifacts`

## v0.1.11 tag CI

tag `v0.1.11` 的 push 触发 run `46261543732`，分支 `v0.1.11`，head `1a979588c124a655c3353b3ef0c9fc5a4e38f659`，状态 `completed / success`，开始 `2026-11-29T12:18:06Z`，结束 `2026-11-29T12:19:04Z`。

| job | ID | 结果 | 时间（Z） |
| --- | ---: | --- | --- |
| test | `141342139994` | success | 12:18:09–12:19:03 |
| docker | `141342140163` | success | 12:18:08–12:18:33 |

CI 原工件：

| 项 | 值 |
| --- | --- |
| artifact 名称 | `pytest-report` |
| artifact ID | `15310615739` |
| 大小 | `14797` bytes |
| GitHub digest | `sha256:a97b759857d607878046ef9ed44e98555576b1c74e5e92d0545815787019a41b` |
| 下载 | https://github.com/wushiyi105-jpg/mask-copy/actions/runs/46261543732/artifacts/15310615739 |
| 完整日志 | Release 资产 `ci-run-46261543732.log`（97234 bytes）；`ci-run.txt` 为摘要 |

tag CI 门禁：

- `ruff check .`：`All checks passed!`
- `pip-audit`：`No known vulnerabilities found`
- `mypy mask_copy`：`Success: no issues found in 20 source files`
- `pytest`：25 passed、0 failed、0 errors、0 skipped；JUnit `tests="25"`。
- `coverage`：728/942 行、77.28%；`coverage.xml` 的 `line-rate=0.7728`。
- Docker：镜像内 `mask-copy==0.1.11 (from file:///app)`；容器 `GET /app HTTP/1.1 200 OK`。
- 迁移：v0.1.2/v0.1.4/v0.1.7 fixture 正式升级、空库升级、负例拦截均通过；原文见 `legacy-v0.1.11-ci-checks.txt`。

本机同提交门禁：25 passed、728/942=77.28%、ruff 全过、mypy 20 files 0 issue、`pip-audit --skip-editable` 无已知漏洞。本机 JUnit/coverage 只作对照，不替代 CI。

## Codecov

- 提交页：https://app.codecov.io/github/wushiyi105-jpg/mask-copy/commit/1a979588c124a655c3353b3ef0c9fc5a4e38f659
- API：`https://api.codecov.io/api/v2/github/wushiyi105-jpg/repos/mask-copy/commits/1a979588c124a655c3353b3ef0c9fc5a4e38f659`
- 状态：`state=complete`、`ci_passed=true`、`branch=master`、`sessions=2`（同 SHA 的两次上传，第二次为 tag CI）。
- Codecov totals：14 files、998 lines、805 hits、193 misses、coverage `80.66%`。
- 本机/CI `coverage.py` totals：942 statements、728 hit、214 miss、`77.28%`。

两个百分比来自不同的行集合：Codecov 的 pycoverage 插件按 998 行口径统计，`coverage report` 按 statement 口径统计 942 行；同一份 `coverage.xml` 上传。报告以 77.28% 为主，Codecov 的 80.66% 作为平台口径附注。

## v0.1.11 的 11 个资产（逐件 GitHub digest）

下载模板：`https://github.com/wushiyi105-jpg/mask-copy/releases/download/v0.1.11/<资产名>`。

| # | 资产 | 字节 | GitHub digest | API 资产 ID |
| --- | --- | ---: | --- | --- |
| 1 | `ci-run-46261543732.log` | 97234 | `sha256:f0a27a4999eeca7c23ec6a7e056c72949c6e1d721a20bd56baeba31ecf564cd4` | 808292494 |
| 2 | `ci-run.txt` | 562 | `sha256:59bc3432f622fdb62d0813fce18289bc50a9b72b56c8dbde7ea5a96ab4a29111` | 808292569 |
| 3 | `coverage-v0.1.11-ci.xml` | 37867 | `sha256:7129830e9c427196c818f5665d8bece2931356afcfde60cad48b45f4e7eef354` | 808292655 |
| 4 | `junit-v0.1.11-ci.xml` | 2915 | `sha256:20e631ae85f3d650f70c2cf0b232889c679e0554837b80dcd1bd1481ce9f5dea` | 808292713 |
| 5 | `legacy-v0.1.11-ci-checks.txt` | 2282 | `sha256:9803ac2df45dfaaf6d41a05f7090b1960cb2b49c047e6bf2e76d2f6a494f77aa` | 808292775 |
| 6 | `mask-copy-boxes-v0.1.11-mobile.csv` | 286 | `sha256:ad35e1660ed9911366cd5fe837ea60b918e17aaf70e2d97b63b7e4405e832619` | 808292848 |
| 7 | `mask-copy-masked-v0.1.11-mobile.pdf` | 205857 | `sha256:560ebd6330808fa4a29cd68b6c0e103c4a9393d6136b534dcb54e25c53df2f67` | 808292901 |
| 8 | `mask-copy-v0.1.11-mobile-pan.webm` | 1256816 | `sha256:588ac56e9186c91907f00d8b165d66bc8ac8902e0e9f96400f830e4adb749e7c` | 808292984 |
| 9 | `mask-copy-v0.1.11-mobile-screenshots.zip` | 382071 | `sha256:6e4c9fc9e6fb81595436048caecd65cfbbacc349cb196f5519fd2b1017f80c0a` | 808293085 |
| 10 | `mask-copy-v0.1.11-pan.json` | 15563 | `sha256:a092f49ff5dd0bca22ecae23e352f5c4801c963b2d19e6d8e98bc547a65acfb8` | 808305666 |
| 11 | `SHA256SUMS-v0.1.11.txt` | 951 | `sha256:bc6d6dd3240e4c18914e89b09dfea80a3aa7ba2e36a153b287482859c6c86abe` | 808305725 |

独立下载复核：11 个资产全部从 `browser_download_url` 重新下载，HTTP 2xx，实际字节数与 API `size` 一致，重算 SHA-256 与 GitHub `digest` 全部相同（`all_match=true`）。截图包为 9 张 PNG、382071 bytes；webm 为 390×1200、13.2s；PDF 4 页、附件 0、strip 后文本 0，元数据 `Title=1b535f0b646a-masked`、`CreationDate=ModDate=D:20261129120627Z`。

`mask-copy-v0.1.11-pan.json` 首次发布时把源文件 SHA-256 算成了本机 checkout 字节（含 CRLF）；发布后改为按 tag 提交 `1a97958` 的 git blob（canonical LF）计算，并加入 `code_commit` 与 `source_hash_basis`，因此删除旧资产并重新上传该 JSON 与 `SHA256SUMS`。上表已是替换后的当前 digest；Release 首次 `published_at` 不变，`updated_at` 因这次资产替换而更新。代码 tag 仍指向 `1a97958`，未移动。

## 为什么是 11 个资产

v0.1.10 复核已明确「其余已核对证据可引用，不要求重复提交未变资产」。v0.1.11 只改手机模式切换，桌面成品 PDF/CSV、40 张历史截图、GIF、旧库快照、Docker 结构等未变；因此本 Release 只带：

- 新增/重采的手机证据：PDF、CSV、`pan.json`、9 张截图 ZIP、13.2s webm。
- 本次 tag CI 的新日志、JUnit、coverage、legacy checks 与校验清单。
- 不复制 v0.1.10 Release 的 17 个资产；其桌面 PDF/CSV（`7b7f2cc7…`、`bf2ac91a…`）、40 张截图 ZIP（`9653eb9e…`）、GIF（`fd5c80c7…`）仍可从 `releases/tag/v0.1.10` 读取。
- 因此「资产数 11」不是丢件，而是只发新增/变更件；`docs/V0.1.11-VERIFICATION.md` 逐项说明沿用了哪些旧结论。

## 回退项落点

| 复核意见 | 本版证据 |
| --- | --- |
| 页图 `touch-action:none`、按下即画框并捕获 | `mode-draw` 才 none，`mode-pan` 为 `pan-x pan-y`；`frame.pointerdown` 非 draw 直接 return。 |
| 缺少清楚可操作的平移控件 | `#modeDraw`/`#modePan` 两个 44px 按钮、`aria-pressed`、默认触屏 pan、提示文案；截图 `...mobile-mode-390.png`、`...draw-mode-390.png`。 |
| 没有用户触控从左到右的轨迹 | `pan.json` 的 390/360 各 16 点 CDP `touchStart/Move/End`，`scrollLeft` 0→174/0→156，框数 7→7；左右截图 hash 不同。 |
| 右侧新增/调整框、保存回访、导出 | `右侧空白` 430/600/70/24；POST 303；回访 8 框坐标不变；导出 `1b535f0b646a`，4 页 PDF/8 行 CSV。 |
| 旧 tag/Release 不得移动 | v0.1.9/v0.1.10 ref 与 Release `updated_at`、资产数均未变。 |

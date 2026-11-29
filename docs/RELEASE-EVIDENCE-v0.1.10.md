# mask-copy v0.1.10 Release 证据

日期：2026-11-29。本文记录 v0.1.10 的 tag、Release、CI、17 个资产的 GitHub digest，以及 v0.1.9 的 15 个资产在 v0.1.10 发布后的未变更复核。所有 API 与下载链接均为 GitHub 公开资源，不需要仓库权限即可读取。

## 版本与远端对象

| 项 | v0.1.10 | v0.1.9（保持不动） |
| --- | --- | --- |
| 代码提交 | `910dfcec094f1a4ca108618c868ead058e7d2168` | `bf7de8fbf24720db259f3a059f5cf4632fb95867` |
| 远端 tag ref 对象 | `17479a9e261838c78ab6a5fc7cad82318083218a`（annotated tag） | `60ebe502d08e24b44db951772fcd3f3d1be965b7`（annotated tag） |
| tag 指向 | `910dfcec094f1a4ca108618c868ead058e7d2168`（commit） | `bf7de8fbf24720db259f3a059f5cf4632fb95867`（commit） |
| tagger | shiyi `<wushiyi105@users.noreply.github.com>` | shiyi `<wushiyi105@users.noreply.github.com>` |
| tag 时间 | 2026-11-29T11:25:21+08:00 | 2026-11-29T10:36:29+08:00 |
| tag message | `mask-copy v0.1.10: mobile zoom evidence and pixel metric` | `Mask Copy v0.1.9: close v0.1.8 audit findings` |
| Release ID | `462298071` | `462271194` |
| Release 名称 | `mask-copy v0.1.10 — mobile zoom evidence and pixel metric` | `Mask Copy v0.1.9` |
| Release target | `910dfcec094f1a4ca108618c868ead058e7d2168` | `master` |
| 发布时间 | 2026-11-29T11:28:35Z | 2026-11-29T10:41:39Z |
| 资产数 | 17 | 15 |
| URL | https://github.com/wushiyi105-jpg/mask-copy/releases/tag/v0.1.10 | https://github.com/wushiyi105-jpg/mask-copy/releases/tag/v0.1.9 |

v0.1.8 Release `462236420`、tag 目标 `53e0821` 同样未移动。v0.1.10 发布后重新读取 `releases/462271194`：ID 仍为 `462271194`，`updated_at` 仍是 `2026-11-29T10:41:39Z`，15 个资产的 ID、字节数、digest 全部与发布前一致；tag ref 仍指向 `60ebe502d08e24b44db951772fcd3f3d1be965b7`。

独立读取端点：

- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/releases/462298071`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/releases/462271194`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/git/ref/tags/v0.1.10`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/git/ref/tags/v0.1.9`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/git/tags/17479a9e261838c78ab6a5fc7cad82318083218a`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/git/tags/60ebe502d08e24b44db951772fcd3f3d1be965b7`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/actions/runs/46257180577`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/actions/runs/46257180577/jobs`
- `https://api.github.com/repos/wushiyi105-jpg/mask-copy/actions/runs/46257180577/artifacts`

## v0.1.10 tag CI

tag `v0.1.10` 的 push 触发 run `46257180577`，分支 `v0.1.10`，head `910dfcec094f1a4ca108618c868ead058e7d2168`，状态 `completed / success`，开始 `2026-11-29T11:25:36Z`，结束 `2026-11-29T11:26:30Z`。

| job | ID | 结果 | 时间（UTC） |
| --- | ---: | --- | --- |
| test | `141328359373` | success | 11:25:39–11:26:30 |
| docker | `141328359196` | success | 11:25:38–11:26:00 |

CI 原工件：

| 项 | 值 |
| --- | --- |
| artifact 名称 | `pytest-report` |
| artifact ID | `15308417466` |
| 大小 | `14800` bytes |
| GitHub digest | `sha256:a6eb650c5c833690f16d6847ad859ae9f212fc8feb293e4c540d357d9ad54276` |
| 下载 | https://github.com/wushiyi105-jpg/mask-copy/actions/runs/46257180577/artifacts/15308417466 |
| 完整日志 | Release 资产 `ci-run-46257180577.log`（127459 bytes）；`ci-run.txt` 为摘要 |

tag CI 门禁：

- `ruff check .`：`All checks passed!`
- `pip-audit`：`No known vulnerabilities found`
- `mypy mask_copy`：`Success: no issues found in 20 source files`
- `pytest`：25 passed、0 failed、0 errors、0 skipped；JUnit `tests="25"`。
- `coverage`：728/942 行、77.28%；`coverage.xml` 的 `line-rate=0.7728`。
- Docker：镜像内 `mask-copy==0.1.10 (from file:///app)`；容器 `uvicorn` 启动后 `GET /app HTTP/1.1 200 OK`。
- 迁移：v0.1.2/v0.1.4/v0.1.7 fixture 正式升级、空库升级、负例拦截均通过；原文见 `legacy-v0.1.10-ci-checks.txt`。

本机同提交门禁：25 passed、coverage 728/942=77.28%、ruff 全过、mypy 20 files 0 issue、`pip-audit --skip-editable` 无已知漏洞。本机 JUnit 与 coverage 原文件为 `data/local-v0110-junit.xml`、`data/local-v0110-coverage.xml`，只作对照，不替代 CI。

## Codecov

- 提交页：https://app.codecov.io/github/wushiyi105-jpg/mask-copy/commit/910dfcec094f1a4ca108618c868ead058e7d2168
- API：`https://api.codecov.io/api/v2/github/wushiyi105-jpg/repos/mask-copy/commits/910dfcec094f1a4ca108618c868ead058e7d2168`
- 状态：`state=complete`、`ci_passed=true`、`branch=master`、`sessions=2`（同 SHA 的两次上传，第二次为 tag CI）。
- Codecov totals：14 files、998 lines、805 hits、193 misses、coverage `80.66%`。
- 本机/CI `coverage.py` totals：942 statements、728 hit、214 miss、`77.28%`。

两个百分比来自不同的行集合：Codecov 的 pycoverage 插件按其可执行行口径统计 998 行，`coverage report` 按 statement 口径统计 942 行；同一份 `coverage.xml` 上传，没有对 0.097 像素口径或测试结果做二次修改。报告以本地/CI 的 77.28% 为主，Codecov 的 80.66% 作为平台口径附注。

## v0.1.10 的 17 个资产（逐件 GitHub digest）

下载模板：`https://github.com/wushiyi105-jpg/mask-copy/releases/download/v0.1.10/<资产名>`。

| # | 资产 | 字节 | GitHub digest | API 资产 ID |
| --- | --- | ---: | --- | --- |
| 1 | `ci-run-46257180577.log` | 127459 | `sha256:3484bb8bcc773e18a6e57667fcc724489791cf37e5d6d7ec69c78fc5a3789176` | 808144049 |
| 2 | `ci-run.txt` | 820 | `sha256:967ef5f74fc74c74cf8258ab2f0aa346ea301243566e5369d5f94a2b6ab0f648` | 808144050 |
| 3 | `coverage-v0.1.10-ci.xml` | 37867 | `sha256:780e22b5033f0918772008ede29b39ee420c29ca04e7894f61fe8866ecbb132a` | 808144076 |
| 4 | `demo.gif` | 5796285 | `sha256:fd5c80c7eedafbd0226f7e9dad5079dc2d109c91ac6ce7c22f2f522aa4c57674` | 808144048 |
| 5 | `junit-v0.1.10-ci.xml` | 2915 | `sha256:60c10f991cf9b29a2b6315a409b775dce24c200a59bd94831ee167231448de26` | 808144067 |
| 6 | `legacy-v0.1.10-ci-checks.txt` | 2429 | `sha256:cf9731e7e2168d00a952b7ff2b1769f5de40107dbe9a745de0919fde4242544d` | 808144128 |
| 7 | `mask-copy-boxes-v0.1.10-mobile.csv` | 252 | `sha256:0bbd2e3254dafe9938bec9fb41770966bed51799bc000f4316d6f2a0f5f79e3d` | 808144145 |
| 8 | `mask-copy-boxes-v0.1.10.csv` | 295 | `sha256:bf2ac91ab0f22fc5c423fb0c8822815a690b44dd2dcd18925a90e4d501cfaa63` | 808144170 |
| 9 | `mask-copy-masked-v0.1.10-mobile.pdf` | 205318 | `sha256:9c6ff4640a1eadbe5059ca313b6249ecc2fea759570980f4f191b0b7dd92dd1a` | 808144174 |
| 10 | `mask-copy-masked-v0.1.10.pdf` | 206450 | `sha256:7b7f2cc7e6933cd09a6b3b86435812ffdbc212ec9da8fb253497776fd64503cc` | 808144210 |
| 11 | `mask-copy-v0.1.10-desktop.webm` | 5963374 | `sha256:3970ca164126d11550c91501c92656cbe5458607853673ae0e52b546fa4cb7be` | 808144217 |
| 12 | `mask-copy-v0.1.10-flow.json` | 6975 | `sha256:4eb0b6a244fe4070849f0a46fa4a300b9e002ce5508eb4f664db5439ff9e8169` | 808144276 |
| 13 | `mask-copy-v0.1.10-mobile.webm` | 2892829 | `sha256:e2dea055295399a2f9ce21aaa028f0e80cb3d510b88074a2b860e9d1d629dd78` | 808144287 |
| 14 | `mask-copy-v0.1.10-save-retry.json` | 1606 | `sha256:503e1052be8d40b67f92c5ac5b298ac3d319a58656221b7010d847f75d2f1099` | 808144312 |
| 15 | `mask-copy-v0.1.10-screenshots.zip` | 2455232 | `sha256:9653eb9ecb8bd4eb730ac69d3238e6ef80a9d5f79af92588b174f55fa71d308c` | 808144323 |
| 16 | `mask-copy-v0.1.10-verification.json` | 4870 | `sha256:428279c2d4fbeb9c316f697e860797c89cc1a64991709d81a51b43fe60f6a515` | 808144402 |
| 17 | `mask-copy-v0.1.10-zoom.json` | 33041 | `sha256:92457418466bb1210f520490498fd6c05aec68d08c1b52f894213059a714610f` | 808144431 |

独立下载复核：17 个资产全部从 `browser_download_url` 重新下载，HTTP 2xx，实际字节数与 API `size` 一致，重算 SHA-256 与 GitHub `digest` 全部相同（`all_match=true`）。其中 `mask-copy-v0.1.10-screenshots.zip` 为 40 张 PNG、2455232 bytes；`demo.gif` 为 880×825、82 帧、13.67s；两段 webm 分别为 27.24s/1280×1200 与 25.84s/390×844。

## v0.1.9 的 15 个资产（发布后未变更）

以下数据重新读取自 `releases/462271194`，与 v0.1.10 发布前的快照逐件比对：资产 ID、字节数、digest 均未变。

| # | 资产 | 字节 | GitHub digest | API 资产 ID |
| --- | --- | ---: | --- | --- |
| 1 | `ci-run.txt` | 662 | `sha256:cdab32aa8ae698c2e9bc9d3d4d45e098b3968b57d9eae2e04de89e8039d08487` | 808015823 |
| 2 | `coverage-v0.1.9-ci.xml` | 37867 | `sha256:abbb3e46e1630cd34f67b8dc3ae0e0b7b9ea298b53dcd84597c40afbba81a4e8` | 808015806 |
| 3 | `demo.gif` | 2126399 | `sha256:1de4ebb09977f2c6a0f7b6747a4ad32fa10ddf19e531a27f1d4176a494e746e1` | 808015807 |
| 4 | `junit-v0.1.9-ci.xml` | 2916 | `sha256:cd6aabe6f28a61284d869442b76736c83b9465b2fcd3bcdc985102863f3fda6c` | 808015822 |
| 5 | `legacy-v0.1.9-ci-checks.txt` | 1368 | `sha256:94a3b0ffecbc4c5744fb1c1d61eca4df71965ab49f824ee4f4da840a184324d4` | 808015804 |
| 6 | `mask-copy-boxes-v0.1.9-mobile.csv` | 252 | `sha256:0bbd2e3254dafe9938bec9fb41770966bed51799bc000f4316d6f2a0f5f79e3d` | 808015865 |
| 7 | `mask-copy-boxes-v0.1.9.csv` | 295 | `sha256:bf2ac91ab0f22fc5c423fb0c8822815a690b44dd2dcd18925a90e4d501cfaa63` | 808015874 |
| 8 | `mask-copy-masked-v0.1.9-mobile.pdf` | 205318 | `sha256:52a9a880aca943f2b72ae6dd6d14c5998da82519f208e1db6c14390ddf3bc36b` | 808015875 |
| 9 | `mask-copy-masked-v0.1.9.pdf` | 206450 | `sha256:c7bbe8cf72a6f856cf6a1fdb872b991690ec4394460ec8066d4459ca4a76d689` | 808015882 |
| 10 | `mask-copy-v0.1.9-desktop.webm` | 6031143 | `sha256:05f6324a56d3ff84eaac2868e312d483ddbbd8e842df107845fb7d342803665b` | 808015893 |
| 11 | `mask-copy-v0.1.9-flow.json` | 6942 | `sha256:3579f407c1bf74d62ec5b5b9ba545f6927162f99a3bccf1cf714ab97a47f0563` | 808015932 |
| 12 | `mask-copy-v0.1.9-mobile.webm` | 2886874 | `sha256:53534f42e297356f90adaec1ee6680317b7dcd65bda9158764300e920f8c86dc` | 808015927 |
| 13 | `mask-copy-v0.1.9-save-retry.json` | 1649 | `sha256:63a8af191842cd5ceb16d5a9294c9bd8cc2b3911d3cd1a7722561b9a3c5659af` | 808015948 |
| 14 | `mask-copy-v0.1.9-screenshots.zip` | 2253601 | `sha256:f61a0eea8816c0560f08e94fb4bc694407a8fbc2acae72d8be1712c00be3581a` | 808015952 |
| 15 | `mask-copy-v0.1.9-verification.json` | 3724 | `sha256:765c1a8e91d2fa669a02206bcaa5d75c18bf88868400c0597a7c1eddda829d98` | 808016018 |

## 旧资产变更记录

v0.1.8 Release `462236420` 与 v0.1.9 Release `462271194` 都有 15 个资产，文件名按版本号区分，不存在同一对象被覆盖。内容层面：

- 两份 CSV（桌面 295 bytes、手机 252 bytes）在 v0.1.8 与 v0.1.9 的 digest 完全相同：`bf2ac91a…`、`0bbd2e32…`。
- 两份 PDF 字节数均为 206450/205318，但 digest 改变，原因是每次生成都写入新的 `CreationDate`/`ModDate` 和新的 `Title`（记录 ID 不同）。
- `demo.gif` 从 4871145 bytes 变为 2126399 bytes；`screenshots.zip` 从 2203121 变为 2253601 bytes；两段 webm、flow、verification、junit、coverage、legacy checks、ci-run 均因重新采集或 CI 重跑而变化。
- v0.1.10 没有修改 v0.1.9 的任何资产。v0.1.10 的两份 CSV 与 v0.1.9 的 digest 相同（仍为 `bf2ac91a…`、`0bbd2e32…`），PDF 因新时间/新 Title 变为 `7b7f2cc7…`、`9c6ff464…`；截图包从 v0.1.9 的 35 张扩到 40 张，GIF 从 2.13MB 变为 5.79MB。

## Codecov、star、讨论与 issue

`repos/wushiyi105-jpg/mask-copy` 当前：

- stars `0`、forks `0`、watchers/subscribers `0`。
- issues：`search/issues?q=repo:wushiyi105-jpg/mask-copy+type:issue` 的 `total_count=0`。
- discussions：GraphQL `repository.discussions.totalCount=0`；`has_discussions=false`。
- v0.1.10 未创建 issue/PR/discussion，也没有 star 变化。

## 四个退回项的落点

1. 手机缩放/横移：`mask-copy-v0.1.10-zoom.json` 与 6 张 360/390×1200 截图；README/UI-EVIDENCE 只引用该 JSON，不再引用不存在的 `mobile.zoom`。
2. `README.en.md` 目录树为 `assets/demo.gif`；`docs/UI-EVIDENCE.md` 桌面/手机成品写明 `Title`、`CreationDate`、`ModDate`。
3. 本文与 17 个 Release 资产提供 tag 对象、Release 元数据、run/job/artifact、日志、JUnit、coverage 和逐件 digest；v0.1.9 的 15 个旧资产也逐件列出。
4. `docs/PIXEL-METRIC.md` 与原 JSON 同时保留 `outside_box_mean_abs_diff`（框外分母，0.097）和 `outside_box_mean_abs_diff_full_page`（旧全页分母，0.091），并说明 2× 渲染、精确框矩形、边界像素置 0、无膨胀。

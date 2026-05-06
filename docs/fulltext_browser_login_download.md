# 本地浏览器登录全文下载

ReviewFlow 的全文获取按“可审计、本地优先、不绕过权限”设计。本地 Zotero 已有附件最优先；ScienceDirect / Elsevier DOI 必须优先走 MCP/API 或 resolver direct candidate；其他出版社再按 Publisher API、Unpaywall、Crossref 和浏览器 fallback 处理。只有 API/direct/OA 路径失败、且用户拥有合法机构访问权限时，才回退到本机 Playwright 持久化浏览器。

## 为什么需要本地浏览器

Wiley、ACS、RSC、AAAS Science、Springer Nature 等页面经常依赖机构订阅、CARSI、Shibboleth、OpenAthens 或已有浏览器 cookie。远程 MCP 不应接触这些凭据，也不应直接下载商业全文。ReviewFlow 因此只让公网 MCP 生成 proposal plan，本地执行器再由用户授权执行下载和 Zotero 写回。

## 与 API / Unpaywall / Crossref 的关系

解析顺序是：

```text
本地 Zotero 已有附件
如果是 Elsevier / ScienceDirect：MCP/API / resolver direct candidate / fulltext queue
其他或 API 失败后：Unpaywall OA PDF
Crossref full-text link / publisher direct candidate
本地浏览器 institutional login fallback
人工补 PDF 到远端 Zotero / MCP 可读附件位置
```

因此，ScienceDirect 不是浏览器优先，也不是先 Unpaywall/Crossref 再 API；拿到 DOI 后应优先 `sciencedirect_fulltext_by_doi` 或 fulltext queue。

浏览器路径不是破解付费墙，只是在本机可见浏览器中使用用户自己的合法订阅或 OA 页面。

## 登录方式

如果页面需要登录，ReviewFlow 会打开可见浏览器。用户本人完成机构登录、CARSI、Shibboleth、OpenAthens 或统一身份认证。程序不会自动填写用户名密码，也不会把 cookie、session、institutional token 写入日志或 MCP 返回值。

cookie/session 保存在：

```bash
export REVIEWFLOW_BROWSER_PROFILE_DIR="$HOME/.reviewflow/.reviewflow-playwright"
```

不要把这个目录提交 Git。`.gitignore` 已排除运行下载目录和 PDF。

## 环境变量

本机 `/Applications/ReviewFlow.app` 默认不再内置 Playwright Chromium，浏览器 fallback 优先使用本机 Chrome。源码/CLI 模式如果想使用 Playwright 自带 Chromium，可先安装浏览器可选依赖：

```bash
pip install -r requirements-mcp.txt
playwright install chromium
```

```bash
export REVIEWFLOW_BROWSER_PROFILE_DIR="$HOME/.reviewflow/.reviewflow-playwright"
export REVIEWFLOW_BROWSER_CHANNEL="chrome"
export REVIEWFLOW_BROWSER_DOWNLOAD_TIMEOUT_MS="120000"
export REVIEWFLOW_BROWSER_SESSION_ENABLED="1"
export REVIEWFLOW_BROWSER_CDP_PORT="9224"
export REVIEWFLOW_BROWSER_CDP_URL="http://127.0.0.1:9224"
```

`REVIEWFLOW_BROWSER_CHANNEL` 可为 `chrome`、`msedge`；本机 app 默认走 `chrome`。只有安装/内置了 Playwright Chromium 时，才建议留空使用 Playwright Chromium。

## ReviewFlow 浏览器会话开关

普通已经打开的 Chrome 不能被本地程序事后接管；这是浏览器安全限制。ReviewFlow 因此约定一个专用的本地浏览器会话：

```bash
reviewflow-library-ops browser-session start \
  --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR" \
  --browser-channel chrome \
  --cdp-port 9224 \
  --open-logins
```

这个命令会打开一个带 localhost CDP 端口的可见浏览器，并可一次性打开 Wiley、ACS、RSC、AAAS、Springer、Nature 登录页。用户本人在这个窗口里完成 Cloudflare 人机验证、SeamlessAccess、CARSI、Shibboleth、OpenAthens 或统一身份认证；ReviewFlow 不读取、不打印、不导出 cookie。

检查会话：

```bash
reviewflow-library-ops browser-session status
```

打开某个 DOI：

```bash
reviewflow-library-ops browser-session open-doi \
  --doi "10.1021/jacs.6c00787" \
  --publisher acs
```

后续执行 plan 时可以直接使用该会话：

```bash
reviewflow-library-ops execute \
  --plan runs/library_ops_queue/plans/<plan>.json \
  --queue-root runs/library_ops_queue \
  --prefer-browser \
  --use-browser-session \
  --auto-apply-zotero
```

如果 `~/.reviewflow/.env.local` 中设置了 `REVIEWFLOW_BROWSER_SESSION_ENABLED=1`，本地执行器在浏览器 fallback 时会自动使用 `REVIEWFLOW_BROWSER_CDP_URL`。

macOS App 顶部工具栏也提供同一套入口：

```text
safari 图标：开启/关闭复用 ReviewFlow 浏览器会话
person.crop.circle.badge.checkmark：打开常用 publisher 登录页组
arrow.up.forward.app：在会话中打开当前 DOI
checkmark.circle：检查会话状态
```

设置按钮中的“浏览器会话”区域可修改 CDP URL 和 profile 目录。

## 使用已登录浏览器窗口抓取 PDF

ReviewFlow 浏览器会话启动并登录后，也可以单独测试下载：

首次打开 ACS 文章页：

```bash
reviewflow-library-ops browser-session open-doi \
  --doi "10.1021/jacs.6c00787" \
  --publisher acs
```

确认 CDP 端口可用：

```bash
reviewflow-library-ops browser-session status
```

然后让 ReviewFlow 连接这个已登录窗口下载：

```bash
reviewflow-library-ops browser-attach-download \
  --doi "10.1021/jacs.6c00787" \
  --publisher-hint acs \
  --out-dir runs/library_ops_queue/browser_download_tests/acs_jacs_6c00787 \
  --cdp-url "$REVIEWFLOW_BROWSER_CDP_URL"
```

这个流程不会读取、打印或导出 cookie。它只在已登录页面上下文中访问候选 PDF URL，并把通过 `%PDF-` 校验的文件保存到 `out-dir/downloads/`。

如果已经有补全文或入库 plan，也可以直接执行 plan 并挂回 Zotero：

```bash
reviewflow-library-ops execute \
  --plan runs/library_ops_queue/plans/<plan>.json \
  --queue-root runs/library_ops_queue \
  --prefer-browser \
  --use-browser-session \
  --auto-apply-zotero
```

如果一定要使用“日常正在打开的普通 Chrome 窗口”，需要浏览器扩展或提前用 `--remote-debugging-port` 启动该浏览器；ReviewFlow 无法安全地事后附加到一个没有调试端口的普通浏览器进程。

如果 `browser-session status` 返回 503 或连接失败，通常表示 9224 端口被其他进程占用，或调试浏览器还没有启动完成。可以换一个端口，例如 `--cdp-port 9225`，并在后续命令使用 `--cdp-url http://127.0.0.1:9225`。

## 测试 Springer OA

Springer OA DOI：

```bash
reviewflow-library-ops browser-download \
  --doi "10.1007/s41918-026-00279-y" \
  --publisher-hint springer \
  --out-dir runs/library_ops_queue/browser_download_tests \
  --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR"
```

该 DOI 已知 Crossref 可给出 Springer PDF link。成功时 report 中应有 `ok=true`、`content_type=application/pdf`、`downloaded_file` 和 `sha256`。

## 测试 Wiley institutional login

```bash
reviewflow-library-ops browser-login \
  --publisher wiley \
  --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR"

reviewflow-library-ops browser-download \
  --doi "10.1002/anie.202520479" \
  --publisher-hint wiley \
  --out-dir runs/library_ops_queue/browser_download_tests \
  --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR"
```

如果机构有权限，登录后应下载 PDF；如果无权限，`browser_download_result.json` 会显示 `subscription_required`、`access_denied` 或 `login_required`。

## 测试 ACS / RSC / AAAS

先打开登录页：

```bash
reviewflow-library-ops browser-login --publisher acs --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR"
reviewflow-library-ops browser-login --publisher rsc --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR"
reviewflow-library-ops browser-login --publisher aaas_science --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR"
```

再对具体 DOI 运行 `browser-download --publisher-hint acs|rsc|aaas_science`。某些页面结构变化时，需要在 `publisher_routes.py` 中补充 selector。

## PDF 校验

所有 PDF 附件必须通过：

```text
文件头以 %PDF- 开头
记录 file_size
记录 sha256
拒绝 HTML / XML / login page / Elsevier attachment wrapper
```

小文件会给 warning。HTML、XML、`<attachment>` 包装响应不会挂到 Zotero。

## 挂回 Zotero

执行 plan：

```bash
reviewflow-library-ops execute \
  --plan runs/library_ops_queue/plans/<plan>.json \
  --queue-root runs/library_ops_queue \
  --prefer-browser \
  --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR" \
  --auto-apply-zotero
```

本地执行器会生成：

```text
execution_report.json
resolved.json
downloads/
local_apply_bundle.json
local_apply_bundle.js
RUN_IN_ZOTERO.md
```

Zotero 写入仍走本地 JavaScript API / 自动注入 / 插件备用，不直接改 `zotero.sqlite`。

## 失败排查

先看：

```text
runs/library_ops_queue/executions/<plan_id>/execution_report.json
```

重点字段：

```text
route
publisher
attempted_candidates
needs_login
login_prompted
download_ok
pdf_valid
supplementary_pdf_rejected
file_header
sha256
content_type
failure_reason
recommended_next_step
```

常见原因：

```text
login_required：需要先完成机构登录
subscription_required / access_denied：机构可能无权限
no_pdf_found：页面找到但 selector 未识别 PDF 链接
not_pdf:*：下载到 HTML/XML/登录页，已拒绝挂 Zotero
supplementary_pdf:* / supplementary_candidate:*：下载到的是 Supporting Information / Supplementary Material / ESI / MMC，不是正文全文，已拒绝挂 Zotero
pdf_not_available_xml_saved：保存了 XML/文本，但没有 PDF 附件
```

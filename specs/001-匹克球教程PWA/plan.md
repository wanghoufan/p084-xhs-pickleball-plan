# 实现方案｜匹克球教程 PWA

引用已批准 `intent.md` 与 `spec.md`。改名：`001-功能名称` → `001-匹克球教程PWA`；依据：首次实际需求录入，按项目 `AGENTS.md` 第 6 条转正占位目录。

## 计划依据（分流 A 直接承接，简版）
- 批准范围与明确不做：见 `intent.md`「批准记录」「授权事实」；不做上线发布、不做真机安装、不做视频下载搬运与任何小红书写操作。
- 实际读取依据：项目 `AGENTS.md`（V1.8-R8）、`agent.md`（小红书红线 + 后台浏览器约定）、`xhs_notes.json`、`匹克球笔记-教程视频链接汇总.md`；Skill `html` v1.0.90、`browseros-neo`；成熟资产：在 `~/Developer/coding/1.Active` 定向查 006/008 资产目录未匹配 → 无可复用资产，从零实现。
- 外部依赖预检：A 开工硬阻塞＝无；B 可自办＝本地静态服务（python3 http.server）与 neo 浏览器实测；C 替代方案＝若 iframe 播放被平台拦截，浮层内「小红书 ↗」一键跳原站（已内置）；D 最终验收依赖＝手机真机 + 公网 HTTPS 托管（**未授权，待用户指定后另做 T003**）。
- 独立计划审查：N/A（分流 A，个人项目轻量审查，不派发子代理，不做独立计划审查）。
- 云端认证与长期观察：AUTH-P01～P07 N/A（无本项目云端认证；文中「小红书登录弹窗/登录态」指第三方平台页面现象，不由本项目管理）；无长期观察窗口（N/A）。

## 实现路线

```
pwa/
  index.html            单页：列表（搜索 + 章节 chips）+ 全屏播放浮层（iframe）
  data.js               window.XHS_VIDEOS = [{code,ch,title,id,token}×235]，由脚本生成
  sw.js                 Service Worker：同源静态资源缓存（cache v2，8 项预缓存）；跨站请求不拦截
  manifest.webmanifest  name/short_name/start_url/scope/standalone/theme_color/icons
  icons/                icon-192.png、icon-512.png、icon-maskable-512.png、apple-touch-icon.png
  tools/build_data.py   xhs_notes.json → data.js（章节解析 + 单调校验；无编号条目沿用上一章、编号留空）
  tools/make_icons.py   纯标准库生成 PNG 图标（球场绿底 + 匹克球）
```

- 路由：条目 `<a href="#v=i">`；`hashchange/popstate` 同步播放浮层；「返回」`history.back()`，hash 直开时 `replaceState` 清空；「上一个/下一个」用 `replaceState` 不新增历史；关闭时 iframe 置 `about:blank` 停止播放并恢复列表滚动位置。
- 嵌入方式：iframe `https://www.xiaohongshu.com/explore/<id>?xsec_token=<token>&xsec_source=pc_user`，`allow="autoplay; fullscreen; picture-in-picture; encrypted-media"`；iframe 最大宽 480px 居中（手机上手机版布局，视频 16:9 在顶部；桌面不被小红书 PC 侧栏挤乱）。
- 登录弹窗：iframe 为第三方上下文，小红书必弹登录窗；实测点弹窗 × 关闭后自动播放 → 浮层顶部常驻一行提示文字（不自动点击、不注入脚本，遵守零操作边界）。
- 失效降级：`xsec_token` 过期后 iframe 显示失效，右上角「小红书 ↗」回原站；token 更新走既有 `xiaohongshu-link-collect-local-zh` Skill 重新采集后重跑 `build_data.py`。
- 离线：SW 导航网络优先（离线回退缓存 index.html），静态资源缓存优先；跨站请求直接放行不缓存。

## 源码与测试入口
- 源码：`pwa/index.html`、`pwa/data.js`、`pwa/sw.js`、`pwa/manifest.webmanifest`、`pwa/tools/build_data.py`、`pwa/tools/make_icons.py`、`pwa/icons/`。
- 重建数据：`python3 pwa/tools/build_data.py`；重建图标：`python3 pwa/tools/make_icons.py`。
- 本地预览：`python3 -m http.server 8140 --bind 127.0.0.1 --directory pwa` → `http://127.0.0.1:8140/index.html`。
- QA 记录：`evidence/QA-2026-12-28.md`（含截图清单与实测数据）。

## 产品版本与发布
- 产品版本：`0.1.0` 候选（未发布）；内部 SDD 阶段：T001/T002 DONE，T003（真机 + 上线）TODO。
- 用户端入口：暂未提供「更新记录」入口（无设置页，未发布）；上线后如需按总规范 §3.5 补 `CHANGELOG.md` 与更新记录。
- 环境与隔离：本地 `http://127.0.0.1:8140/` 测试，无正式站；SW 缓存名 `p084-pickleball-v2` 便于升级清理。
- 发布与回滚：**未授权，未发布**；托管候选＝GitHub Pages（当前仓库 private，需确认账号是否支持私有 Pages 或另建公开仓库），待用户明确授权后执行。
- 核心最小回归（上线时执行）：列表 235 条 → 搜索 → 章节筛选 → 点条目播放 → 下一个 → 返回 → 关网重开列表 → 安装到桌面。

## 复用与资产
| 功能或FR/AC | 资产ID+来源路径/当前版本/证据 | 采用/适配/借鉴/从零及理由 | 待核/差异/依赖 | 目标验证与Task |
|---|---|---|---|---|
| 全站 | 已查 `~/Developer/coding/1.Active`（006/008 资产目录未匹配，关键词：PWA 模板、静态列表页） | 从零实现；简单静态单页，复用 `xhs_notes.json` 数据 | 无 | T001/T002 |

## 回滚与风险
- 链接 `xsec_token` 有有效期，过期会播放失败 → 提示 + 一键跳原站，重新采集后重跑脚本。
- 第三方 iframe 依赖平台页面结构（`.login-modal .close` 仅为实测现象，PWA 不依赖该选择器，提示文字足够）。
- iOS Safari 第三方 iframe 行为未实测（T003 待做）。
- 回滚：删除 `pwa/` 目录即回到开发前状态，不影响已有资料。
---

## 增量方案（2026-12-28 下午：总结 / 改版 / 章节主题 / 持久化 / 手机跳转 / 选段工具）

- 依据：`intent.md`「追加批准与变更（2026-12-28 下午）」；分流 A 直接承接，轻量增量整改（未进入【理想】模式）。
- 数据：`pwa/tools/build_data.py` 新增 `--notes-dir`（默认 `/Volumes/三星/H-DL-OB笔记/006网球匹克球/已整理/匹克球教程`）→ 解析 `## 本课总结`；按内容映射文件夹→章节（1基础→1、2进攻→2、6重置→3、3反击→4、5丁克→5、7假动作→6、4抽球→7）；同编号去重（优先纯中文、mtime 新）；匹配 154/235，脚本已跑，`data.js` 235 条含 154 条 summary。
- 页面 `pwa/index.html`：删除顶部 header 与网址行 `.u` 与播放层 `.phint`；卡片改 block，标题行 `.head` 在上、`ol.sum` 通栏在下（17px，编号 16px）；`.sum-hidden .sum{display:none}`；搜索框左侧 `#sumToggle` 按钮（默认「关闭总结」/折叠后「展开总结」）；章节标题 `h2.ch-head`（`CH_NAMES` 1–11，8–11 为按内容暂定名）；`localStorage['p084-ui-state']` 保存 `q/qRaw/ch/sumOpen/y`，`history.scrollRestoration='manual'`，启动恢复滚动，`pagehide`/`visibilitychange`/跳 App 前保存；手机端卡片点击 `openInApp(i)`：`xhsdiscover://item/<id>?xsec_token=…` → 1.2 秒未离开则 `location.href = https://www.xiaohongshu.com/explore/<id>?xsec_token=…&xsec_source=pc_user`（小米浏览器交给小红书 App）；桌面/平板保留 iframe 浮层。
- 缓存：`pwa/sw.js` CACHE 递增至 `p084-pickleball-v12`。
- 选段工具：`pwa/tools/clip_tool.py`（本地 `http.server`，端口 8150）：视频目录参数 `--videos`，Range/HEAD 流式读取；UI 支持 `I/O` 设起止点、循环试听（拖动进度条时 `seeking/seeked` 守卫不回跳）、保存 `pwa/clips.json`、ffmpeg 导出 `pwa/clips/<编号>.mp4`（720p CRF28）与 `.jpg` 封面；编号由文件夹前缀→章节、文件名首数字生成。
- 片段方案决策：选方案 A（本地切片随 PWA 托管），不选嵌入小红书起止循环（跨域 iframe 无法控制播放器、token 过期、需登录弹窗）；上线托管确认走 GitHub Pages（仓库可公开），片段总量约 100–300MB，懒加载播放，接入卡片时机在用户选段后（FR-008 待做）。
- 上线授权：用户已确认「这个可以公开这个仓库」「之前我都是用 GitHub Pages」→ T003 授权缺口已消除，上线/部署执行待下一轮（本轮只复盘+提交）。
- 证据：`evidence/preview-全量总结154条-手机.png`、`preview-总结全宽17px-默认展开-开关.png`、`preview-总结折叠态-展开总结按钮.png`、`preview-第2章主题标题-匹克球进攻.png`、`preview-全部视图-第1章主题标题.png`、`preview-刷新前滚动到4-2.png`、`preview-刷新后仍在4-2.png`、`preview-点卡片直跳小红书App-1-1热身流程.png`。
- 版本：产品版本 `0.2.0` 候选（未发布）。

## 增量方案（2026-12-28 傍晚：单条分享直接复制）

- 依据：`intent.md`「追加批准与变更（2026-12-28 傍晚：分享功能）」；用户设计确认「可以」后明确「不用多选分享」「点了直接复制并提示」「少一步」。
- 实现（`pwa/index.html`）：卡片由 `<a>` 改为 `<div class="card" role="link" tabindex="0">`（避免按钮嵌链接），标题行右侧 `.acts` 内加 34px 圆形分享按钮（播放按钮左侧，`stopPropagation` 不触发播放）；点击直接生成分享文本并写剪贴板（HTTPS/localhost 用 `navigator.clipboard.writeText`，非安全上下文/失败回退 `execCommand('copy')`），顶部 toast「已复制，去微信粘贴发送给同伴」2.6s。
- 分享文本：`【<编号 标题>】匹克球教程` + 空行 + 总结逐条 `1. …` + 空行 + `👉 点开直达这条：<origin><pathname>#c=<编号>`。
- 直达链接：启动/加载解析 `#c=<编号>`（兼容 `#1-5`），清空搜索词与章节筛选、渲染后 `scrollIntoView({block:'center'})` 并加 `.target` 高亮 3.2s。
- 缓存：`pwa/sw.js` CACHE 递增至 `p084-pickleball-v13`。
- 证据：`evidence/design-分享按钮与分享面板方案-2026-12-28.png`（设计稿）、`evidence/preview-卡片分享按钮-手机.png`、`evidence/preview-点分享直接复制并提示-手机.png`、`evidence/QA-T008-2026-12-28.md`。

## 增量修复（2026-12-29：OPPO 点播放跳小红书不播放）

- 现象：OPPO PLG110 自带浏览器点 3-1 卡片，跳出小红书 `NoteDetailActivity` 只显示一张封面图，无播放控件（读屏「图片,第1张,共1张」）。
- 根因：`appUrl` 原用 `xhsdiscover://item/<id>?...`，官方 Deeplink 文档说明 `item` 默认 `type=normal`（图文）；视频笔记官方入口为 `xhsdiscover://video_feed/<note_id>`（v5.0）。
- 方案：`pwa/index.html` 改 `appUrl(item)` 为 `xhsdiscover://video_feed/<id>?xsec_token=…&xsec_source=pc_user`；`pwa/sw.js` 缓存 `p084-pickleball-v15` → `p084-pickleball-v16`；版本 0.2.0 → 0.2.1 补丁；1.2 秒回退逻辑不变。
- 证据：`evidence/QA-OPPO-跳转播放修复-2026-12-29.md`、`oppo-修复前-只显示封面.png`、`oppo-修复后-点卡片跳转视频播放页.png`、`oppo-video_feed直达-字幕播放.png`。commit `c7c4e40`，Pages workflow `52431443585` success；OPPO 线上页点 3-1 卡片进入 `DetailFeedActivity`，6 秒后读屏「已播放到0分6秒，共3分48秒」。

## 增量方案（2026-12-30：5 条片段上线 / 交互对齐 / 9:16 分享 / 公网链接）

- 依据：`intent.md`「追加批准与变更（2026-12-30）」；分流 A 直接承接，轻量增量整改。
- 片段：Docker 选段工具导出 `2-1..2-5`（2-5 为两段起止点拼接，25.3s），复制到 `pwa/clips/` 并生成 `pwa/clips.js`（`window.XHS_CLIPS`，`index.html` 引入 `clips.js?v=18`）；`sw.js` 缓存升至 `p084-pickleball-v19`。
- 卡片交互：`<video>` 默认有声、不自动播放，中央播放键点击后播放；全局「关闭总结」同时隐藏 `.clip` 与 `.sum`；点标题单条展开/收起该条视频与总结；卡片仅右侧播放按钮调用 `openCard` 跳小红书，其余区域 `stopPropagation` 或只做展开/播放。
- 分享：有封面片段时打开 `sharesheet` 9:16 面板（1080×1920），Canvas 绘制封面 + 编号 + 标题 + 完整总结（大字号），打开面板时对 `.clip` 做隐藏避免小米浏览器原生视频层遮挡；复制文案走 `shareCopyText`；`deepLink()` 使用固定常量 `SHARE_PUBLIC_BASE = 'https://wanghoufan.github.io/p084-xhs-pickleball-plan/'`，不取 `location.origin`，修复本地预览复制出 `127.0.0.1:8140`。
- 选段工具 Docker 化：`pwa/tools/clip_tool.py` 支持 `CLIPS_JSON`/`CLIPS_DIR`/`CLIP_TOOL_*` 环境变量与 `/api/health`，增加多段 `segments` 保存/试听/导出（ffmpeg concat）；按中央 Docker 规范常驻 `127.0.0.1:8150`（Compose 项目 `p084-xhs-pickleball-plan`，镜像 `20261230-4`），空格键播放/暂停改为捕获阶段 `e.code === 'Space'`。
- 版本与部署：网页版 `0.3.0`（commit `71cc292`，Pages run `52685597668` success）→ `0.3.1`（commit `e04b687`，Pages run `52687249931` success，线上 SW v19、`SHARE_PUBLIC_BASE` 已 curl 验证）；证据 `evidence/QA-clip-tool-Docker-2026-12-30.md`、`evidence/QA-分享链接公网修复-2026-12-30.md`、`evidence/QA-OPPO浏览器打开与安装入口-2026-12-30.md`。

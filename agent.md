# 开发经验与复用
仅记可复用结论：成功实现、失败路线、适用条件、源码/证据位置；已存在报告或Skill直接引用，不重复抄写。
| 日期 | 经验 | 适用条件 | 代码或证据 |
|---|---|---|---|
| 2026-12-28 | 小红书主页虚拟滚动（容器约 31096px，一次挂载约 13–18 张卡片），分段缓慢滚动 + noteId 去重 + 序号校验可零点击收全 235 条 | 整理小红书账号全部视频链接 | `匹克球笔记-教程视频链接汇总.md`、`xhs_notes.json`、Skill `xiaohongshu-link-collect-local-zh` |
| 2026-12-28 | 小红书笔记页可 iframe 嵌入（先弹 `.login-modal`，点 × 后播放）；`creator.xiaohongshu.com/embed/<id>` 无效；iframe 限宽 480px 居中呈手机版；手机端 iframe 只出「仅 App 内查看」，故手机不走 iframe | 站外页内播小红书视频 | `evidence/QA-2026-12-28.md`、`pwa/index.html` |
| 2026-12-28（2026-12-29 修订） | 手机直跳小红书 App：用 `xhsdiscover://video_feed/<id>`（视频笔记官方入口；`item/<id>` 默认图文只显示封面），1.2s 未离开则同标签 `location.href` 开笔记链接交小红书 DetailFeedActivity；`window.open` 弹确认框不用 | 手机点卡片直进已装小红书视频笔记 | `pwa/index.html` `openInApp()`；`evidence/QA-OPPO-跳转播放修复-2026-12-29.md`；`evidence/preview-点卡片直跳小红书App-1-1热身流程.png` |
| 2026-12-28 | 真机预览：adb 必须 `-n com.android.browser/.BrowserActivity` 指定小米浏览器（红线：禁 Chrome）；`python3 -m http.server 8140 --bind 0.0.0.0 --directory pwa` → 手机 `http://192.168.31.61:8140/index.html` | 红米 Note 12T Pro（`UKCESWB67PUO7LPB`） | `pwa/index.html` |
| 2026-12-28 | 卡片放多行正文：卡片改 block（`.head` 一行 + 通栏 `ol.sum` 贴卡片左缘 17px）；塞在 `main-col` 里会被编号列挤窄浪费左侧 | 移动端卡片放总结正文 | `pwa/index.html` `.head`/`.sum`；`evidence/preview-总结全宽17px-默认展开-开关.png` |
| 2026-12-28 | 状态持久化：`localStorage['p084-ui-state']` 存搜索词/章节/开关/滚动 y；`history.scrollRestoration='manual'`，启动恢复，`pagehide`/`visibilitychange`/跳 App 前保存，播放器打开时不存 0 | 刷新或从 App 返回要回原位 | `pwa/index.html` 持久化段；`evidence/preview-刷新前滚动到4-2.png`、`preview-刷新后仍在4-2.png` |
| 2026-12-28 | 选段工具：`ThreadingHTTPServer` Range/HEAD 视频流 + ffmpeg `-ss … -t …` 720p CRF28；写 `pwa/clips.json`，导出 `pwa/clips/<编号>.mp4` + `.jpg`；编号＝文件夹前缀→章节 + 文件名首数字 | 给 PWA 切精华片段（方案 A 本地切片随站托管） | `pwa/tools/clip_tool.py` |

## 踩坑经历

| 日期 | 场景 | 现象 | 原因 | 解法 |
|---|---|---|---|---|
| 2026-12-28 | PWA 列表手机 390px | 整页横向溢出、卡片右侧被裁 | grid 子项默认 `min-width:auto` 被 nowrap 长链接撑宽 | grid 用 `minmax(0,1fr)` + 卡片 `min-width:0` + `word-break:break-all` |
| 2026-12-28 | neo 后台 QA 浏览器 | `page.on('response')` 不支持、`setOffline` 不可用、iframe 导航阻塞点击 | neo `run` API 精简 | 用 `frame.evaluate`/`frames()` 读状态，离线停本地服务器，点击用 `page.evaluate(el.click())` |
| 2026-12-28 | 小红书全量链接收集 | 只读首屏报 13 条，实际 235 条 | 虚拟滚动仅挂载 13–18 张卡片 | 分段缓慢滚动 + noteId 去重 + 序号连续性校验；已沉淀 Skill |
| 2026-12-28 | 小红书资料对象判定 | 把登录账号「往后翻（运动版）」当目标账号「匹克球笔记」并覆盖文档 | 导航前未核对主页名称与 ID | 先核对名称+ID；登录账号与目标账号分列写入 `AGENTS.md` 硬红线 `建议进用户级` |
| 2026-12-28 | 项目红线沉淀 | 新建独立红线文档，被要求撤回 | 未复用既有 `agent.md`，造成平行文档 | 约束并入 `agent.md` 单一入口 `建议进用户级` |
| 2026-12-28 | 产物落盘位置 | 采集数据与记忆写进 `.workbuddy/`，被要求撤回 | 未按「产物落工作区根目录」执行，擅用隐藏目录 | 产物落工作区根目录，项目内不留 `.workbuddy` `建议进用户级` |
| 2026-12-28 | 中央 Skill 触发词建档 | 先写好 `SKILL.md` 再补问触发词 | 未按创建器「触发词先行」执行 | 建档前先让用户定死触发词，标〔用户〕/〔建议〕来源 `建议进用户级` |
| 2026-12-28 | HANDOFF「真实阻塞」栏 | 把初始状态与会话态写成阻塞 | 混淆状态与阻塞语义 | 「真实阻塞」只写真正挡住推进的事项，检查项放「下一步」 `建议进用户级` |
| 2026-12-28 | 接手可读性 | 红线写进 `agent.md` 但 `AGENTS.md` 必读清单未列 | 只改内容未改入口指针 | 约束写入 `agent.md` 同时在 `AGENTS.md` 点名并写硬红线正文 `建议进用户级` |
| 2026-12-28 | 选段工具循环试听 | 进度条拖到后面被弹回起点 | `timeupdate` 无条件 `currentTime>=end` 回跳把拖动/跳转也命中 | 记 `lastT` 与 `userSeeking`，只在正常播放 `lastT<end` 且 `end<=t<end+0.6` 时循环；服务端支持 Range/HEAD |
| 2026-12-28 | 选段工具自动编号 | 「15发球基础2.0.mp4」被判为 `2-0` | 编号正则未锚定开头，把文件名里的 `2.0` 当 章节-编号 | `^章节[-_.]编号` 只认开头；否则章节取父文件夹前缀 + 文件名首数字 |
| 2026-12-28 | 章节主题丢失 | 改版后只剩章节 chip，主题丢失 | 首版只做筛选未展示文件夹主题名 | 每章首条前渲染 `h2.ch-head`（`CH_NAMES` 1–11；8–11 暂定待确认） |
| 2026-12-28 | 总结预览→全量 | 预览只写 1-1 后忘记全量 | 用户确认后未编排「确认即全量」步骤 | 确认后立即跑 `build_data.py`（154/235）并升 `sw.js` 缓存 v11→v12 |
| 2026-12-28 | Obsidian 外部硬盘笔记 | 左侧文件树看不到笔记 | 用 `open -a Obsidian` 打开不在当前 vault | 在 obsidian.json 注册该目录为 vault（备份原配置），再用 `obsidian://open?path=<编码路径>` |

| 2026-12-28 | 安卓版 Compose 列表清空搜索/切换筛选 | 清空搜索后列表停在原章节（第 3 章）而非顶部 1-1 | `LazyListState` 按首项 key 保留锚点，数据集变化后把同 key 章节标题移到新索引 | 搜索词/章节变化时新建 `LazyListState(0, 0)` 替换旧 state，不靠 `scrollToItem(0)`（会被 key 锚定覆盖） |
| 2026-12-28 | 安卓版首次真机启动 | 手机横置时 App 跟系统横屏，列表被拉成平板式宽排版 | Activity 未声明方向，跟随设备旋转 | Manifest 给 `MainActivity` 设 `screenOrientation="portrait"`（视频全屏另做）；真机按 1080×2400 竖屏验收 |
| 2026-12-28 | 安卓版杀进程恢复章节筛选 | 列表内容恢复到第 4 章，但章节 chip 行回到最左，看不到选中项 | 列表滚动恢复了，chip 的 `Row+horizontalScroll` 状态没恢复 | 章节 chip 改 `LazyRow` + `LaunchedEffect(ch)` 自动滚到选中项 |
| 2026-12-28 | 校验安卓 APK 离线能力 | `aapt2 dump permissions` 出现 `ACCESS_NETWORK_STATE`/`WAKE_LOCK`，疑似联网 | Media3 传递依赖自动合并权限，但清单未声明 `INTERNET` | 离线结论以「无 `INTERNET` 权限 + 无 Intent/WebView 外跳」为准，不要求权限列表为空 |
| 2026-12-29 | 手机网页点卡片跳小红书 App | OPPO 小红书 9.59.3 只显示 1 张封面图、无播放控件（读屏「图片,第1张,共1张」） | `xhsdiscover://item/<id>` 官方默认 `type=normal`（图文），新版本按图文笔记打开而不是视频笔记；此前仅小米浏览器经 https 回退落地 `DetailFeedActivity`，掩盖了深链本身的默认类型 | 视频笔记用官方入口 `xhsdiscover://video_feed/<id>`（或带 `type=video`），换机型/浏览器必须真机确认实际播放进度（`已播放到X分Y秒`）而不只看落地页；建议进用户级 |

## 小红书红线与操作边界

适用范围：本项目访问小红书（收集「匹克球笔记」教程链接）。

### 平台规则红线（不可越）

| 时间 | 规则 | 禁止行为 | 后果 |
|---|---|---|---|
| 2026-03-10 打击AI托管运营公告 | 禁止模拟真人、非真实创作、虚假互动 | 自动批量发布/评论/私信/点赞/关注、AI 代运营 | 警告、限流至封禁 |
| 2026-01-19 社区公约2.0 | AI 辅助需标注；打击造假、虚假人设/营销 | 未标注、造假内容 | 限流、删帖、禁言至封禁 |
| 2026-06-10 搜索生态公告 | 禁止干预分发、伪造数据 | 刷量、伪造互动 | 降权、下架、封禁 |
| 开放平台协议 6.5.2 | 不得索取/代理账号凭据 | 凭据转交、代理登录 | 限权、终止服务 |

允许：读取、整理、分析、起草。禁止：代发布、批量评论/私信/点赞、模拟真人互动、代运营。来源：澎湃·治理公告 https://www.thepaper.cn/newsDetail_forward_32741496 ；开放平台协议 https://xiaohongshu.apifox.cn/doc-2811022

### 风控与账号风险

- 登录态依赖设备指纹/IP/Cookie；异常环境会触发二次验证或限制互动。
- 高频翻页、批量抓取、脚本点击易触发验证码/限流/封号。
- 无官方自动发布 API（发布跳 `creator.xiaohongshu.com` 需人工）。
- `xsec_token` 有时效，失效需从原主页重取。

### 会话执行约定

1. 单标签复用：`neo.task('xhs-login-7b23')` + `task.pages()[0]`；不新建、不关闭已打开标签。
2. 零点击优先：只读已渲染 DOM，不逐条点击。
3. 慢节奏：每步滚动后停顿，翻页/额外请求 1–2 分钟一次、一次一步。
4. 写操作先确认：发布、评论、私信、点赞、收藏、关注、删除须用户确认或本人点按。
5. 账号区分：登录账号「往后翻（运动版）」（`690402bf0000000032015d34`）；目标账号「匹克球笔记」（`651fcbea0000000024015ed5`）。不混淆。

### 后台浏览器（浏览器真机 QA）约定

本项目浏览器 QA 一律后台走 MCP neo（`http://127.0.0.1:9010/mcp` `run`），不弹窗、不碰主 Chrome、不抢焦点；复用标签，登录态 `xhs-login-7b23` 不导航不关闭，测试标签用完自关留证据；neo 闲置约 30 分钟会收起标签组（登录态在 profile）。

## 【SDD优化建议】
只记本项目实际使用 SDD Lite 暴露的体系问题；未核实写「待查」；不改中央规范，由 003 体系管家上收、去重、分流。
| 日期 | 场景 | 具体问题 | 原因 | 优化建议 | 证据路径 | 核实状态 |
|---|---|---|---|---|---|---|
| 2026-12-28 | 调用 `stage-retro-local-zh` | 本机 `.user_skills/stage-retro-local-zh/` 只有 `SKILL.md`，缺 `scripts/disk-cleanup.mjs`，只能取中央仓库 | Skill Manager 分发只带 SKILL.md，未同步 scripts | 补发 scripts 或 SKILL.md 写明脚本中央路径 | `.user_skills/stage-retro-local-zh/` | 已核实 |

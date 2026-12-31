# 开发经验与复用
仅记可复用结论：成功实现、失败路线、适用条件、源码/证据位置；已存在报告或 Skill 直接引用，不重复抄写。
| 日期 | 经验 | 适用条件 | 代码或证据 |
|---|---|---|---|
| 2026-12-28 | 小红书主页虚拟滚动一次仅挂载 13–18 张；分段慢滚 + noteId 去重 + 序号校验零点击收全 235 条 | 整理小红书账号全部视频链接 | `匹克球笔记-教程视频链接汇总.md`、`xhs_notes.json`、Skill `xiaohongshu-link-collect-local-zh` |
| 2026-12-28 | 笔记页可 iframe 嵌入：先弹 `.login-modal` 点 × 后播；`creator.xiaohongshu.com/embed/<id>` 无效；限宽 480px；手机端只出「仅 App 内查看」 | 站外页内播小红书视频 | `evidence/QA-2026-12-28.md`、`pwa/index.html` |
| 2026-12-28（12-29 修订） | 手机跳小红书视频用 `xhsdiscover://video_feed/<id>`（`item/<id>` 是图文只显示封面），1.2s 未离开则同标签 https 回退；不用 `window.open` | 手机点右侧播放按钮进已装小红书 | `pwa/index.html` `openInApp()`；`evidence/QA-OPPO-跳转播放修复-2026-12-29.md` |
| 2026-12-28 | 真机预览：adb 必须 `-n com.android.browser/.BrowserActivity` 指定小米浏览器（禁 Chrome）；`python3 -m http.server 8140 --bind 0.0.0.0 --directory pwa` | 红米 Note 12T Pro 本地预览 | `pwa/index.html` |
| 2026-12-28 | 卡片改 block（`.head` 一行 + 通栏 `ol.sum` 17px 贴左缘）；状态存 `localStorage['p084-ui-state']`（搜索/章节/开关/滚动 y），`history.scrollRestoration='manual'`，跳 App 前保存 | 移动端总结展示与返回原位 | `pwa/index.html`；`evidence/preview-刷新前滚动到4-2.png`、`preview-刷新后仍在4-2.png` |
| 2026-12-28（12-30 扩） | 选段工具 `ThreadingHTTPServer` Range/HEAD + ffmpeg 720p CRF28；多段保存/试听/concat；环境变量兼容 Docker；常驻 `127.0.0.1:8150` | 给 PWA 切精华片段 | `pwa/tools/clip_tool.py`；`docs/self-hosted-docker.md`；`evidence/QA-clip-tool-Docker-2026-12-30.md` |
| 2026-12-30 | 内嵌片段默认有声但不自动播，点中央播放键才播；关闭总结同时隐藏视频与总结，点标题单条展开；仅右侧播放键触发 `openCard` 跳小红书 | 教程卡片内嵌片段与折叠交互 | `pwa/index.html`；`evidence/preview-本地-Note12TPro-*.png` |
| 2026-12-30 | 分享直达链接固定 `SHARE_PUBLIC_BASE` 公网常量，不取 `location.origin`；9:16 分享卡（1080×1920）打开面板时隐藏 `.clip` 防原生视频遮挡 | 本地预览/测试环境生成对外分享链接 | `pwa/index.html`；`evidence/QA-分享链接公网修复-2026-12-30.md` |
| 2026-12-30 | 安卓 `InlineClip` 用 ExoPlayer 原位播内置 `assets/clips/`；详情优先 `files/media/<编号>.mp4` + 外挂字幕，否则回退 | 安卓内置片段与完整视频兼容 | `PickleListScreen.kt`、`DetailScreen.kt`、`VideoStore.kt`；`evidence/QA-安卓版-内置片段-2026-12-30.md` |
| 2026-12-31 | 安卓右侧播放键跳小红书：`pwa/data.js` 的 `id/token` 同步进 `data.json`，点击用 `xhsdiscover://video_feed/<id>?xsec_token=…` 唤起，未装回退网页；其余不跳 | 安卓对齐网页「仅右侧播放键跳外链」 | `sync_web_data.py`、`Data.kt`、`PickleListScreen.kt`；`evidence/QA-安卓版-右侧播放键跳转小红书-2026-12-31.md` |

## 踩坑经历
| 日期 | 场景 | 现象 | 原因 | 解法 |
|---|---|---|---|---|
| 2026-12-28 | PWA 列表手机 390px | 整页横向溢出、卡片右侧被裁 | grid 子项默认 `min-width:auto` 被 nowrap 长链接撑宽 | grid 用 `minmax(0,1fr)` + 卡片 `min-width:0` + `word-break:break-all` |
| 2026-12-28 | neo 后台 QA | `page.on('response')`/`setOffline` 不可用、iframe 导航阻塞点击 | neo `run` API 精简 | 用 `frame.evaluate`/`frames()` 读状态，离线停本地服务器，点击用 `page.evaluate(el.click())` |
| 2026-12-28 | 小红书全量链接收集 | 首屏只报 13 条，实际 235 条 | 虚拟滚动仅挂载 13–18 张卡片 | 分段缓慢滚动 + noteId 去重 + 序号连续性校验；已沉淀 Skill |
| 2026-12-28 | 小红书资料对象判定 | 把登录账号「往后翻（运动版）」当目标账号「匹克球笔记」并覆盖文档 | 导航前未核对主页名称与 ID | 先核对名称+ID；两账号分列写入 `AGENTS.md` 硬红线 `建议进用户级` |
| 2026-12-28 | 选段工具循环试听 | 进度条拖到后面被弹回起点 | `timeupdate` 无条件回跳把拖动/跳转也命中 | 记 `lastT` 与 `userSeeking`，只在正常播放 `lastT<end` 且 `end<=t<end+0.6` 回跳；服务端支持 Range/HEAD |
| 2026-12-28 | 选段工具自动编号 | 「15发球基础2.0.mp4」被判为 `2-0` | 编号正则未锚定开头，把文件名里的 `2.0` 当章节-编号 | `^章节[-_.]编号` 只认开头；否则章节取父文件夹前缀 + 文件名首数字 |
| 2026-12-28 | 章节主题丢失 | 改版后只剩章节 chip，主题丢失 | 首版只做筛选未展示文件夹主题名 | 每章首条前渲染 `h2.ch-head`（`CH_NAMES` 1–11；8–11 暂定待确认） |
| 2026-12-28 | 总结预览→全量 | 预览只写 1-1 后忘记全量 | 用户确认后未编排「确认即全量」步骤 | 确认后立即跑 `build_data.py`（154/235）并升 `sw.js` 缓存 v11→v12 |
| 2026-12-28 | Obsidian 外部硬盘笔记 | 左侧文件树看不到笔记 | 用 `open -a Obsidian` 打开不在当前 vault | 在 obsidian.json 注册该目录为 vault（备份原配置），再 `obsidian://open?path=<编码路径>` |
| 2026-12-28 | 安卓 Compose 清空搜索/切筛选 | 列表停在原章节而不是顶部 1-1 | `LazyListState` 按首项 key 保留锚点 | 搜索词/章节变化时新建 `LazyListState(0,0)` 替换旧 state，不靠 `scrollToItem(0)` |
| 2026-12-28 | 安卓首次真机启动 | 手机横置时 App 跟着横屏、列表被拉宽 | Activity 未声明方向，跟随设备旋转 | Manifest 给 `MainActivity` 设 `screenOrientation="portrait"`；真机按竖屏验收 |
| 2026-12-28 | 安卓杀进程恢复章节筛选 | 列表内容恢复第 4 章，但章节 chip 行回到最左 | 列表滚动恢复了，chip 的 `Row+horizontalScroll` 状态没恢复 | 章节 chip 改 `LazyRow` + `LaunchedEffect(ch)` 自动滚到选中项 |
| 2026-12-28 | 校验安卓 APK 离线能力 | 出现 `ACCESS_NETWORK_STATE`/`WAKE_LOCK`，疑似联网 | Media3 传递依赖合并权限，但清单未声明 `INTERNET` | 离线结论以「无 `INTERNET` + 无 Intent/WebView 外跳」为准 |
| 2026-12-29 | 手机网页点卡片跳小红书 App | OPPO 小红书 9.59.3 只显示 1 张封面、无播放控件 | `xhsdiscover://item/<id>` 默认 `type=normal` 图文；小米 https 回退掩盖了深链默认类型 | 视频笔记用 `video_feed/<id>`；换机型/浏览器须核对实际播放进度 `建议进用户级` |
| 2026-12-30 | PWA 本地预览分享 | 复制的直达链接是 `127.0.0.1:8140`，别人打不开 | `deepLink()` 用 `location.origin`，本地环境生成对外分享链接时未区分公网地址 | 固定 `SHARE_PUBLIC_BASE` 公网地址；本地预览也只输出公网链接 `建议进用户级` |
| 2026-12-30 | 安卓列表与网页交互对齐 | 视频只在详情页，用户要求列表外直接点开预览 | 安卓初版按「详情页播放」实现，未对齐网页卡片内嵌交互 | 列表 `InlineClip` 用 ExoPlayer 内嵌，点封面播放键播放、关闭总结一起隐藏；不自动播放 `建议进用户级` |
| 2026-12-30 | OPPO 安装 PWA | 浏览器菜单只有书签/历史/下载/无痕/添加至视界，无「添加到桌面」 | OPPO 自带浏览器未提供该安装入口 | 保持 T003 `IMPLEMENTED/PARTIAL`，不把打开网页当安装成功；换可用安装入口设备另行验收 |
| 2026-12-30 | Docker 选段工具空格键播放/暂停 | 焦点在输入框/按钮/视频控件时空格无效或误触按钮 | 冒泡阶段监听且忽略输入框，原生空格激活与自定义切换叠加 | `keydown` 捕获阶段用 `e.code==='Space'`，`preventDefault+stopPropagation`，忽略 `e.repeat`，调 `togglePlay()` |

| 2026-12-31 | 安卓 App 卡片右上角播放键 | 点击无反应、不跳小红书 | 播放 Icon 只是装饰未绑 clickable；安卓 `data.json` 未同步 `id/token` | 同步 `id/token` 并给播放键加 clickable，调 `openLessonInXiaohongshu`（`video_feed` + 网页回退） `建议进用户级` |

## 小红书红线与操作边界
适用范围：本项目访问小红书（收集「匹克球笔记」教程链接）。
- 平台规则：禁止模拟真人、虚假互动、自动批量发布/评论/私信/点赞/关注、AI 代运营、刷量、凭据转交或代理登录；允许读取、整理、分析、起草。来源：澎湃公告 `https://www.thepaper.cn/newsDetail_forward_32741496`；开放平台协议 `https://xiaohongshu.apifox.cn/doc-2811022`。
- 风控：登录态依赖设备指纹/IP/Cookie；高频翻页/批量抓取/脚本点击易触发验证码、限流、封号；无官方自动发布 API；`xsec_token` 有时效，失效需从原主页重取。
- 会话约定：① 单标签复用 `xhs-login-7b23`，不新建/关闭；② 零点击只读 DOM；③ 慢节奏，翻页 1–2 分钟一次；④ 写操作先确认或本人点按；⑤ 登录「往后翻（运动版）」`690402bf...` 与目标「匹克球笔记」`651fcbea...` 不混淆。
- 后台浏览器 QA：一律走 MCP neo（`http://127.0.0.1:9010/mcp` `run`），不弹窗/不碰主 Chrome/不抢焦点；复用标签，登录态 `xhs-login-7b23` 不导航不关闭，测试标签用完自关留证据；闲置约 30 分钟收起标签组（登录态在 profile）。

## 【SDD优化建议】
只记实际体系问题；未核实标「待查」；不改中央规范，由 003 上收分流。
| 日期 | 场景 | 具体问题 | 原因 | 优化建议 | 证据路径 | 核实状态 |
|---|---|---|---|---|---|---|
| 2026-12-28 | 调 stage-retro | 本机 `.user_skills/stage-retro-local-zh/` 只有 SKILL.md，缺 `scripts/disk-cleanup.mjs` | Skill Manager 只分发 SKILL.md，未同步 scripts | 补发 scripts 或写明中央路径 | `.user_skills/stage-retro-local-zh/` | 已核实 |
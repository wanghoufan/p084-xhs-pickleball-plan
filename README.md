# 小红书匹克球计划（P084）

围绕小红书「匹克球笔记」账号教程视频的资料整理与使用边界。

## 已沉淀资料

- `匹克球笔记-教程视频链接汇总.md`：目标账号全部 235 条视频，按 1-1 → 11-12 从最旧到最新排列，每条含标题与访问链接。
- `agent.md`「小红书使用红线与操作边界」：平台规则红线、风控风险、neo MCP 会话执行约定（单标签、零点击、慢节奏、写操作先确认）；`AGENTS.md` 入口已标为必读。
- `xhs_notes.json`：采集原始数据（noteId / 标题 / token / 序号）。
- `xiaohongshu-link-collect-local-zh/SKILL.md`、`xiaohongshu-mobile-app-jump-local-zh/SKILL.md`：两个 Skill 的项目内副本（与中央 60 Skill 仓库逐字节一致；中央为真源）。
- `pwa/`：**匹克球教程 PWA**（产品版本 0.3.1，已上线：https://wanghoufan.github.io/p084-xhs-pickleball-plan/）。
  - 列表 235 条，卡片显示「编号 + 标题 → 总结（154 条，17px 通栏左对齐，可一键全部折叠/展开）」，搜索框左侧「关闭总结 / 展开总结」开关；每章第一条上方显示章节主题（第 N 章 + 主题名，8–11 暂定名）；搜索词/章节/开关/滚动位置持久化，刷新或从 App 返回回到原位。
  - 每张卡片右上角有分享按钮：有封面片段时生成 9:16 完整总结卡片，并复制「标题 + 完整总结 + 公网直达链接（`https://wanghoufan.github.io/p084-xhs-pickleball-plan/#c=编号`）」，顶部提示已复制；同伴打开链接自动滚到并高亮该条，不做多选分享。
  - 手机点卡片直跳小红书 App（`xhsdiscover://video_feed/<id>` 视频笔记入口，1.2s 未离开则同标签打开笔记链接交给浏览器转 App；OPPO 浏览器 + 小红书 9.59.3 实测进入 `DetailFeedActivity` 并播放）；桌面保留页内 iframe 浮层。
  - 5 条精华片段（2-1 至 2-5）内嵌在卡片内：默认有声但需点中央播放键才播放；全局关闭总结时视频一起隐藏；点标题可单条展开/收起；仅右侧播放按钮跳转小红书；分享支持 9:16 完整总结卡片 + 复制文案。
  - manifest + Service Worker 离线；改前端后升 `pwa/sw.js` 的 `CACHE`（现 `p084-pickleball-v19`）。
  - 本地预览：`python3 -m http.server 8140 --bind 0.0.0.0 --directory pwa` → 手机 `http://<Mac IP>:8140/index.html`（只用小米自带浏览器）。
  - 重建数据：`python3 pwa/tools/build_data.py`（默认读 `/Volumes/三星/H-DL-OB笔记/006网球匹克球/已整理/匹克球教程`）；重建图标：`python3 pwa/tools/make_icons.py`。
  - 精华片段选段工具：按 Docker 规范常驻 `http://127.0.0.1:8150`（实例事实见 `docs/self-hosted-docker.md`），支持多段起止点保存/试听/拼接导出；本地备用 `python3 pwa/tools/clip_tool.py --videos "<原视频目录>"`。
  - 实测记录与截图：`specs/001-匹克球教程PWA/evidence/`。

- `android/`：**匹克球笔记 Android 版**（产品版本 0.2.1，本地开发包，未上架应用商店）。
  - Kotlin + Jetpack Compose + Media3/ExoPlayer；包名 `com.wanghoufan.pickleball`，应用名「匹克球笔记」，最低 Android 11（minSdk 30）。
  - 内置 `assets/data.json`（由 `android/tools/sync_web_data.py` 从 `pwa/` 同步生成）：235 条列表、154 条总结、11 章主题、搜索、章节筛选、总结开关、状态持久化，卡片右上角分享文案与网页版一致并指向 GitHub Pages 网页版。
  - 列表卡片内嵌 5 条精华片段（`assets/clips/<编号>.mp4` + `.jpg`）：卡片内直接显示封面与播放键，点击视频即可在列表内预览，不自动播放；关闭总结时视频与总结一起隐藏。详情页顶部 16:9 视频区优先播放本机完整视频 `files/media/<编号>.mp4` + 外挂字幕 `<编号>.zh.srt` / `<编号>.en.srt`（也支持 `.vtt`），没有本机完整视频时回退播放内置片段；纯离线、不申请联网权限。
  - 卡片右上角播放键：通过 `xhsdiscover://video_feed/<id>` 唤起小红书直达视频笔记，未安装小红书时回退官方笔记页；标题、总结、分享、视频预览区域不跳转。
  - 构建：`cd android && JAVA_HOME=/opt/homebrew/opt/openjdk@21 ./gradlew assembleDebug` → `android/app/build/outputs/apk/debug/app-debug.apk`。
  - 真机验收与截图：`specs/002-匹克球教程安卓版/evidence/QA-安卓版-2026-12-28.md`（红米 Note 11 5G）、`QA-安卓版-内置片段-2026-12-30.md`（红米 Note 12T Pro）、`QA-安卓版-OPPO安装-2026-12-30.md`（OPPO PLG110）、`QA-安卓版-右侧播放键跳转小红书-2026-12-31.md`（0.2.1）。

## 项目信息

- 本地目录：`084-ing-小红书匹克球计划`
- GitHub：`wanghoufan/p084-xhs-pickleball-plan`（public；已授权公开，用 GitHub Pages 上线）
- 状态：ing

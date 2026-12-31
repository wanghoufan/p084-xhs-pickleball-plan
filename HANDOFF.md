# HANDOFF

## §0 常驻指针
- 项目规范：`AGENTS.md`、`.specify/memory/constitution.md`、`agent.md`（踩坑 / 小红书红线 / SDD 优化建议）。
- 架构与构建事实：`docs/architecture-facts.md`；风险与待验证：`docs/risks.md`。
- 自托管 Docker（clip-tool 实例事实）：`docs/self-hosted-docker.md`。
- 功能文档：`specs/001-匹克球教程PWA/`（网页版）、`specs/002-匹克球教程安卓版/`（安卓版）。
- 验收证据：`specs/001-匹克球教程PWA/evidence/`、`specs/002-匹克球教程安卓版/evidence/`。
- 阶段复盘：`阶段复盘-2026-12-31-安卓播放键跳转小红书.md`（本轮 SDD 对齐、磁盘清理与文档对齐回执）；历史 `阶段复盘-2026-12-30-精华片段与双端同步轮.md`、`阶段复盘-2026-12-29-OPPO修复轮.md`、`阶段复盘-2026-12-28-安卓版轮.md`。

## §1 当前进展
- 网页版 PWA v0.3.1 已上线 GitHub Pages（commit `e04b687`，SW `p084-pickleball-v19`）：5 条精华片段（2-1 至 2-5）内嵌卡片，有声但需点中央播放键才播放；全局关闭总结同时隐藏视频与总结，点标题可单条展开/收起；仅右侧播放键跳小红书；9:16 完整总结分享卡片 + 复制文案；分享直达链接固定公网地址，本地预览不带 `127.0.0.1`。
- 安卓版 v0.2.1（versionCode 3，本地开发候选，未上架）：在 0.2.0（5 条内置片段、列表卡片内嵌封面+播放键、点视频原位播放不自动播、详情页优先 `files/media/<编号>.mp4` + 外挂字幕）基础上，同步 `id/token` 并把卡片右上角播放键绑定小红书跳转（`xhsdiscover://video_feed/<id>`，未装回退官方笔记页，其余区域不跳）；已安装红米 Note 12T Pro 实测点 2-5 唤起小红书显示视频封面（未登录有登录提示）；OPPO PLG110 的 0.2.0 仍保留。
- 选段工具 Docker 常驻：Compose `p084-xhs-pickleball-plan`，容器 `p084-xhs-pickleball-plan-clip-tool`，仅本机 `http://127.0.0.1:8150`，`restart: unless-stopped`，当前镜像 `20261230-4`（支持多段起止点拼接、空格键播放/暂停）；数据 `~/DockerData/p084-xhs-pickleball-plan/data`，原视频只读挂载。
- 阶段复盘（2026-12-31 安卓播放键跳转小红书轮）已完成：`check-sdd` PASS（16 Task：DONE 15 / IMPLEMENTED 1）；`doubao-main-p084` 设备锁已按复盘要求释放（下次真机操作需重新 pin）。
- OPPO 自带浏览器已打开线上 PWA v0.3.1，但菜单无「添加到桌面」入口；T003 保持 `IMPLEMENTED/PARTIAL`。

## §2 下一步
1. 等用户提供带中英字幕视频包后，另开任务接入 `files/media/<编号>.mp4` + `.zh.srt/.en.srt/.vtt`，实测 Media3 播放、双语字幕、全屏横屏与视频包导入 UI。
2. 网页版 T003 补可用安装入口的「添加到桌面」真机实测（OPPO 自带浏览器无入口，可换红米设备/可用浏览器）。
3. 用户确认后交中央 Skill 管家更新 `xiaohongshu-mobile-app-jump-local-zh`（仍写旧 `item` 入口，应改 `video_feed`）并重新分发项目副本。
4. 用户确认 8–11 章主题名与 5-23 错配问题后同步两端数据。
5. 026 管家补 084→S-05 项目索引；确认 `android/app/build`（含 v0.2.1 APK）是否清理。

## §3 未完成
- 安卓版：本机完整视频与双语外挂字幕未实测、视频包导入 UI 未做、全屏横屏未做。
- 网页版：T003 `IMPLEMENTED/PARTIAL`（安装入口真机实测未完成）。
- 待确认：中央/项目 Skill `xiaohongshu-mobile-app-jump-local-zh` v1.0.0 仍写旧 `item`；026 共享环境登记簿 §6.3 未列 084→S-05；`android/app/build` 92.28M 含 APK 待用户确认清理；Docker 选段工具无鉴权，保持仅回环监听。

## §4 红线
- 小红书：只用单标签 `xhs-login-7b23`，零点击只读、慢节奏；禁止自动发布/批量互动/代运营；目标账号「匹克球笔记」与登录账号「往后翻（运动版）」不混淆。
- 输入法：用户用微信输入法 + 双拼（`com.tencent.wetype/.plugin.hld.WxHldService`），禁止切换/重置/改输入法。
- 正式版保护：不覆盖正式包/正式数据/正式站；未授权不 commit/push；不动用户数据与原片；证据至少保留 30 天；Docker 工具仅回环监听、不对外暴露。

## §5 三日流水
- 2026-12-28：网页版 PWA 完成总结全量、分享复制修复、Pages 上线、微信群链接跳转实测；安卓版 v0.1.0 完成 Compose 工程、数据同步、真机验收（T001～T006 DONE/PASS）；阶段复盘落盘并推送 main。
- 2026-12-29：修复 OPPO 点卡片跳小红书只显示封面不播放（`item`→`video_feed`，SW v16，0.2.1，commit c7c4e40 已部署）；OPPO 实测播放到 0:06/3:48。
- 2026-12-30：网页版 v0.3.0（commit 71cc292，SW v18，5 条片段内嵌/折叠/仅播放键/9:16 分享）与 v0.3.1（commit e04b687，SW v19，分享链接固定公网）上线；安卓 v0.2.0 内置 5 条片段、列表内嵌预览，红米 Note 12T Pro 与 OPPO PLG110 实测；选段工具 Docker 常驻升级至镜像 `20261230-4`（多段拼接、空格键修复）；OPPO 浏览器打开线上 PWA 通过但无「添加到桌面」入口。
- 2026-12-30：阶段复盘完成（SDD 对齐补文档/证据、磁盘清理 dry-run 待确认、文档对齐、commit/push main）。
- 2026-12-31：安卓 v0.2.1 修复右侧播放键不跳小红书（同步 `id/token`，`video_feed` + 网页回退），红米 Note 12T Pro 实测通过；阶段复盘完成（SDD 对齐、磁盘清理、文档对齐、commit/push main）。

## §6 接续提示词
先读 HANDOFF.md §0–§6，按 §2 继续。
# HANDOFF

## §0 常驻指针
- 项目规范：`AGENTS.md`、`.specify/memory/constitution.md`、`agent.md`（踩坑 / 小红书红线 / SDD 优化建议）。
- 架构与构建事实：`docs/architecture-facts.md`；风险与待验证：`docs/risks.md`。
- 自托管 Docker（clip-tool 实例事实）：`docs/self-hosted-docker.md`。
- 功能文档：`specs/001-匹克球教程PWA/`（网页版）、`specs/002-匹克球教程安卓版/`（安卓版）。
- 验收证据：`specs/001-匹克球教程PWA/evidence/`、`specs/002-匹克球教程安卓版/evidence/`。
- 阶段复盘：`阶段复盘-2026-12-29-OPPO修复轮.md`（本轮 SDD 对齐、磁盘清理与文档对齐回执）；历史 `阶段复盘-2026-12-28-安卓版轮.md`。

## §1 当前进展
- 网页版 PWA v0.3.0 已上线 GitHub Pages：5 条精华片段（2-1 至 2-5）内嵌卡片、有声点播、全局折叠隐藏视频、标题单条展开/收起、仅右侧播放键跳小红书、9:16 完整总结分享卡片+复制文案；SW `p084-pickleball-v18`；选段工具 Docker 多段拼接升级到 `20261230-4`。
- 安卓版 v0.2.0（本地开发候选，versionCode 2）已构建并安装红米 Note 12T Pro：5 条精华片段打包进 APK 并在列表卡片内嵌封面+播放键，点视频可在列表内预览无需进详情；详情页仍优先本机完整视频与中英字幕。
- 手机红米 Note 11 5G（`WGBMXWDIAIFMPFCQ`）已安装安卓版，当前停在干净首页；输入法保持微信输入法双拼未动。
- 阶段复盘（2026-12-29 OPPO 修复轮）已完成：`check-sdd` PASS（14 Task：DONE 12 / IMPLEMENTED 2），报告 `阶段复盘-2026-12-29-OPPO修复轮.md`；待确认见 §3。
- 精华片段选段工具已按 Docker 规范常驻：Compose 项目 `p084-xhs-pickleball-plan`，容器 `p084-xhs-pickleball-plan-clip-tool`，仅本机 `http://127.0.0.1:8150`，`restart: unless-stopped`；数据 `~/DockerData/p084-xhs-pickleball-plan/data`，原视频只读挂载；证据 `specs/001-匹克球教程PWA/evidence/QA-clip-tool-Docker-2026-12-30.md`。

## §2 下一步
1. 等用户提供带中英字幕视频包后，另开任务接入 `files/media/<编号>.mp4` + `.zh.srt/.en.srt` 并实测 Media3 播放、双语字幕、全屏横屏。
2. 网页版 T003 补「添加到桌面」真机实测；T007 等视频到位后用 Docker 版 `clip_tool.py` 实测选段。
3. 用户确认后交中央 Skill 管家更新 `xiaohongshu-mobile-app-jump-local-zh`（仍写旧 `item` 入口，应改 `video_feed`）并重新分发项目副本。
4. 用户确认 8–11 章主题名与 5-23 错配问题后同步两端数据。
5. 026 管家补 084→S-05 项目索引（不跨项目改）。

## §3 未完成
- 安卓版：真实视频播放/字幕未测、视频包导入 UI 未做、全屏横屏未做（均超出本轮范围）。
- 网页版：T003 IMPLEMENTED/PARTIAL、T007 IMPLEMENTED/PARTIAL。
- 待确认：中央/项目 Skill `xiaohongshu-mobile-app-jump-local-zh` v1.0.0 仍写 `xhsdiscover://item/<id>`（应 `video_feed`）；026 共享环境登记簿 §6.3 未列 084→S-05；`android/app/build` 76.33M 含 APK 待用户确认是否清理。

## §4 红线
- 小红书：只用单标签 `xhs-login-7b23`，零点击只读、慢节奏；禁止自动发布/批量互动/代运营；目标账号「匹克球笔记」与登录账号「往后翻（运动版）」不混淆。
- 输入法：用户用微信输入法 + 双拼（`com.tencent.wetype/.plugin.hld.WxHldService`），禁止切换/重置/改输入法。
- 正式版保护：不覆盖正式包/正式数据/正式站；未授权不 commit/push；不动用户数据与原片；证据至少保留 30 天。

## §5 三日流水
- 2026-12-28：网页版 PWA 完成总结全量、分享复制修复、Pages 上线、微信群链接跳转实测。
- 2026-12-28：安卓版 v0.1.0 完成 Compose 工程、数据同步、真机验收（T001～T006 DONE/PASS）。
- 2026-12-28：阶段复盘（预交接 docs/、SDD 对齐补空态证据、磁盘清理 dry-run、复盘报告落盘）并 jcp 提交推送 `main`（HTTPS 代理不可用，经 GitHub Git Data API 推送，远端与本地一致）。
- 2026-12-29：修复 OPPO 点卡片跳小红书只显示封面不播放（`item`→`video_feed`，SW v16，0.2.1，commit c7c4e40 已部署）；OPPO 实测播放到 0:06/3:48，证据 `specs/001-匹克球教程PWA/evidence/QA-OPPO-跳转播放修复-2026-12-29.md`。
- 2026-12-30：网页版 v0.3.0 上线（5 条片段内嵌卡片、9:16 完整总结分享、折叠与仅播放键跳转，SW v18）；安卓 v0.2.0 打包 5 条片段并改为列表内嵌预览，红米 Note 12T Pro 实测。
- 2026-12-30：精华片段选段工具 `pwa/tools/clip_tool.py` 按 Docker 规范常驻部署（Compose `p084-xhs-pickleball-plan`，容器 `...-clip-tool`，`127.0.0.1:8150`，`restart: unless-stopped`；原视频只读挂载、数据落 `~/DockerData/p084-xhs-pickleball-plan/data`）；隔离冒烟测试 save/export 通过、生产 healthy、重启恢复通过；停掉上一轮临时 Python 进程，未动 8140 预览服务。12:12 修复空格键播放/暂停失效并升级镜像 `20261230-2`（回滚 `20261230-prev`），浏览器回归通过。来源改动待用户指令后再提交。

## §6 接续提示词
先读 HANDOFF.md §0–§6，按 §2 继续。


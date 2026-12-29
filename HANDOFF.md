# HANDOFF

## §0 常驻指针
- 项目规范：`AGENTS.md`、`.specify/memory/constitution.md`、`agent.md`（踩坑 / 小红书红线 / SDD 优化建议）。
- 架构与构建事实：`docs/architecture-facts.md`；风险与待验证：`docs/risks.md`。
- 功能文档：`specs/001-匹克球教程PWA/`（网页版）、`specs/002-匹克球教程安卓版/`（安卓版）。
- 验收证据：`specs/001-匹克球教程PWA/evidence/`、`specs/002-匹克球教程安卓版/evidence/`。
- 阶段复盘：`阶段复盘-2026-12-29-OPPO修复轮.md`（本轮 SDD 对齐、磁盘清理与文档对齐回执）；历史 `阶段复盘-2026-12-28-安卓版轮.md`。

## §1 当前进展
- 网页版 PWA v0.2.1 已上线 GitHub Pages：手机跳小红书改用 `xhsdiscover://video_feed/<id>`（OPPO 浏览器实测 3-1 进入 `DetailFeedActivity` 并播放到 0:06/3:48）；分享/复制/直达链接验收通过；T003 余「添加到桌面」、T007 待真实视频。
- 安卓版 v0.1.0（本地开发候选）开发/构建/真机验收完成，T001～T006 DONE/PASS；APK SHA-256 `64596166ddc6f29e617624fc11a7c018475fe3951dbaa0e9367c6233e6f843a7`。
- 手机红米 Note 11 5G（`WGBMXWDIAIFMPFCQ`）已安装安卓版，当前停在干净首页；输入法保持微信输入法双拼未动。
- 阶段复盘（2026-12-29 OPPO 修复轮）已完成：`check-sdd` PASS（14 Task：DONE 12 / IMPLEMENTED 2），报告 `阶段复盘-2026-12-29-OPPO修复轮.md`；待确认见 §3。

## §2 下一步
1. 等用户提供带中英字幕视频包后，另开任务接入 `files/media/<编号>.mp4` + `.zh.srt/.en.srt` 并实测 Media3 播放、双语字幕、全屏横屏。
2. 网页版 T003 补「添加到桌面」真机实测；T007 等视频到位后用 `clip_tool.py` 实测选段。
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

## §6 接续提示词
先读 HANDOFF.md §0–§6，按 §2 继续。


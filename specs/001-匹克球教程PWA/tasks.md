# 任务台账｜匹克球教程 PWA

无云端认证（AUTH-P01～P07 N/A）；无个人数据接入（仅本机 `localStorage` UI 状态）。证据路径相对本功能目录。当前产品版本 `0.3.1`（2026-12-30：5 条精华片段内嵌卡片、9:16 完整总结分享卡、折叠与仅播放键跳转；2026-12-29 0.2.1：OPPO 跳转改用 `video_feed`；上线：https://wanghoufan.github.io/p084-xhs-pickleball-plan/）。

| Task | AC | 任务 | 状态 | 验收 | 版本 | 证据 | 下一步/原因 |
|---|---|---|---|---|---|---|---|
| T001 | AC-001 | 搭建 PWA 列表页：`pwa/index.html`、`pwa/tools/build_data.py` 生成 235 条 `data.js`、图标与 manifest/SW 接入 | DONE | PASS | 0.1.0 | evidence/QA-2026-12-28.md | 已完成（后经 T005 改版：删网址行/顶部 header，历史见同一 QA 记录） |
| T002 | AC-002 | 页内嵌入播放：iframe 加载小红书笔记页、上一个/下一个、返回恢复滚动、「小红书 ↗」降级 | DONE | PASS | 0.1.0 | evidence/QA-2026-12-28.md | 已完成（桌面 iframe；播放层提示条已由 T006 按用户要求删除） |
| T003 | AC-004 | 手机真机安装验收与上线：仓库公开 + GitHub Pages 部署 + 真机安装实测 + `CHANGELOG.md` | IMPLEMENTED | PARTIAL | 0.2.0 | evidence/QA-T008-2026-12-28.md | 已公开仓库、Pages 部署 200、红米 Note 11 5G 真机打开与微信内打开通过；待补「添加到桌面」安装实测 |
| T004 | AC-003 | PWA 可安装与离线：manifest/图标、SW 注册缓存、停服离线、安装入口 | DONE | PASS | 0.1.0 | evidence/QA-2026-12-28.md; evidence/shot-08-断网离线打开.png | 已完成（缓存名随改版升至 `p084-pickleball-v16`） |
| T005 | AC-001,AC-005,AC-006,AC-007 | 总结全量接入（154/235）+ 卡片改版（通栏 17px、删网址行/顶部 header/播放层提示条）+ 章节主题标题 + 总结开关 + localStorage 持久化（滚动/搜索/章节/开关） | DONE | PASS | 0.2.0 | evidence/QA-T005-T007-2026-12-28.md; evidence/preview-全量总结154条-手机.png; evidence/preview-总结全宽17px-默认展开-开关.png; evidence/preview-总结折叠态-展开总结按钮.png; evidence/preview-第2章主题标题-匹克球进攻.png; evidence/preview-全部视图-第1章主题标题.png; evidence/preview-刷新前滚动到4-2.png; evidence/preview-刷新后仍在4-2.png | 已完成（localStorage 禁用降级未测，随 T003 补；8–11 章暂定名待确认） |
| T006 | AC-002 | 手机端点击卡片直跳小红书 App（`xhsdiscover://video_feed/<id>` 视频入口 → 1.2s 回退顶层笔记链接，落地 `DetailFeedActivity`） | DONE | PASS | 0.2.1 | evidence/QA-T005-T007-2026-12-28.md; evidence/QA-OPPO-跳转播放修复-2026-12-29.md; evidence/preview-点卡片直跳小红书App-1-1热身流程.png; evidence/oppo-修复前-只显示封面.png; evidence/oppo-修复后-点卡片跳转视频播放页.png | 已完成（红米 Note 12T Pro 小米浏览器实测；OPPO PLG110 浏览器原 `item` 入口只显示封面，已改 `video_feed` 并实测播放到 0:06/3:48；桌面 iframe 保留） |
| T007 | AC-008 | 精华片段选段小工具 `pwa/tools/clip_tool.py`：自动编号、I/O 起止点、循环试听、保存 `clips.json`、ffmpeg 导出 mp4+封面、多段拼接 | DONE | PASS | 0.3.0 | evidence/QA-clip-tool-Docker-2026-12-30.md; evidence/QA-T005-T007-2026-12-28.md | 已完成：Docker 常驻工具导出 2-1 至 2-5（2-5 两段拼接），接入网页卡片 |
| T008 | AC-009 | 单条分享：卡片右上角分享按钮，点一下直接复制「标题 + 完整总结 + 本条直达链接」并顶部提示；#c=编号 直达链接自动滚到并高亮 | DONE | PASS | 0.2.0 | evidence/QA-T008-2026-12-28.md; evidence/preview-卡片分享按钮-手机.png; evidence/preview-点分享直接复制并提示-手机.png; evidence/preview-红米Note11-5G-已上线HTTPS-点分享直接复制提示.png; evidence/preview-红米Note11-5G-微信群整条链接蓝色可点.png; evidence/preview-红米Note11-5G-微信内打开直达页.png; evidence/preview-红米Note11-5G-直达链接1-5高亮.png | 已完成（修复 HTTP 假复制；HTTPS 真机允许剪贴板权限后复制成功；微信群实测整条链接蓝色可点并跳转打开） |

任务依据：T001/T002/T004 依据 `AGENTS.md`（SDD Lite V1.8-R8）、`agent.md` 红线与后台浏览器约定、Skill `html`、`browseros-neo`；T005/T006 依据用户 2026-12-28 追加指令（`intent.md`）与 `agent.md` 踩坑；T007 依据用户「做快速切出起止片段的小工具」及方案 A 结论；T008 依据用户分享需求与「不用多选分享 / 点了直接复制并提示 / 少一步」（`intent.md` 傍晚追加段）（`plan.md` 增量方案）；T003 依据总规范 §3.5/§3.9（上线授权已获，待执行）。计划审查：分流 A，个人项目轻量审查，未派发子代理（N/A）。

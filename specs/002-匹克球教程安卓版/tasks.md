# 任务台账｜匹克球教程安卓版

无云端认证（AUTH-P01～P07 N/A）；无个人数据接入；产品版本 `0.2.1`（本地开发包，未上架；0.2.0 内置 5 条精华片段并在列表卡片内嵌预览，0.2.1 修复右侧播放键跳转小红书）。证据路径相对本功能目录。

| Task | AC | 任务 | 状态 | 验收 | 版本 | 证据 | 下一步/原因 |
|---|---|---|---|---|---|---|---|
| T001 | AC-005 | 数据同步脚本：`pwa/data.js` + 章节名 → `android/app/src/main/assets/data.json`（235/154/11 校验） | DONE | PASS | 0.1.0 | @/android/tools/sync_web_data.py; evidence/QA-安卓版-2026-12-28.md | - |
| T002 | AC-001,AC-002 | Compose 安卓工程：列表/搜索/章节主题/总结开关/状态持久化/分享按钮 | DONE | PASS | 0.1.0 | evidence/QA-安卓版-2026-12-28.md; evidence/01-启动列表-红米Note11-5G.png; evidence/02-关闭总结-折叠态.png; evidence/03-第2章筛选-匹克球进攻.png; evidence/04-搜索3-2.png; evidence/05-点分享复制提示.png; evidence/06-剪贴板验证-微信输入法粘贴候选.png; evidence/11-重启后-仍在第4章4-2附近.png; evidence/12-空态-无匹配结果.png | - |
| T003 | AC-004 | 详情页 16:9 视频占位 + 本地视频/外挂字幕路径预留（无视频时不联网、不跳小红书） | DONE | PASS | 0.1.0 | evidence/QA-安卓版-2026-12-28.md; evidence/07-详情页-视频待接入.png | 0.1.0 历史占位口径；0.2.0 内置片段回退见 T007 |
| T004 | AC-001 | Gradle 构建 debug APK，静态校验数据与包体不含 mp4 | DONE | PASS | 0.1.0 | evidence/QA-安卓版-2026-12-28.md | 0.1.0 历史口径；0.2.0 起按 T007 打包 5 条片段 |
| T005 | AC-001,AC-002,AC-003,AC-004 | 红米 Note 11 5G 真机安装，核对列表/总结/搜索/章节/持久化/分享/详情占位并截图 | DONE | PASS | 0.1.0 | evidence/QA-安卓版-2026-12-28.md; evidence/01-启动列表-红米Note11-5G.png; evidence/02-关闭总结-折叠态.png; evidence/03-第2章筛选-匹克球进攻.png; evidence/04-搜索3-2.png; evidence/05-点分享复制提示.png; evidence/06-剪贴板验证-微信输入法粘贴候选.png; evidence/07-详情页-视频待接入.png; evidence/08-持久化前-第2章折叠滚动.png; evidence/09-重启后-状态恢复.png; evidence/10-持久化前-第4章4-2附近.png; evidence/11-重启后-仍在第4章4-2附近.png; evidence/12-空态-无匹配结果.png | 输入法全程保持微信输入法双拼未变 |
| T006 | AC-001,AC-002,AC-003,AC-004,AC-005 | 回填 SDD（tasks/QA/HANDOFF/README）并跑 check-sdd | DONE | PASS | 0.1.0 | evidence/QA-安卓版-2026-12-28.md | - |
| T007 | AC-004,AC-006 | 将 5 条精华片段（2-1 至 2-5）打包进 APK `assets/clips/`，列表卡片内嵌封面+播放键，点视频在列表内预览（不自动播放、不跳详情）；全局关闭总结时视频和总结一起隐藏；详情页回退内置片段；安装红米 Note 12T Pro 与 OPPO PLG110 | DONE | PASS | 0.2.0 | evidence/QA-安卓版-内置片段-2026-12-30.md; evidence/QA-安卓版-OPPO安装-2026-12-30.md; evidence/preview-安卓-列表内嵌片段-2-5.png; evidence/preview-安卓-列表内嵌片段-当前.png; evidence/preview-安卓-详情页内置片段-2-4.png; evidence/oppo-安装启动-安卓版0.2.0.png | 已安装红米 Note 12T Pro 与 OPPO PLG110 实测；完整中英字幕视频仍走 `files/media/<编号>.mp4` 预留位 |
| T008 | AC-007 | 列表卡片右上角播放键绑定跳转小红书：同步 `id/token`，用 `xhsdiscover://video_feed/<id>` 直达视频笔记，未装小红书回退官方笔记页；其余区域不跳转；构建安装 Redmi Note 12T Pro 实测 | DONE | PASS | 0.2.1 | evidence/QA-安卓版-右侧播放键跳转小红书-2026-12-31.md; evidence/2026-12-31-安卓0.2.1-点右侧播放键跳转小红书.png | 已实测点 2-5 右侧播放键唤起小红书 | 

任务依据：`intent.md` 6 项确认与 2026-12-30 追加批准、`spec.md`、`plan.md`；个人项目轻量审查，未派发子代理（N/A）。

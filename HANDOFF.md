# HANDOFF
当前功能：`specs/001-匹克球教程PWA/`（匹克球教程 PWA，产品版本 0.2.0，已上线 https://wanghoufan.github.io/p084-xhs-pickleball-plan/）
当前进展：T001/T002/T004/T005/T006 已 DONE/PASS；本轮新增 T008 分享按钮（点一下直接复制标题+完整总结+本条直达链接 `#c=编号`，顶部提示已复制，不做多选）DONE/PASS（桌面 390×844 + 红米 Note 11 5G 小米浏览器实测）（证据 `specs/001-匹克球教程PWA/evidence/`，含 `preview-*.png`）；T007（选段工具 `pwa/tools/clip_tool.py`）IMPLEMENTED / PARTIAL；T003（GitHub Pages 上线 + 真机安装验收）TODO / NOT_RUN。
下一步：① T003 余项：真机「添加到桌面」安装实测（Pages 已上线、仓库已公开、CHANGELOG 已补）；② 等 `/Volumes/西数硬盘 ziyuan/0 资源/匹克球教程` 视频传完，重启 `python3 pwa/tools/clip_tool.py --videos "<该目录>"` 选段导出 `pwa/clips/<编号>.mp4`，再把片段播放器接入卡片「标题 → 片段 → 总结」；③ 第 8–11 章主题名（8 第三拍吊球 / 9 厨房线 / 10 网前截击 / 11 第三拍）为暂定，5-23 文稿与视频疑似错配，待用户确认；④ 改 `pwa/` 记得升 `sw.js` 的 `CACHE`（现 `p084-pickleball-v15`），push 后 Actions 自动部署 Pages；⑤ `xsec_token` 过期按 `agent.md` 红线 + `xiaohongshu-link-collect-local-zh` 重采后再 `python3 pwa/tools/build_data.py`。
已知指针：增量方案与决策见 `specs/001-匹克球教程PWA/plan.md`「增量方案（2026-12-28 下午）」；踩坑、红线、后台浏览器约定见 `agent.md`；最近复盘 `阶段复盘-2026-12-28-开发轮.md`；实测证据 `specs/001-匹克球教程PWA/evidence/`。
真实阻塞：无（视频传输属进行中待办）。
最近更新：2026-12-28 下午：接入 154 条总结、章节主题标题、总结开关、状态持久化、手机端直跳小红书 App、选段小工具；阶段复盘并首次提交推送。2026-12-28 傍晚：新增分享并上线 GitHub Pages；修复 HTTP 假复制（改 Clipboard API + 手动兜底）；HTTPS 真机复制、微信群整条链接点击跳转实测通过，SW `v15`。
不复制任务状态/验收矩阵。
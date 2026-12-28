# 小红书匹克球计划（P084）

围绕小红书「匹克球笔记」账号教程视频的资料整理与使用边界。

## 已沉淀资料

- `匹克球笔记-教程视频链接汇总.md`：目标账号全部 235 条视频，按 1-1 → 11-12 从最旧到最新排列，每条含标题与访问链接。
- `agent.md`「小红书使用红线与操作边界」：平台规则红线、风控风险、neo MCP 会话执行约定（单标签、零点击、慢节奏、写操作先确认）；`AGENTS.md` 入口已标为必读。
- `xhs_notes.json`：采集原始数据（noteId / 标题 / token / 序号）。
- `xiaohongshu-link-collect-local-zh/SKILL.md`、`xiaohongshu-mobile-app-jump-local-zh/SKILL.md`：两个 Skill 的项目内副本（与中央 60 Skill 仓库逐字节一致；中央为真源）。
- `pwa/`：**匹克球教程 PWA**（产品版本 0.2.0，已上线：https://wanghoufan.github.io/p084-xhs-pickleball-plan/）。
  - 列表 235 条，卡片显示「编号 + 标题 → 总结（154 条，17px 通栏左对齐，可一键全部折叠/展开）」，搜索框左侧「关闭总结 / 展开总结」开关；每章第一条上方显示章节主题（第 N 章 + 主题名，8–11 暂定名）；搜索词/章节/开关/滚动位置持久化，刷新或从 App 返回回到原位。
  - 每张卡片右上角有分享按钮：点一下直接复制「标题 + 完整总结 + 本条直达链接（`#c=编号`）」，顶部提示已复制；同伴打开链接自动滚到并高亮该条，不做多选分享。
  - 手机点卡片直跳小红书 App（先 `xhsdiscover://item/<id>`，1.2s 未离开则同标签打开笔记链接交由小米浏览器转 App）；桌面保留页内 iframe 浮层。
  - manifest + Service Worker 离线；改前端后升 `pwa/sw.js` 的 `CACHE`（现 `p084-pickleball-v15`）。
  - 本地预览：`python3 -m http.server 8140 --bind 0.0.0.0 --directory pwa` → 手机 `http://<Mac IP>:8140/index.html`（只用小米自带浏览器）。
  - 重建数据：`python3 pwa/tools/build_data.py`（默认读 `/Volumes/三星/H-DL-OB笔记/006网球匹克球/已整理/匹克球教程`）；重建图标：`python3 pwa/tools/make_icons.py`。
  - 精华片段选段工具：`python3 pwa/tools/clip_tool.py --videos "<原视频目录>"`（默认端口 8150）→ `http://127.0.0.1:8150`，设起止点循环试听、导出 `pwa/clips/<编号>.mp4` + `.jpg`，记录在 `pwa/clips.json`。
  - 实测记录与截图：`specs/001-匹克球教程PWA/evidence/`。

## 项目信息

- 本地目录：`084-ing-小红书匹克球计划`
- GitHub：`wanghoufan/p084-xhs-pickleball-plan`（public；已授权公开，用 GitHub Pages 上线）
- 状态：ing

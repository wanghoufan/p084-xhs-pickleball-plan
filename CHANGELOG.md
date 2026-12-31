# 更新记录｜匹克球笔记（网页版 PWA + 安卓版）

## 安卓版 0.2.1（本地开发候选 · 未发布 · 2026-12-31 构建）

- 状态：本地开发包，未上架应用商店、未纳入用户可见更新记录（无设置/关于页，N/A）；不写入「已发布」列表。
- 构建标识：`android/app/build/outputs/apk/debug/app-debug.apk`（40,189,889 bytes，SHA-256 `56ae373d07d283a5623b2eeec623de29c72e79784603362ecc82b4987dcf76c3`）；versionName `0.2.1` / versionCode `3`。
- 修复：列表卡片右上角播放键绑定跳转小红书，使用 `xhsdiscover://video_feed/<id>` 直达视频笔记；未安装小红书时回退官方笔记页；其余区域不跳转。
- 真机：已安装 Redmi Note 12T Pro，实测点 2-5 右侧播放键唤起小红书并显示 2-5 视频封面。
- SDD 证据指针：`specs/002-匹克球教程安卓版/evidence/QA-安卓版-右侧播放键跳转小红书-2026-12-31.md`

## 0.3.1（网页版补丁发布 · 2026-12-30）

- 发布渠道：GitHub Pages `https://wanghoufan.github.io/p084-xhs-pickleball-plan/`
- 构建/部署标识：commit `e04b687`；`pwa/sw.js` 缓存 `p084-pickleball-v19`；Pages workflow run `52687249931` success
- 修复：分享文案里的「点开直达这条」链接改为固定公网正式地址 `https://wanghoufan.github.io/p084-xhs-pickleball-plan/#c=<编号>`；此前在本地预览页复制会带出 `http://127.0.0.1:8140/index.html#c=2-1`，别人打不开。
- 实测：本地预览复制分享文案得到公网链接；公网链接在桌面浏览器与红米 Note 12T Pro 小米浏览器打开后自动滚动并高亮 2-1。
- SDD 证据指针：`specs/001-匹克球教程PWA/evidence/QA-分享链接公网修复-2026-12-30.md`

## 0.3.0（网页版功能发布 · 2026-12-30）

- 发布渠道：GitHub Pages `https://wanghoufan.github.io/p084-xhs-pickleball-plan/`
- 构建/部署标识：commit `71cc292`；`pwa/sw.js` 缓存 `p084-pickleball-v18`；`clips.js?v=18`；Pages workflow run `52685597668` success
- 新增：
  - 5 条精华片段接入网页卡片（2-1 至 2-5；2-5 为两段起止点拼接），默认有声、必须主动点中央播放键才播放；全局「关闭总结」时视频与总结一起隐藏；点标题可单条展开/收起。
  - 仅右侧播放按钮跳转小红书（`xhsdiscover://video_feed/<id>`），点标题、总结、空白处或片段区域不再误跳。
  - 有封面片段的条目分享改为 9:16 完整总结卡片（封面+编号+标题+完整总结，大字号）+ 复制分享文案；打开分享面板时隐藏原生视频避免遮挡。
  - 选段工具支持同一条视频多段起止点拼接导出（Docker 常驻版本 `20261230-4`）。
- 安卓版同步（本地候选 0.2.0，未上架）：5 条精华片段打包进 APK `assets/clips/`，列表卡片内直接显示封面与播放键，点视频即可在列表内预览，无需进入详情；详情页仍保留本机完整视频/外挂字幕预留位（优先播放 `files/media/<编号>.mp4`）。
- SDD 证据指针：`specs/001-匹克球教程PWA/evidence/QA-clip-tool-Docker-2026-12-30.md`、`specs/002-匹克球教程安卓版/evidence/`。

## 安卓版 0.2.0（本地开发候选 · 未发布 · 2026-12-30 构建）

- 状态：本地开发包，未上架应用商店、未纳入用户可见更新记录（无设置/关于页，N/A）；不写入「已发布」列表。
- 构建标识：`android/app/build/outputs/apk/debug/app-debug.apk`（40,260,385 bytes，SHA-256 `3b0891acb11a27bf221307adb8e805b4d8185593a5b7835d1c6e2e990ab5d8a5`）；versionName `0.2.0` / versionCode `2`。
- 内容：5 条精华片段（2-1～2-5）打包进 `assets/clips/`，列表卡片内嵌封面+播放键，点视频在列表内预览（不自动播放、不进入详情）；全局关闭总结时视频与总结一起隐藏；详情页优先本机 `files/media/<编号>.mp4` + 外挂字幕，否则回退内置片段；无 `INTERNET` 权限、无小红书跳转。
- 真机：已安装红米 Note 12T Pro 与 OPPO PLG110 实测。
- SDD 证据指针：`specs/002-匹克球教程安卓版/evidence/QA-安卓版-内置片段-2026-12-30.md`、`QA-安卓版-OPPO安装-2026-12-30.md`

## 0.2.1（网页版补丁发布 · 2026-12-29）

- 发布渠道：GitHub Pages `https://wanghoufan.github.io/p084-xhs-pickleball-plan/`
- 构建/部署标识：commit `c7c4e40`；`pwa/sw.js` 缓存 `p084-pickleball-v16`；Pages workflow run `52431443585` success
- 修复：手机浏览器点卡片/播放键跳小红书 App 改用官方视频入口 `xhsdiscover://video_feed/<id>`（原 `xhsdiscover://item/<id>` 默认按图文打开，OPPO 小红书 9.59.3 只显示一张封面不播放）；OPPO 浏览器实测进入 `DetailFeedActivity` 并播放到 0:06 / 3:48。
- SDD 证据指针：`specs/001-匹克球教程PWA/evidence/QA-OPPO-跳转播放修复-2026-12-29.md`

## 安卓版 0.1.0（本地开发候选 · 未发布 · 2026-12-28 构建）

- 状态：本地开发包，未上架应用商店、未纳入用户可见更新记录（无设置/关于页，N/A）；不写入「已发布」列表。
- 构建标识：`android/app/build/outputs/apk/debug/app-debug.apk`（34,794,285 bytes，SHA-256 `64596166ddc6f29e617624fc11a7c018475fe3951dbaa0e9367c6233e6f843a7`）
- 内容：原生 Kotlin + Compose + Media3；内置 235 条/154 条总结/11 章；搜索、章节筛选、总结开关、状态持久化、卡片分享（指向网页版）、详情页 16:9「视频待接入」与本地视频/外挂字幕预留；APK 不含视频、无 INTERNET 权限。
- SDD 证据指针：`specs/002-匹克球教程安卓版/evidence/QA-安卓版-2026-12-28.md`

## 0.2.0（网页版正式发布 · 2026-12-28）

- 发布渠道：GitHub Pages `https://wanghoufan.github.io/p084-xhs-pickleball-plan/`（仓库公开，Actions 自动部署 `pwa/`）
- 构建/部署标识：commit `c71a346`；`pwa/sw.js` 缓存 `p084-pickleball-v15`
- 新增与修复：
  - 154 条总结全量接入，通栏 17px 左对齐；章节主题标题；左上角「关闭/展开总结」；滚动/搜索/章节/开关状态持久化
  - 手机点卡片直跳小红书 App；本地选段小工具（待真实视频验收）
  - 单条分享：点一下复制「标题 + 完整总结 + 直达链接」；HTTPS 下走系统剪贴板 API（首次需在小米浏览器允许剪贴板权限，HTTP 本地预览改手动复制面板）
  - 分享链接单独成行；`#c=编号` 直达自动滚动并高亮
- SDD 证据指针：`specs/001-匹克球教程PWA/evidence/QA-T008-2026-12-28.md`、`QA-T005-T007-2026-12-28.md`

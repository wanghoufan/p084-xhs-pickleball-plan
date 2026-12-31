# 架构与构建事实｜匹克球教程

> 事实类真源汇总，HANDOFF 只留指针。更新：2026-12-31。

## 网页版 PWA（v0.3.1，正式上线）

- 入口：`pwa/index.html`（单页原生 HTML/CSS/JS，无构建步骤）；数据 `pwa/data.js`（235 条、154 条总结）；章节名 `CH_NAMES`（1–11）。
- 线上：GitHub Pages `https://wanghoufan.github.io/p084-xhs-pickleball-plan/`（仓库公开，`.github/workflows/pages.yml` 监听 `pwa/**` 自动部署）。
- 手机跳转：`openInApp(i)` 使用 `xhsdiscover://video_feed/<id>?xsec_token=…&xsec_source=pc_user`（小红书官方视频笔记入口；`item` 默认图文会只显示封面）；1.2 秒未离开回退 `https://www.xiaohongshu.com/explore/<id>`。
- 离线：`pwa/sw.js` 缓存名 `p084-pickleball-v19`；改前端需同步升缓存名。
- 精华片段：`pwa/clips.js?v=18` 注册 2-1 至 2-5，5 对 mp4/jpg 在 `pwa/clips/`；卡片内嵌有声视频（点中央播放键才播放），全局折叠一起隐藏，标题单条开关，只有右侧播放按钮触发 `openCard` 跳小红书；分享为 9:16 完整总结卡片（封面+标题+完整总结）并复制文案；分享文案直达链接固定使用公网正式地址（本地预览复制也不会带出 127.0.0.1）。
- 重建数据：`python3 pwa/tools/build_data.py`；选段工具生产入口为 Docker 常驻 `http://127.0.0.1:8150`，本地备用 `python3 pwa/tools/clip_tool.py --videos "<原视频目录>"`（端口 8150）。
- 本地预览：`python3 -m http.server 8140 --bind 0.0.0.0 --directory pwa`；手机只用小米自带浏览器（`com.android.browser`）。

## 精华片段选段工具（Docker 常驻，2026-12-30）

- 访问：仅本机 `http://127.0.0.1:8150`（无鉴权，不对局域网/外网公开）。
- Compose：项目 `p084-xhs-pickleball-plan`，服务/容器 `clip-tool` / `p084-xhs-pickleball-plan-clip-tool`，`restart: unless-stopped`；当前镜像 `20261230-4`（含多段拼接；回滚 `20261230-3`），部署副本 `~/Developer/coding/docker/p084-xhs-pickleball-plan`。
- 数据：`clips.json` 与 `clips/` 落 `~/DockerData/p084-xhs-pickleball-plan/data`；原视频目录只读挂载到 `/videos`（169 个视频）；备份目录 `~/DockerBackups/p084-xhs-pickleball-plan`。
- 健康检查：`GET /api/health` 返回 `{"ok":true,"service":"p084-clip-tool","videos":169}`；实例约定见 `docs/self-hosted-docker.md`。
- 代码兼容：`CLIPS_JSON` / `CLIPS_DIR` / `CLIP_TOOL_HOST` 等环境变量可配置，本地默认行为不变；`scan_videos` 跳过隐藏文件与 AppleDouble `._*`。

## 安卓版（v0.2.1，本地开发候选，未上架）

- 工程：`android/`，Kotlin + Jetpack Compose + Media3/ExoPlayer；包名 `com.wanghoufan.pickleball`，应用名「匹克球笔记」，minSdk 30，targetSdk 36，versionName `0.2.1`（versionCode 3）。
- 数据：`android/app/src/main/assets/data.json`，由 `python3 android/tools/sync_web_data.py` 从 `pwa/data.js` + `pwa/index.html` 的 `CH_NAMES` 生成（235/154/11 断言；2026-12-31 起同步 `id/token` 供右侧播放键跳小红书）。
- 构建：`cd android && JAVA_HOME=/opt/homebrew/opt/openjdk@21 ./gradlew assembleDebug`（Gradle wrapper 8.14.3，JDK 21，Android SDK `~/Library/Android/sdk`）；产物 `android/app/build/outputs/apk/debug/app-debug.apk`。
- APK 内置 5 条精华片段：`assets/clips/{2-1..2-5}.mp4` + 同名 `.jpg` 封面（合计约 9.6MB，Stored 不压缩）；无 `INTERNET` 权限、无 WebView。列表卡片内嵌封面+播放键，点视频即可在列表内播放（不自动播放）；关闭总结时视频和总结一起隐藏；详情页优先本机完整视频/外挂字幕，否则回退内置片段。列表卡片右上角播放键通过 `xhsdiscover://video_feed/<id>?xsec_token=…` 唤起小红书，未装小红书回退官方笔记页；其余区域不跳转。
- 本地视频与字幕预留：App 私有目录 `files/media/`；约定 `<编号>.mp4` + 外挂字幕 `<编号>.zh.srt` / `<编号>.en.srt`（也支持 `.vtt`）；有本机视频时优先于内置片段播放，仍保留未来完整中英字幕视频的接入位。
- 状态持久化：`SharedPreferences` 文件 `p084_android_ui`，存 q/ch/sumOpen/scrollIndex/scrollOffset。
- 真机：v0.1.0 红米 Note 11 5G；v0.2.0（内置片段+列表内嵌预览）已安装红米 Note 12T Pro 与 OPPO PLG110 实测；v0.2.1 已安装红米 Note 12T Pro，实测点 2-5 右侧播放键唤起小红书并显示视频封面（未登录时出现登录提示）；输入法红线：保持微信输入法双拼 `com.tencent.wetype/.plugin.hld.WxHldService`，不得切换。
- 测试证据：`specs/002-匹克球教程安卓版/evidence/QA-安卓版-2026-12-28.md`、`evidence/QA-安卓版-内置片段-2026-12-30.md`、`evidence/QA-安卓版-OPPO安装-2026-12-30.md`、`evidence/QA-安卓版-右侧播放键跳转小红书-2026-12-31.md`。

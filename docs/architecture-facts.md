# 架构与构建事实｜匹克球教程

> 事实类真源汇总，HANDOFF 只留指针。更新：2026-12-29。

## 网页版 PWA（v0.2.1，正式上线）

- 入口：`pwa/index.html`（单页原生 HTML/CSS/JS，无构建步骤）；数据 `pwa/data.js`（235 条、154 条总结）；章节名 `CH_NAMES`（1–11）。
- 线上：GitHub Pages `https://wanghoufan.github.io/p084-xhs-pickleball-plan/`（仓库公开，`.github/workflows/pages.yml` 监听 `pwa/**` 自动部署）。
- 手机跳转：`openInApp(i)` 使用 `xhsdiscover://video_feed/<id>?xsec_token=…&xsec_source=pc_user`（小红书官方视频笔记入口；`item` 默认图文会只显示封面）；1.2 秒未离开回退 `https://www.xiaohongshu.com/explore/<id>`。
- 离线：`pwa/sw.js` 缓存名 `p084-pickleball-v16`；改前端需同步升缓存名。
- 重建数据：`python3 pwa/tools/build_data.py`；选段工具：`python3 pwa/tools/clip_tool.py --videos "<原视频目录>"`（端口 8150）。
- 本地预览：`python3 -m http.server 8140 --bind 0.0.0.0 --directory pwa`；手机只用小米自带浏览器（`com.android.browser`）。

## 安卓版（v0.1.0，本地开发候选，未上架）

- 工程：`android/`，Kotlin + Jetpack Compose + Media3/ExoPlayer；包名 `com.wanghoufan.pickleball`，应用名「匹克球笔记」，minSdk 30，targetSdk 36，versionName `0.1.0`。
- 数据：`android/app/src/main/assets/data.json`，由 `python3 android/tools/sync_web_data.py` 从 `pwa/data.js` + `pwa/index.html` 的 `CH_NAMES` 生成（235/154/11 断言）。
- 构建：`cd android && JAVA_HOME=/opt/homebrew/opt/openjdk@21 ./gradlew assembleDebug`（Gradle wrapper 8.14.3，JDK 21，Android SDK `~/Library/Android/sdk`）；产物 `android/app/build/outputs/apk/debug/app-debug.apk`。
- 当前验收产物：34,794,285 bytes，SHA-256 `64596166ddc6f29e617624fc11a7c018475fe3951dbaa0e9367c6233e6f843a7`；APK 无 mp4/srt/vtt、无 `INTERNET` 权限、无小红书跳转/WebView。
- 本地视频与字幕预留：App 私有目录 `files/media/`；约定 `<编号>.mp4` + 外挂字幕 `<编号>.zh.srt` / `<编号>.en.srt`（也支持 `.vtt`）；当前为空，详情页显示「视频待接入」。
- 状态持久化：`SharedPreferences` 文件 `p084_android_ui`，存 q/ch/sumOpen/scrollIndex/scrollOffset。
- 真机：红米 Note 11 5G（adb `WGBMXWDIAIFMPFCQ`，Android 11）；输入法红线：保持微信输入法双拼 `com.tencent.wetype/.plugin.hld.WxHldService`，不得切换。
- 测试证据：`specs/002-匹克球教程安卓版/evidence/QA-安卓版-2026-12-28.md`。

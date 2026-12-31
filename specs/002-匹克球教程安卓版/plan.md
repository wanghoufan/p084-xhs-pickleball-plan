# 实现方案｜匹克球教程安卓版

引用已批准 `intent.md` 与 `spec.md`。

## 计划依据（分流 A 直接承接）
- 批准范围与不做：见 `intent.md`；当前不放入视频、不做导入 UI、不改网页版、不发布商店、不 commit/push。
- 环境：macOS 本机，JDK 21（`/opt/homebrew/opt/openjdk@21`），Android SDK `~/Library/Android/sdk`（platform 36、build-tools 36.0.0），Gradle wrapper 8.14.3（复用 068 工程 wrapper）；红米 Note 11 5G（adb `WGBMXWDIAIFMPFCQ`）真机。
- 复用：Gradle/AGP/Kotlin/Compose 版本与 Media3 1.11.1 参考本机 068、045 工程配置；数据源直接复用 `pwa/data.js` 与 `pwa/index.html` 的 `CH_NAMES`，不重复造数据；应用图标复用 `pwa/icons/icon-512.png`。
- 轻量审查：个人项目不派子代理，N/A。

## 工程结构

```
android/
  settings.gradle.kts / build.gradle.kts / gradle.properties / gradlew / gradle/wrapper/
  local.properties（sdk.dir，不入库）
  tools/sync_web_data.py      pwa/data.js + CH_NAMES → app/src/main/assets/data.json
  app/
    build.gradle.kts          applicationId com.wanghoufan.pickleball, minSdk 30, targetSdk 36, version 0.1.0
    src/main/AndroidManifest.xml
    src/main/assets/data.json 235 条 + chapters
    src/main/java/com/wanghoufan/pickleball/
      MainActivity.kt         单 Activity，Compose UI，列表 ↔ 详情切换 + 返回处理
      Data.kt                 解析 assets/data.json；Item/Chapter/Row 模型；分享文本与直达链接
      UiState.kt              SharedPreferences 持久化 q/ch/sumOpen/scrollIndex/scrollOffset
      PickleListScreen.kt     顶部开关+搜索、章节 chips、章节标题、卡片、总结（17sp 通栏左对齐）、分享按钮
      DetailScreen.kt         16:9 视频占位 / 本地 Media3 播放预留（files/media/<编号>.mp4 + 外挂字幕）、总结、上一条/下一条
      VideoStore.kt           本地视频/字幕路径解析（当前无文件 → 占位）
  app/src/main/res/           图标、主题、strings（应用名「匹克球笔记」）
```

## 关键设计
- UI 配色沿用网页版：底 `#F3F6F5`、卡片 `#FFFFFF`、描边 `#E1E8E5`、正文 `#16211D`、强调绿 `#0E7C5A`、弱强调 `#E6F3EE`；总结 17sp、行高 27.5sp、悬挂编号。
- 数据：`sync_web_data.py` 解析 `pwa/data.js` 中 `window.XHS_VIDEOS = [...]` 与 `pwa/index.html` 的 `CH_NAMES`，输出 JSON（items + chapters），并校验数量 235/154/11。
- 列表：Compose `LazyColumn` 扁平化 rows（章标题 + 卡片）；搜索按 `title/code`，章节筛选按 `ch`；`LazyListState` 首项 index+offset 持久化；搜索/章节/开关变更后重置或恢复。
- 分享：`ClipData.newPlainText` 写系统剪贴板；文案与网页版一致（链接单独成行，指向 GitHub Pages 网页版 `#c=<编号>`）；Toast 提示。
- 视频占位：详情页顶部 `aspectRatio(16f/9f)` 深色区域，中央显示「视频待接入」+ 说明；`VideoStore` 检查 `filesDir/media/<code>.mp4`；有文件时 `ExoPlayer` + `PlayerView`（16:9，挂载 `.zh.srt`/`.en.srt` 外挂字幕），无文件不创建播放器、不联网。APK 不打包视频。
- 验证：Gradle `assembleDebug`；单元/静态检查数据数量；`adb install -r` 到 `WGBMXWDIAIFMPFCQ`（新包名，不覆盖其他应用），截图核对列表/总结/搜索/章节/详情占位/分享。

## 产品版本与发布
- 安卓版版本 `0.1.0`（本地开发包，未上应用商店）；内部 SDD：T001～T006。
- 不做 commit/push；网页版线上不受影响。

## 增量方案（2026-12-30：内置 5 条精华片段 + 列表内嵌预览 + OPPO 安装）

- 依据：`intent.md`「追加批准与变更（2026-12-30）」；分流 A 直接承接，轻量增量整改。
- 资源：将 2-1～2-5 的 mp4 与同名 jpg 封面复制到 `android/app/src/main/assets/clips/`（约 9.6MB，`noCompress` Stored）；`VideoStore.bundledClipUri()` 返回 `asset:///clips/<编号>.mp4`，本机 `files/media/<编号>.mp4` 仍优先。
- 列表：`PickleListScreen.kt` 新增 `InlineClip`，用 Media3 ExoPlayer 直接在卡片内显示封面 + 中央播放键，点击播放/暂停、不自动播放、不进入详情；`sumOpen=false` 时 `InlineClip` 与总结一起不渲染；标题 → 片段 → 总结。
- 详情：`DetailScreen.kt` 在无本机完整视频时回退内置片段，仍保留 `files/media/<编号>.mp4` + 外挂字幕预留；无本机也无内置时保留「视频待接入」。
- 版本：`versionCode 2` / `versionName 0.2.0`；APK `android/app/build/outputs/apk/debug/app-debug.apk`（40,260,385 bytes，SHA-256 `3b0891acb11a27bf221307adb8e805b4d8185593a5b7835d1c6e2e990ab5d8a5`），无 `INTERNET` 权限。
- 真机：红米 Note 12T Pro（列表内嵌 2-5、详情 2-4/2-5 播放；截图与 QA `evidence/QA-安卓版-内置片段-2026-12-30.md`）；OPPO PLG110（`adb install -r` 成功、versionName 0.2.0/versionCode 2、启动列表正常；`evidence/QA-安卓版-OPPO安装-2026-12-30.md`）；OPPO 自带浏览器打开线上 PWA v0.3.1 通过（同设备截图在 001 evidence）。


## 增量方案（2026-12-31：右侧播放键跳转小红书）

- 依据：`intent.md`「追加批准与变更（2026-12-31：右侧播放键跳转小红书）」；分流 A 直接承接，轻量增量整改。
- 数据：`android/tools/sync_web_data.py` 把 `pwa/data.js` 的 `id`、`token` 写入 `android/app/src/main/assets/data.json`；`Data.kt` 的 `Lesson` 增加 `id/token`。
- 交互：`PickleListScreen.kt` 列表卡片右上角播放按钮绑定 `openLessonInXiaohongshu(ctx, lesson)`；用 `xhsdiscover://video_feed/<id>?xsec_token=…&xsec_source=pc_user`，`ActivityNotFoundException` 回退 `https://www.xiaohongshu.com/explore/<id>`；其余区域不跳转。
- 版本：`versionCode 3` / `versionName 0.2.1`；APK `android/app/build/outputs/apk/debug/app-debug.apk`（40,189,889 bytes，SHA-256 `56ae373d07d283a5623b2eeec623de29c72e79784603362ecc82b4987dcf76c3`）。
- 真机：红米 Note 12T Pro 安装 `0.2.1`，点 2-5 右侧播放键唤起小红书（`com.xingin.xhs/...HalfWelcomeActivity`，显示 2-5 视频封面与登录提示）；证据 `evidence/QA-安卓版-右侧播放键跳转小红书-2026-12-31.md`。

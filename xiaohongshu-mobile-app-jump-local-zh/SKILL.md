---
name: xiaohongshu-mobile-app-jump-local-zh
description: 手机端（网页 / PWA / 列表页）点小红书视频条目时，不再嵌 iframe 网页版（只会弹下载、提示「仅支持在小红书 APP 内查看」），而是直接跳进已安装的小红书 App 播放；含 xhsdiscover 深链、1.2 秒回退顶层打开笔记链接、小米浏览器拦截自定义协议的实测结论与真机验收步骤。触发词「小红书跳转」。
metadata:
  version: "1.0.0"
  language: zh-CN
---

# 手机端小红书视频直接跳 App

## 触发词

- 小红书跳转〔用户〕

## 什么时候用

- 用户要在**手机端**（PWA、网页、列表页）看小红书的视频，说「点开就弹下载」「怎么让我下载小红书」「我已经有 App 了为什么不直接跳转」「点开别进网页版」。
- 已经用 iframe 嵌了 `www.xiaohongshu.com/explore/<id>?xsec_token=…`，桌面能播，但手机上只出「当前内容仅支持在小红书 APP 内查看」/下载引导。
- 要点：**桌面/平板继续用 iframe 页内播放；只在手机端改成跳 App**。

## 先搞清原因（别再往 iframe 里加东西）

1. 小红书的手机网页版对笔记页是「App 墙」：只显示「当前内容仅支持在小红书 APP 内查看」「打开 APP 查看」「下载」，不给网页播。
2. iframe 里再点这些引导，浏览器也不允许从 iframe 唤起 App，结果只剩「下载小红书」提示。
3. 所以手机端**不要走 iframe**，点击条目直接调起已安装的小红书 App。

## 落地做法（三件事）

### 1. 手机端判定 + 点击分支

```js
var isMobile = /Android|iPhone|iPad|iPod|HarmonyOS|Mobile/i.test(navigator.userAgent);

// 卡片点击
if (isMobile) { openInApp(i); return; }      // 手机：跳 App
history.pushState({ v: i }, '', '#v=' + i);
showPlayer(i);                                // 桌面/平板：保留 iframe 播放层
```

### 2. 先试小红书自己的深链（App 注册了 `xhsdiscover://item/<noteId>`）

```js
function appUrl(item) {
  return 'xhsdiscover://item/' + item.id +
    '?xsec_token=' + encodeURIComponent(item.token) + '&xsec_source=pc_user';
}
```

`xhsdiscover://item/<noteId>` 是小红书 App 在 AndroidManifest 里真实注册的 authority（可 `adb shell dumpsys package com.xingin.xhs | grep -i scheme` 或看它自家 H5 的 bundle 里拼出来的 `xhsdiscover://item/`）。Chrome 等浏览器允许时会直接拉起 App。

### 3. 1.2 秒未跳走 → 用「同标签」顶层打开小红书官方笔记链接

```js
function openInApp(i) {
  var it = DATA[i];
  var left = false;
  function onVis() { if (document.hidden) { left = true; cleanup(); } }
  function cleanup() {
    clearTimeout(appJumpTimer);
    document.removeEventListener('visibilitychange', onVis);
  }
  document.addEventListener('visibilitychange', onVis);
  appJumpTimer = setTimeout(function () {
    cleanup();
    if (left) return;                       // 已经被 App 接走，不再跳
    window.location.href = noteUrl(it);     // https://www.xiaohongshu.com/explore/<id>?xsec_token=…&xsec_source=pc_user
  }, 1200);
  window.location.href = appUrl(it);        // 先试深链
}
```

- 小米自带浏览器（`com.android.browser`）会把 `xiaohongshu.com` 链接交给已安装的小红书 App（落到 `com.xingin.xhs/com.xingin.matrix.detail.activity.DetailFeedActivity`），实测可正常播。
- 播放层里的「小红书 ↗」按钮在手机端也改成 `appUrl(it)`、去掉 `target=_blank`。

## 踩过的坑（都是实测结论）

| 做法 | 结果 |
|---|---|
| 手机端 iframe 嵌小红书网页版 | 只出「仅支持 App 内查看」/下载引导，不能播 |
| 页面里 `location.href = 'xhsdiscover://…'` 或 `<a href="xhsdiscover://…">` | **小米浏览器静默拦截**，logcat：`java.net.MalformedURLException: unknown protocol: xhsdiscover`（`UrlHandler.shouldOverrideUrlLoading`）；`intent://…;package=com.xingin.xhs` 同样被拦（`unknown protocol: intent`） |
| `window.open(noteUrl, '_blank')` | 小米浏览器弹「<域名> 正在申请新建窗口 [拒绝][允许]」，多一层弹窗 |
| `location.href = noteUrl` 同标签打开 | 正常，小米浏览器识别后直接交小红书 App（实测进入 DetailFeedActivity 播放） |
| 只跳 `xhsdiscover://item/<id>` 不设回退 | 在小米浏览器里什么都不发生，用户以为坏了 → 必须留 1.2 秒回退 |
| 给 `xhsdiscover://` 带 `?xsec_token=…`、不带 token | 都能解析到 `NoteDetailActivity`（`am start` 级可验证）；浏览器端一律被拦，不必纠结参数 |

其他：
- `xsec_token` 有有效期（官方没公布固定时长，短则几小时、长可几天，具体由服务端定）。过期后 App 侧表现是加载失败/内容不可看，需要重新采集新 token（属于既有链接采集流程，不在本 Skill 范围）。
- 小红书 App 自己出现「账号下线通知：账号存在安全风险，请验证后重新登录」时，点进去会「视频加载失败，请重试」，这是 App 登录态问题，不是跳转坏了。
- 改了前端记得升 Service Worker 的 `CACHE` 版本，不然手机还读旧缓存。

## 真机验收（Android）

1. 先确认设备是用户指定的那一台：`adb devices -l`，对 `ro.product.marketname`。
2. 本机起预览服务要监听局域网：`python3 -m http.server <port> --bind 0.0.0.0 --directory <目录>`；手机访问 `http://<电脑局域网IP>:<port>/…`。
3. **只用手机自带浏览器打开，并显式指定包名**（不带 `-p` 会落到 Chrome）：
   ```bash
   adb -s <serial> shell am start -p com.android.browser -n com.android.browser/.BrowserActivity \
     -a android.intent.action.VIEW -d "http://<ip>:<port>/index.html"
   ```
4. 在手机屏上点一条卡片，然后核对前台 Activity：
   ```bash
   adb -s <serial> shell "dumpsys activity activities | grep topResumedActivity | head -1"
   # 期望：com.xingin.xhs/com.xingin.matrix.detail.activity.DetailFeedActivity
   ```
   配合 `adb -s <serial> exec-out screencap -p > shot.png` 截图取证（应看到该笔记的视频页）。
5. 若没进去：`adb -s <serial> logcat -d | grep -i "unknown protocol\|UrlHandler\|shouldOverride"`，确认是不是被浏览器拦在自定义协议那一步——拦了就走回退的 https 链接。
6. 不要拿未指定包名的 `am start -a VIEW -d …` 做验证：默认会打开 Chrome。

## 回执（收尾给一句话）

> 手机端跳转：点条目 → 深链 `xhsdiscover://item/<id>` → 1.2 秒未离开则同标签打开小红书笔记链接 → 实测 <手机型号> 上进入 `DetailFeedActivity` 并播放《<标题>》。（截图：<路径>）
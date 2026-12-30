# QA · 精华片段选段工具 Docker 化部署（2026-12-30）

- Task / AC / 版本：T007 / AC-008 / 产品版本 0.3.0（网页版，2026-12-30 上线 commit `71cc292`）

- 被测产物：`pwa/tools/clip_tool.py` + 新增 `Dockerfile` / `compose.yaml` / `.dockerignore` / `.env.example` / `docker/env.template`
- 部署目标：Mac Mini Docker Desktop；项目 slug `p084-xhs-pickleball-plan`
- 部署副本：`~/Developer/coding/docker/p084-xhs-pickleball-plan`
- 持久化数据：`~/DockerData/p084-xhs-pickleball-plan/data`
- 备份目录：`~/DockerBackups/p084-xhs-pickleball-plan`
- 监听：宿主机 `127.0.0.1:8150` → 容器 `8150`

## 代码调整（为容器化所必需，保持本地默认兼容）

1. `clip_tool.py` 支持环境变量：`CLIPS_JSON`、`CLIPS_DIR`（默认仍为 `pwa/`）、`CLIP_TOOL_VIDEOS`、`CLIP_TOOL_HOST`、`CLIP_TOOL_PORT`；新增 `--host`（默认 `127.0.0.1`，容器内 `0.0.0.0`）。
2. `save_clips()` 自动创建父目录；导出返回值在数据目录不在工程内时回退为绝对容器路径，避免 `relative_to(PROJECT_DIR)` 抛错。
3. 新增 `GET /api/health` 健康端点（`{"ok":true,"service":"p084-clip-tool","videos":N}`）。
4. `scan_videos()` 跳过隐藏文件/目录（包括外置盘 AppleDouble `._*`）；原因：Docker bind mount 下对 `._.stfolder` 等 AppleDouble 执行 `stat` 会返回 `PermissionError: [Errno 1] Operation not permitted`，此前直接退出。跳过隐藏项后 169 个视频正常加载。

## 构建

- 基础镜像：`python:3.12-slim-bookworm` + `apt-get install ffmpeg`。
- 直连 Docker Hub 超时，按规范走国内镜像后本地 tag：
  `docker pull docker.m.daocloud.io/library/python:3.12-slim-bookworm` → `docker tag ... python:3.12-slim-bookworm`；
  Dockerfile 保持官方镜像名，未写 `# syntax=`。
- 构建上下文 24.4kB（`.dockerignore` 白名单仅保留 `pwa/tools/clip_tool.py`）；修复 COPY 后脚本权限 `0644`（首次以非 root 用户运行曾因 600 权限 `Permission denied` 退出）。
- 镜像：`p084-xhs-pickleball-plan-clip-tool:20261230`
- 镜像 ID：`sha256:6313005dc5db1c5b98beaf3de87243b587d6e8348e409b3a0f84ddd58751bcf4`

## 隔离冒烟（临时数据目录，未触碰生产数据）

| 检查 | 结果 |
|---|---|
| `/api/health` | `{"ok": true, "service": "p084-clip-tool", "videos": 169}` |
| `/api/videos` | 返回 169 个视频，目录 `/videos`，首条 `1-1 /videos/1.Ben Johns 匹克球基础/1.热身流程.mp4` |
| `/api/file/0` Range 0-1023 | HTTP 206，`Content-Range: bytes 0-1023/61237336` |
| `/api/save` | `{"ok": true}` |
| `/api/export` | `{"ok": true, "file": "/data/clips/smoke-test.mp4", "poster": "/data/clips/smoke-test.jpg", "size": 22503, "duration": 1.0}` |
| 临时数据目录 | `clips.json` + `clips/smoke-test.mp4` + 封面生成，测试后已删除临时目录与测试容器 |

## 生产核验

- 启动前已停止上一轮临时 Python 进程（PID 82072，命令 `python3 pwa/tools/clip_tool.py --videos ... --port 8150`，非 Docker，仅此进程释放 8150）。
- Compose：`docker compose --env-file .env.local up -d --force-recreate`。
- `docker inspect`：`status=running health=healthy restart=unless-stopped user=501:20 readOnly=true`，`ports={"8150/tcp":[{"HostIp":"127.0.0.1","HostPort":"8150"}]}`。
- `lsof -nP -iTCP:8150 -sTCP:LISTEN`：`com.docke` 监听 `127.0.0.1:8150`。
- `GET /api/health`：`{"ok": true, "service": "p084-clip-tool", "videos": 169}`。
- `GET /`：HTTP 200，`text/html; charset=utf-8`，11,684 bytes，标题「匹克球教程 · 精华片段选段工具」。
- `GET /api/videos`：`dir=/videos`，169 个视频；启动时 `clips=0`。
- 发现临时服务运行期间（12:01）用户在页面保存的 `pwa/clips.json`（`2-1`，63.4–71.1s，`exported:false`），已原样复制到 `~/DockerData/p084-xhs-pickleball-plan/data/clips.json` 并在 `~/DockerBackups/p084-xhs-pickleball-plan/20261230-clips-before-docker/clips.json` 留快照；重新请求 `/api/videos` 回读该 1 条已存起止点（无测试数据污染）。
- `HEAD /api/file/0 Range: bytes=0-1023`：HTTP 206，`Content-Range: bytes 0-1023/61237336`。
- 容器内 `id`：`uid=501 gid=20`；`/data` 可写，写入并删除 `.write-test` 成功；`/data` 仅含 `clips/`。
- 重启验证：`docker compose restart` 后 `StartedAt` 更新，健康恢复 `healthy`，健康端点仍返回 169 个视频。
- 容器日志：`视频目录：/videos（169 个视频）`、`监听：0.0.0.0:8150`。

## 空格键播放/暂停修复（2026-12-30 12:12，镜像 `20261230-2`）

- 用户反馈：按空格键播放/暂停不行，会卡住。
- 原因：原键盘监听绑定在冒泡阶段且忽略所有输入框；焦点停在起点/止点/编号输入框时按空格什么都不做；焦点在按钮或视频控件时又会与按钮原生空格激活/视频快捷键叠加，造成不切换或误触发焦点按钮。
- 修复：`keydown` 改捕获阶段；用 `e.code === 'Space'`（并兼容 `key`）判断空格，兼容输入法；输入法组词中（`isComposing`/`keyCode 229`）不拦截；空格统一 `preventDefault()` + `stopPropagation()`，忽略 `e.repeat`，并直接调用 `togglePlay()`（不再模拟点击焦点按钮）；`v.play()` reject 时在状态栏显示「播放失败」。
- 浏览器回归（browser-operator，本机 `http://127.0.0.1:8150`，修复后刷新页面）：
  1. 焦点在编号输入框：空格由暂停变播放（`currentTime 0→3.047`），编号值保持 `1-1` 不插入空格；再按空格暂停。
  2. 焦点在「循环这一小段：关」按钮：按空格视频播放/暂停各一次，按钮文本保持「关」未被二次激活。
  3. 焦点在视频控件：空格播放一次，`paused=true→false`，未双触发。
- 部署：镜像 `p084-xhs-pickleball-plan-clip-tool:20261230-2`（ID `sha256:cc71fe2d20d9f53cac209b7a83067f9a515a7657097efe6c790f19f4046b9068`），容器 `healthy`，`/api/health` 200；回滚镜像 `20261230-prev`。

## 结论与边界

- PASS（Runtime 层）：镜像构建、Compose 配置、健康检查、169 视频读取、Range 206、持久化目录读写、重启自动恢复均通过。
- 未测/边界：未进行重新开机后的自启实测（按 `restart: unless-stopped` 由 Docker 守护托管）；未在生产数据上写入测试片段（隔离临时目录已验证 save/export 与 ffmpeg 输出，生产 `/data` 仅做了权限读写检查并保留用户已存 `2-1` 起止点）；工具无鉴权，保持仅回环监听。
- 回滚点：首次部署无上一版镜像；后续升级以 `IMAGE_TAG` 回退上一 tag 并 `up -d --force-recreate`，无数据库变更。
## 多段起止点拼接导出（2026-12-30 12:55，镜像 `20261230-4`）

- 需求：同一条原视频可选两段起止点，按顺序拼成一个预览视频；片段工具支持新增/切换/删除多段，并可按多段试听。
- 实现：后端 `/api/save`、`/api/export` 接受 `segments: [{start,end}, ...]`，兼容旧 `{start,end}`；`export_clip` 多段时用 ffmpeg 多输入 `-ss/-t` + `filter_complex concat`（视频+音轨一起拼接，无音轨也能处理），封面取第一段中点；保存时若片段变化会清除旧的 `exported` 状态。
- 隔离验证：临时目录 `CLIPS_DIR=/tmp/...` 用 2 段 `5–7s + 30–32.5s` 导出，ffprobe 时长 `4.500000s`、含 AAC 音轨、494,615 bytes；临时 HTTP 服务和 Docker 容器内各跑通一次多段导出。
- UI 验证（浏览器）：2-1 旧记录兼容显示为 1 段；点「+ 新增一段」生成第 2 段，填写止点后按钮变为「试听拼接（2 段）」且合计 9.7 秒；点试听从第 1 段起点开始播放；删除段恢复 1 段（未在生产数据保存/导出测试数据）。
- 部署：镜像 `p084-xhs-pickleball-plan-clip-tool:20261230-4`，容器 healthy，`/api/health` 返回 169 个视频；旧镜像 `20261230-3` 保留可回滚；备份 `DockerBackups/.../20261230-clips-before-multi-segment.json`。

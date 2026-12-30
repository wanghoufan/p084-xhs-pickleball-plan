# 匹克球精华片段选段工具 · 自托管 Docker 规范（实例事实）

> 依据：`~/.agents/rules/docker.md` V1.1、`~/.agents/rules/background-services.md`。
> 本文只记录 P084 的实例事实；通则见中央规范。

## 1. 项目标识与四类目录

`project_slug` = **`p084-xhs-pickleball-plan`**（docker / DockerData / DockerBackups 与 Compose 项目名保持一致）。

| 角色 | 路径 |
|---|---|
| 开发源码 | `/Users/zzymima0000/Developer/coding/1.Active/084-ing-小红书匹克球计划` |
| Docker 部署副本 | `/Users/zzymima0000/Developer/coding/docker/p084-xhs-pickleball-plan` |
| 业务持久化 | `/Users/zzymima0000/DockerData/p084-xhs-pickleball-plan/data`（`clips.json`、`clips/`） |
| 备份目录 | `/Users/zzymima0000/DockerBackups/p084-xhs-pickleball-plan` |

## 2. 运行契约

- Compose 项目：`p084-xhs-pickleball-plan`；服务：`clip-tool`；容器：`p084-xhs-pickleball-plan-clip-tool`。
- 镜像：`p084-xhs-pickleball-plan-clip-tool:<IMAGE_TAG>`（当前 `20261230-2`，含空格键修复；回滚镜像 `20261230-prev`）。
- 端口：宿主机 `127.0.0.1:8150` → 容器 `8150`；容器内脚本监听 `0.0.0.0:8150`，宿主只绑回环。**无登录鉴权，不对外网/局域网公开。**
- 重启策略：`restart: unless-stopped`；Docker Compose 托管生命周期，不建 launchd/守护脚本。
- 只读根文件系统 `read_only: true` + `tmpfs /tmp:256m`；容器内以宿主 UID `501:GID 20` 运行；`cap_drop: ALL`、`no-new-privileges`。
- 健康检查：`GET /api/health` 返回 `{"ok":true,"service":"p084-clip-tool","videos":169}`；`docker inspect` 健康状态 `healthy`。

## 3. 挂载与数据

| 挂载 | 容器路径 | 说明 |
|---|---|---|
| `APP_DATA_DIR`（DockerData 的 `data/`） | `/data`（读写） | `CLIPS_JSON=/data/clips.json`，`CLIPS_DIR=/data/clips`；保存起止点与导出 720p 片段/封面 |
| `VIDEOS_DIR`（原视频目录） | `/videos`（只读 `:ro`） | 外置硬盘原片只读挂载；`scan_videos` 跳过隐藏文件及 `._*` AppleDouble 文件（Docker bind mount 下 stat 会 EPERM） |

- 不使用 Docker Named Volume（无数据库）。
- 备份：业务数据为 JSON 与导出视频，直接快照 `~/DockerData/p084-xhs-pickleball-plan/data` 到 `~/DockerBackups/p084-xhs-pickleball-plan/`；不删原片、不把真实数据提交 Git。
- 迁移记录：首次部署时数据目录为空；临时 Python 服务运行期间（2026-12-30 12:01）用户在页面保存了一条 `2-1` 起止点（63.4–71.1s，`exported:false`），已原样复制到 `DockerData/.../data/clips.json` 并在 `DockerBackups/.../20261230-clips-before-docker/clips.json` 留快照；原视频目录含 169 个可用视频。

## 4. 环境变量

模板：`.env.example` / `docker/env.template`；部署副本私有 `.env.local`（权限 `600`，不入 Git，无秘密）。

| 变量 | 当前值/作用 |
|---|---|
| `PROJECT_SLUG` / `COMPOSE_PROJECT_NAME` | `p084-xhs-pickleball-plan` |
| `APP_PORT` | `8150`（宿主机回环端口，容器内固定 8150） |
| `PUBLIC_APP_URL` | `http://127.0.0.1:8150` |
| `APP_DATA_DIR` | `/Users/zzymima0000/DockerData/p084-xhs-pickleball-plan/data` |
| `APP_BACKUP_DIR` | `/Users/zzymima0000/DockerBackups/p084-xhs-pickleball-plan` |
| `VIDEOS_DIR` | `/Volumes/西数硬盘 ziyuan/0 资源/匹克球教程` |
| `IMAGE_TAG` | 当前 `p084-xhs-pickleball-plan-clip-tool:20261230-2`（回滚 `20261230-prev`） |
| `HOST_UID` / `HOST_GID` | `501` / `20`（容器进程以宿主用户运行，写 DockerData 权限一致） |

## 5. 部署、升级、回滚

```bash
# 首次/变更后（部署副本目录；Compose 配置变更必须 --force-recreate）
cd ~/Developer/coding/docker/p084-xhs-pickleball-plan
docker compose --env-file .env.local up -d --build --force-recreate
docker compose --env-file .env.local ps

# 启停（不删除数据）
docker compose --env-file .env.local stop
docker compose --env-file .env.local start

# 健康检查
curl --noproxy '*' http://127.0.0.1:8150/api/health
```

- 部署副本只放同步后的源码副本和 `.env.local`；日常业务代码改开发目录，再重新同步副本并重建。
- `Dockerfile` 首行不加 `# syntax=`；本机直连 Docker Hub 超时时先走国内镜像再 tag（不改 Dockerfile 官方基础镜像名）：
  `docker pull docker.m.daocloud.io/library/python:3.12-slim-bookworm && docker tag docker.m.daocloud.io/library/python:3.12-slim-bookworm python:3.12-slim-bookworm`
- 回滚：保留上一版镜像 tag，将部署副本 `.env.local` 的 `IMAGE_TAG` 改回上一 tag，然后 `docker compose --env-file .env.local up -d --force-recreate`。无数据库 Migration。
- 公开 URL/HTTPS/Auth：当前仅本机回环 `http://127.0.0.1:8150`，无域名、无 HTTPS、无登录；如未来要局域网/外网访问，先补鉴权与 HTTPS 方案，不直接改绑定地址。
- 云主机迁移：保持 `project_slug`、Compose 服务名、环境变量职责不变，按 `docker.md` §2.2/§7 映射 `/srv/apps`、`/srv/data`、`/srv/backups` 并重新确认挂载与防火墙。

## 6. 部署记录

- 2026-12-30 12:01：创建四类目录，构建镜像 `p084-xhs-pickleball-plan-clip-tool:20261230`（基础 `python:3.12-slim-bookworm` + `ffmpeg`，通过国内镜像拉取基础镜像后本地 tag；构建上下文仅 24.4kB）。
- 2026-12-30 12:05：隔离临时数据目录冒烟测试通过：`/api/health`、169 个视频、Range 206、`/api/save`、`/api/export`（ffmpeg 1 秒片段 22,503 bytes + 封面 36,614 bytes）。
- 2026-12-30 12:05：停止上一轮临时 Python 服务（PID 82072，非 Docker），启动生产 Compose 容器 `p084-xhs-pickleball-plan-clip-tool`；`healthy`、`127.0.0.1:8150` 监听、`/api/videos` 169 个、数据目录可写。
- 2026-12-30 12:06：`docker compose restart` 后健康恢复 `healthy`；`restart=unless-stopped`。镜像 ID `sha256:6313005dc5db1c5b98beaf3de87243b587d6e8348e409b3a0f84ddd58751bcf4`。
- 2026-12-30 12:07：发现并迁移临时服务期间保存的 `pwa/clips.json`（`2-1`，63.4–71.1s，未导出）到 DockerData；API `/api/videos` 回读 1 条已存起止点；DockerBackups 留快照。项目 `.gitignore` 增加 `pwa/clips.json`、`pwa/clips/`，避免运行数据误提交。
- 2026-12-30 12:12：修复空格键播放/暂停失效：键盘事件改捕获阶段，使用 `e.code === 'Space'` 兼容输入法，`preventDefault` + `stopPropagation` 并忽略重复触发；焦点在编号/起点止点输入框、按钮、视频控件时按空格都只切换一次，不再误触焦点按钮或原生视频快捷键。镜像升级 `20261230-2`（ID `sha256:cc71fe2d20d9f53cac209b7a83067f9a515a7657097efe6c790f19f4046b9068`），浏览器回归通过，回滚镜像 `20261230-prev`。
- 回归证据：`specs/001-匹克球教程PWA/evidence/QA-clip-tool-Docker-2026-12-30.md`；后台服务登记 ID：`docker.p084-xhs-pickleball-plan.clip-tool`。
- 2026-12-30 12:55：升级镜像 `p084-xhs-pickleball-plan-clip-tool:20261230-4`，选段工具支持一条视频多个起止点（新增/切换/删除/试听拼接），导出用 ffmpeg concat 拼成一个 mp4；`/api/save`、`/api/export` 兼容旧格式 `{start,end}` 并写入 `segments`。容器 healthy，169 视频，数据未迁移（备份 `20261230-clips-before-multi-segment.json`），回滚 `20261230-3`。

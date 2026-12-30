# 匹克球精华片段选段工具 · Docker 镜像
# 仅包含 clip_tool.py 与 ffmpeg，原视频通过 compose 只读挂载到 /videos，
# 片段与 clips.json 持久化到 DockerData 挂载的 /data。

FROM python:3.12-slim-bookworm

LABEL org.opencontainers.image.title="p084-clip-tool" \
      org.opencontainers.image.description="匹克球教程精华片段选段工具（本地自托管）"

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pwa/tools/clip_tool.py /app/pwa/tools/clip_tool.py

# COPY 会保留构建上下文文件权限；显式设为可读，容器以非 root 用户运行时才能启动。
RUN chmod 0644 /app/pwa/tools/clip_tool.py \
    && mkdir -p /data/clips \
    && chown -R 501:20 /data

EXPOSE 8150

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD ["python3", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8150/api/health', timeout=3).status == 200 else 1)"]

CMD ["python3", "/app/pwa/tools/clip_tool.py", "--videos", "/videos", "--host", "0.0.0.0", "--port", "8150"]
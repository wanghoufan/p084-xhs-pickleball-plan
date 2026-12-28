#!/usr/bin/env python3
"""匹克球教程 PWA · 精华片段选段小工具（本地运行）

用法：
  1. 把原视频放进任意本地目录（文件名最好带编号，如 1-1.mp4、1-2 准备姿势.mp4）
  2. 运行：
       python3 pwa/tools/clip_tool.py --videos "/path/to/原视频目录"
     可选 --port 8150（默认）
  3. 浏览器打开 http://127.0.0.1:8150

操作：
  - 左侧点视频开始看；播放时按 I 设起点、按 O 设止点，空格播放/暂停，←/→ 微调 ±0.1 秒（Shift ±1 秒）
  - 设好后默认循环播放这一段；可拖时间轴细调
  - 点「保存起止点」写入 pwa/clips.json
  - 点「导出片段」用 ffmpeg 生成 pwa/clips/<编号>.mp4（720p，体积小）和同名 .jpg 封面

依赖：Python 3.9+；导出片段需要本机装有 ffmpeg / ffprobe。
"""
import argparse
import json
import re
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

PWA_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = PWA_DIR.parent
CLIPS_JSON = PWA_DIR / 'clips.json'
CLIPS_DIR = PWA_DIR / 'clips'
VIDEO_EXT = {'.mp4', '.mov', '.m4v', '.webm', '.mkv'}
FFMPEG = 'ffmpeg'

STATE = {'videos': [], 'dir': None, 'clips': {}, 'port': 8150}


def load_clips():
    if CLIPS_JSON.exists():
        try:
            return json.loads(CLIPS_JSON.read_text(encoding='utf-8'))
        except Exception:
            return {}
    return {}


def save_clips(data):
    tmp = CLIPS_JSON.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(CLIPS_JSON)


# 原视频文件夹名 → PWA 章节号（与 build_data.py 的 FOLDER_TO_CH 保持一致）
FOLDER_TO_CH = {
    1: 1,   # 1.Ben Johns 匹克球基础
    2: 2,   # 2.Ben Johns 匹克球进攻o
    6: 3,   # 6.Ben Johns&Collin Johns匹克球重置o
    3: 4,   # 3.匹克球反击o
    5: 5,   # 5.匹克球丁克o
    7: 6,   # 7.匹克球假动作o
    4: 7,   # 4.匹克球抽球o
}


def guess_code(name, parent=''):
    # 直接带 1-1 形式的文件名（只认开头，避免把「15发球基础2.0」里的 2.0 当编号）
    m = re.match(r'^\s*(\d{1,2})\s*[-_．.．]\s*(\d{1,2})(?:[^0-9]|$)', name)
    if m:
        return f'{int(m.group(1))}-{int(m.group(2))}'
    # 「13双跳规则」这种：章节来自所在文件夹前缀，编号来自文件名开头数字
    n = re.match(r'^\s*(\d{1,3})(?:\D|$)', name)
    if not n:
        return ''
    f = re.match(r'^(\d{1,2})[.\s、_-]', parent)
    if f:
        fno = int(f.group(1))
        ch = FOLDER_TO_CH.get(fno, fno)
    else:
        ch = 0
    return f'{ch}-{int(n.group(1))}' if ch else ''


def scan_videos(video_dir):
    p = Path(video_dir).expanduser().resolve()
    if not p.is_dir():
        sys.exit(f'视频目录不存在：{p}')
    files = []
    for f in sorted(p.rglob('*')):
        if f.is_file() and f.suffix.lower() in VIDEO_EXT and not f.name.startswith('.'):
            files.append(f)
    # 优先按编号排序，其次文件名
    def key(f):
        code = guess_code(f.stem, f.parent.name)
        if code:
            a, b = code.split('-')
            return (0, int(a), int(b), f.name)
        return (1, 0, 0, f.name)
    files.sort(key=key)
    STATE['dir'] = str(p)
    STATE['videos'] = files


def probe_duration(path):
    try:
        out = subprocess.run(
            ['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'default=noprint_wrappers=1:nokey=1', str(path)],
            capture_output=True, text=True, timeout=20)
        return round(float(out.stdout.strip()), 2)
    except Exception:
        return None


def export_clip(code, video_path, start, end):
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    code_safe = re.sub(r'[^0-9A-Za-z_-]', '_', code or 'clip')
    out = CLIPS_DIR / f'{code_safe}.mp4'
    poster = CLIPS_DIR / f'{code_safe}.jpg'
    dur = max(0.2, end - start)
    cmd = [
        FFMPEG, '-y', '-hide_banner', '-loglevel', 'error',
        '-ss', f'{start:.3f}', '-i', str(video_path), '-t', f'{dur:.3f}',
        '-vf', "scale=-2:'min(720,ih)'", '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '28',
        '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', str(out),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[-400:] or 'ffmpeg 失败')
    mid = start + dur / 2
    subprocess.run(
        [FFMPEG, '-y', '-hide_banner', '-loglevel', 'error',
         '-ss', f'{mid:.3f}', '-i', str(video_path), '-frames:v', '1',
         '-vf', "scale=-2:720", '-q:v', '4', str(poster)],
        capture_output=True, text=True, timeout=60)
    return {
        'file': str(out.relative_to(PROJECT_DIR)),
        'poster': str(poster.relative_to(PROJECT_DIR)) if poster.exists() else '',
        'size': out.stat().st_size if out.exists() else 0,
        'duration': round(dur, 2),
    }


HTML = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>匹克球教程 · 精华片段选段工具</title>
<style>
  :root { --bg:#F5F7FB; --card:#fff; --line:#D8DEE8; --text:#1B2420; --muted:#6C7F77; --accent:#0E7C5A; --accent-weak:#E3F2EC; }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--text); font:14px/1.5 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif; }
  header { display:flex; align-items:center; gap:12px; padding:10px 16px; background:#fff; border-bottom:1px solid var(--line); }
  header h1 { margin:0; font-size:16px; }
  header .dir { color:var(--muted); font-size:12px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
  .wrap { display:flex; height:calc(100vh - 47px); }
  aside { width:260px; flex:none; border-right:1px solid var(--line); background:#fff; overflow:auto; }
  aside .item { padding:8px 12px; cursor:pointer; border-bottom:1px solid #F0F3F6; display:flex; gap:8px; align-items:center; }
  aside .item:hover { background:#F3F8F6; }
  aside .item.sel { background:var(--accent-weak); }
  aside .item .c { flex:none; min-width:40px; height:24px; padding:0 6px; border-radius:6px; background:var(--accent-weak); color:var(--accent); font-weight:700; font-size:12px; display:inline-flex; align-items:center; justify-content:center; }
  aside .item .n { flex:1; min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; font-size:13px; }
  aside .item .ok { color:var(--accent); font-size:12px; }
  main { flex:1; min-width:0; overflow:auto; padding:16px; display:flex; flex-direction:column; gap:12px; }
  .playerbox { background:#000; border-radius:10px; overflow:hidden; display:flex; justify-content:center; max-height:52vh; }
  video { max-width:100%; max-height:52vh; display:block; outline:none; }
  .bar { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:12px; display:flex; flex-direction:column; gap:10px; }
  .row { display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
  .time { font-variant-numeric:tabular-nums; font-weight:700; font-size:15px; }
  .time .muted { color:var(--muted); font-weight:400; font-size:12px; }
  button { font:inherit; cursor:pointer; border-radius:8px; padding:7px 12px; border:1px solid var(--line); background:#fff; color:var(--text); }
  button:hover { background:#F3F8F6; }
  button.primary { background:var(--accent); border-color:var(--accent); color:#fff; font-weight:600; }
  button.primary:hover { background:#0B6A4D; }
  button.on { background:var(--accent-weak); border-color:var(--accent); color:var(--accent); font-weight:600; }
  button:disabled { opacity:.45; cursor:default; }
  label { color:var(--muted); font-size:13px; display:inline-flex; align-items:center; gap:6px; }
  input[type=number], input[type=text] { height:32px; border:1px solid var(--line); border-radius:8px; padding:0 8px; font:inherit; width:110px; }
  input[type=text] { width:90px; }
  .hint { color:var(--muted); font-size:12px; }
  .status { font-size:13px; color:var(--accent); min-height:20px; }
  .status.err { color:#B3261E; }
  kbd { background:#EEF1F5; border:1px solid #D8DEE8; border-radius:4px; padding:0 5px; font-size:12px; font-family:inherit; }
</style>
</head>
<body>
<header>
  <h1>匹克球教程 · 精华片段选段</h1>
  <div class="dir" id="dir"></div>
</header>
<div class="wrap">
  <aside id="list"></aside>
  <main>
    <div class="playerbox"><video id="v" controls preload="metadata"></video></div>
    <div class="bar">
      <div class="row">
        <div class="time"><span id="cur">0:00.0</span> <span class="muted">/ <span id="dur">0:00</span></span></div>
        <button id="btnPlay">播放 / 暂停 <kbd>空格</kbd></button>
        <button id="btnLoop" class="on">循环这一小段：开</button>
        <button id="btnRew">« 后退 2 秒</button>
        <button id="btnFwd">前进 2 秒 »</button>
      </div>
      <div class="row">
        <button id="btnIn" class="primary">设起点 <kbd>I</kbd></button>
        <button id="btnOut" class="primary">设止点 <kbd>O</kbd></button>
        <label>起点(秒) <input type="number" id="inpStart" step="0.1" min="0"></label>
        <label>止点(秒) <input type="number" id="inpEnd" step="0.1" min="0"></label>
        <label>编号 <input type="text" id="inpCode" placeholder="1-1"></label>
        <span class="hint" id="clipLen"></span>
      </div>
      <div class="row">
        <button id="btnTry">试听这一小段</button>
        <button id="btnSave" class="primary">保存起止点</button>
        <button id="btnExport">导出片段（mp4）</button>
        <span class="hint">←/→ 微调 0.1 秒（按住 Shift 1 秒）· 上下条 <kbd>N</kbd> <kbd>P</kbd></span>
      </div>
      <div class="status" id="status"></div>
    </div>
  </main>
</div>
<script>
(function () {
  var videos = [], clips = {}, sel = -1;
  var $ = function (id) { return document.getElementById(id); };
  var v = $('v');
  var loopSeg = true;
  var startS = 0, endS = 0;

  function fmt(t) {
    if (!isFinite(t)) return '0:00.0';
    var m = Math.floor(t / 60), s = t - m * 60;
    return m + ':' + (s < 10 ? '0' : '') + s.toFixed(1);
  }
  function st(msg, err) { var el = $('status'); el.textContent = msg || ''; el.className = 'status' + (err ? ' err' : ''); }

  function refreshButtons() {
    $('btnLoop').textContent = '循环这一小段：' + (loopSeg ? '开' : '关');
    $('btnLoop').className = loopSeg ? 'on' : '';
    var d = endS > startS ? (endS - startS) : 0;
    $('clipLen').textContent = d ? ('片段 ' + d.toFixed(1) + ' 秒') : '';
  }

  function loadList() {
    fetch('/api/videos').then(function (r) { return r.json(); }).then(function (d) {
      videos = d.videos; clips = d.clips || {};
      $('dir').textContent = d.dir + '（' + videos.length + ' 个视频）';
      renderList();
      if (videos.length && sel < 0) select(0);
    });
  }
  function renderList() {
    var html = '';
    for (var i = 0; i < videos.length; i++) {
      var it = videos[i];
      var saved = it.code && clips[it.code];
      html += '<div class="item' + (i === sel ? ' sel' : '') + '" data-i="' + i + '">' +
        '<span class="c">' + (it.code || '?') + '</span>' +
        '<span class="n">' + it.name + '</span>' +
        (saved ? '<span class="ok">' + (saved.exported ? '已导出' : '已存') + '</span>' : '') +
        '</div>';
    }
    $('list').innerHTML = html;
  }
  function select(i) {
    sel = i;
    var it = videos[i];
    v.src = '/api/file/' + i;
    v.load();
    $('inpCode').value = it.code || '';
    var saved = clips[it.code];
    startS = saved ? Number(saved.start) || 0 : 0;
    endS = saved ? Number(saved.end) || 0 : 0;
    $('inpStart').value = saved ? startS : '';
    $('inpEnd').value = saved ? endS : '';
    refreshButtons(); renderList(); st('');
  }

  v.addEventListener('loadedmetadata', function () {
    $('dur').textContent = fmt(v.duration);
  });
  var lastT = 0, userSeeking = false;
  v.addEventListener('seeking', function () { userSeeking = true; });
  v.addEventListener('seeked', function () { lastT = v.currentTime; userSeeking = false; });
  v.addEventListener('timeupdate', function () {
    var t = v.currentTime;
    $('cur').textContent = fmt(t);
    /* 只有正常播放、上一刻还在止点之前、且不是拖动进度条，才循环回起点；
       手动拖到止点之后也不会被弹回去 */
    if (loopSeg && endS > startS && !userSeeking && !v.seeking && !v.paused &&
        lastT < endS && t >= endS - 0.02 && t < endS + 0.6) {
      v.currentTime = startS;
      lastT = startS;
      return;
    }
    lastT = t;
  });

  $('btnPlay').onclick = function () { if (v.paused) v.play(); else v.pause(); };
  $('btnLoop').onclick = function () { loopSeg = !loopSeg; refreshButtons(); };
  $('btnRew').onclick = function () { v.currentTime = Math.max(0, v.currentTime - 2); };
  $('btnFwd').onclick = function () { v.currentTime = Math.min(v.duration || 1e9, v.currentTime + 2); };
  $('btnIn').onclick = function () {
    startS = Math.round(v.currentTime * 10) / 10;
    if (endS && endS <= startS) endS = 0;
    $('inpStart').value = startS; if (!endS) $('inpEnd').value = '';
    refreshButtons(); st('起点设为 ' + fmt(startS));
  };
  $('btnOut').onclick = function () {
    endS = Math.round(v.currentTime * 10) / 10;
    if (!startS && v.currentTime > 1) { startS = 0; $('inpStart').value = 0; }
    $('inpEnd').value = endS;
    refreshButtons(); st('止点设为 ' + fmt(endS) + '，片段 ' + Math.max(0, endS - startS).toFixed(1) + ' 秒');
  };
  $('btnTry').onclick = function () {
    readInputs();
    if (endS <= startS) { st('请先设起点和止点', true); return; }
    userSeeking = true;
    v.currentTime = startS;
    lastT = startS;
    loopSeg = true; refreshButtons();
    v.play().catch(function () {});
  };
  $('inpStart').addEventListener('change', readInputs);
  $('inpEnd').addEventListener('change', readInputs);
  function readInputs() {
    startS = Number($('inpStart').value) || 0;
    endS = Number($('inpEnd').value) || 0;
    refreshButtons();
  }
  function payload() {
    readInputs();
    return { code: $('inpCode').value.trim(), file: sel >= 0 ? videos[sel].path : '', start: startS, end: endS };
  }
  function post(url, body) {
    return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok || j.error) throw new Error(j.error || r.status); return j; }); });
  }
  $('btnSave').onclick = function () {
    var p = payload();
    if (!p.code) { st('请填编号，如 1-1', true); return; }
    if (p.end <= p.start) { st('止点要大于起点', true); return; }
    post('/api/save', p).then(function () { st('已保存 ' + p.code + '：' + p.start.toFixed(1) + 's → ' + p.end.toFixed(1) + 's'); return reloadClips(); }).catch(function (e) { st(e.message, true); });
  };
  $('btnExport').onclick = function () {
    var p = payload();
    if (!p.code) { st('请填编号，如 1-1', true); return; }
    if (p.end <= p.start) { st('止点要大于起点', true); return; }
    st('正在导出 ' + p.code + ' …');
    post('/api/export', p).then(function (j) {
      st('已导出 ' + j.file + '（' + (j.size / 1048576).toFixed(2) + 'MB，' + j.duration + ' 秒）');
      return reloadClips();
    }).catch(function (e) { st('导出失败：' + e.message, true); });
  };
  function reloadClips() {
    return fetch('/api/videos').then(function (r) { return r.json(); }).then(function (d) {
      clips = d.clips || {}; renderList();
    });
  }

  $('list').addEventListener('click', function (e) {
    var it = e.target.closest('.item'); if (!it) return;
    select(Number(it.getAttribute('data-i')));
  });
  document.addEventListener('keydown', function (e) {
    if (/INPUT|TEXTAREA/.test(e.target.tagName)) return;
    var k = e.key.toLowerCase();
    if (k === 'i') $('btnIn').click();
    else if (k === 'o') $('btnOut').click();
    else if (k === ' ') { e.preventDefault(); $('btnPlay').click(); }
    else if (k === 'arrowleft') { e.preventDefault(); v.currentTime = Math.max(0, v.currentTime - (e.shiftKey ? 1 : 0.1)); }
    else if (k === 'arrowright') { e.preventDefault(); v.currentTime = v.currentTime + (e.shiftKey ? 1 : 0.1); }
    else if (k === 'n' && sel < videos.length - 1) select(sel + 1);
    else if (k === 'p' && sel > 0) select(sel - 1);
  });

  loadList();
})();
</script>
</body>
</html>
'''


class Handler(BaseHTTPRequestHandler):
    server_version = 'ClipTool/1.0'

    def log_message(self, fmt, *args):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        n = int(self.headers.get('Content-Length') or 0)
        raw = self.rfile.read(n) if n else b'{}'
        return json.loads(raw.decode('utf-8') or '{}')

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ('/', '/index.html'):
            body = HTML.encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if u.path == '/api/videos':
            vids = []
            for i, f in enumerate(STATE['videos']):
                vids.append({'i': i, 'name': f.name, 'path': str(f), 'code': guess_code(f.stem, f.parent.name)})
            self._json({'dir': STATE['dir'], 'videos': vids, 'clips': load_clips()})
            return
        m = re.match(r'^/api/file/(\d+)$', u.path)
        if m:
            i = int(m.group(1))
            if 0 <= i < len(STATE['videos']):
                self._serve_video(STATE['videos'][i])
            else:
                self._json({'error': 'no such file'}, 404)
            return
        self._json({'error': 'not found'}, 404)

    def _serve_video(self, path):
        try:
            size = path.stat().st_size
            start, end = 0, size - 1
            rng = self.headers.get('Range')
            status = 200
            if rng:
                m = re.match(r'bytes=(\d*)-(\d*)', rng)
                if m:
                    if m.group(1):
                        start = int(m.group(1))
                        if m.group(2):
                            end = min(int(m.group(2)), size - 1)
                    elif m.group(2):
                        start = max(0, size - int(m.group(2)))
                    status = 206
            length = max(0, end - start + 1)
            self.send_response(status)
            self.send_header('Content-Type', 'video/mp4')
            self.send_header('Accept-Ranges', 'bytes')
            self.send_header('Content-Length', str(length))
            if status == 206:
                self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
            self.end_headers()
            if self.command == 'HEAD':
                return
            with path.open('rb') as f:
                f.seek(start)
                remain = length
                while remain > 0:
                    chunk = f.read(min(256 * 1024, remain))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remain -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_HEAD(self):
        m = re.match(r'^/api/file/(\d+)$', urlparse(self.path).path)
        if m:
            i = int(m.group(1))
            if 0 <= i < len(STATE['videos']):
                self._serve_video(STATE['videos'][i])
            else:
                self._json({'error': 'no such file'}, 404)
            return
        self._json({'error': 'not found'}, 404)

    def do_POST(self):
        u = urlparse(self.path)
        if u.path == '/api/save':
            try:
                p = self._read_json()
                code = str(p.get('code') or '').strip()
                start, end = float(p.get('start') or 0), float(p.get('end') or 0)
                if not code or end <= start:
                    return self._json({'error': '编号不能为空，且止点要大于起点'}, 400)
                clips = load_clips()
                old = clips.get(code, {})
                clips[code] = {
                    'code': code, 'file': p.get('file', ''), 'start': round(start, 2), 'end': round(end, 2),
                    'exported': old.get('exported', False), 'updated': time.strftime('%Y-%m-%d %H:%M:%S'),
                }
                save_clips(clips)
                return self._json({'ok': True})
            except Exception as e:
                return self._json({'error': str(e)}, 500)
        if u.path == '/api/export':
            try:
                p = self._read_json()
                code = str(p.get('code') or '').strip()
                src = Path(str(p.get('file') or ''))
                start, end = float(p.get('start') or 0), float(p.get('end') or 0)
                if not code or end <= start or not src.is_file():
                    return self._json({'error': '参数不完整（编号 / 起止点 / 源文件）'}, 400)
                info = export_clip(code, src, start, end)
                clips = load_clips()
                clips[code] = {
                    'code': code, 'file': str(src), 'start': round(start, 2), 'end': round(end, 2),
                    'exported': True, 'clip': info['file'], 'poster': info['poster'],
                    'size': info['size'], 'updated': time.strftime('%Y-%m-%d %H:%M:%S'),
                }
                save_clips(clips)
                return self._json({'ok': True, **info})
            except Exception as e:
                return self._json({'error': str(e)}, 500)
        self._json({'error': 'not found'}, 404)


def main():
    ap = argparse.ArgumentParser(description='匹克球教程 PWA 精华片段选段工具')
    ap.add_argument('--videos', required=True, help='原视频所在目录')
    ap.add_argument('--port', type=int, default=8150)
    args = ap.parse_args()
    scan_videos(args.videos)
    STATE['port'] = args.port
    print(f'视频目录：{STATE["dir"]}（{len(STATE["videos"])} 个视频）')
    print(f'打开：http://127.0.0.1:{args.port}')
    print('Ctrl+C 退出')
    ThreadingHTTPServer(('127.0.0.1', args.port), Handler).serve_forever()


if __name__ == '__main__':
    main()